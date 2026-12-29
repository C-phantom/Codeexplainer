import logging
import os
import sys
import time
from typing import Dict, Any
from state import CodeState
from config import llm
from prompts import (
    ANALYZER_PROMPT,
    SUMMARY_PROMPT,
    EXPLANATION_PROMPT,
    BUG_DETECTION_PROMPT,
)
from rag.retrieve import retrieve

TEST_MODE = os.getenv("NODE_TEST_MODE", "").lower() in ("1", "true", "yes")
MAX_RETRIES = 3
BACKOFF_BASE_SECONDS = 5

def set_test_mode(enabled: bool) -> None:
    """Set the module-level TEST_MODE flag."""
    global TEST_MODE
    TEST_MODE = enabled
logger = logging.getLogger("code_explainer_agent")
logger.setLevel(logging.INFO)
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)
def convert_response_to_string(content: Any) -> str:
    """
    Convert Gemini response content to string.

    Handles both string responses and complex content structures.

    Args:
        content: The response content from Gemini API.

    Returns:
        str: The content as a string.
    """
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        result = []
        for item in content:
            if isinstance(item, dict) and "text" in item:
                result.append(item["text"])
            elif isinstance(item, str):
                result.append(item)
        return " ".join(result)
    return str(content)


def is_quota_error(message: str) -> bool:
    """Detect whether the exception message indicates quota or rate-limiting."""
    normalized = message.lower()
    return any(
        token in normalized
        for token in [
            "resource_exhausted",
            "429",
            "rate limit exceeded",
            "quota exceeded",
            "too many requests",
        ]
    )


def invoke_with_retry(prompt: str) -> str:
    """
    Invoke Gemini with retries for transient and quota-related failures.

    Args:
        prompt (str): The prompt text to send to Gemini.

    Returns:
        str: The text response from Gemini.

    Raises:
        RuntimeError: When all retry attempts fail.
    """
    if TEST_MODE:
        logger.info("TEST_MODE enabled: skipping Gemini invocation")
        return "Mock response from invoke_with_retry."

    last_error = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            logger.info(f"invoke_with_retry: attempt {attempt}")
            response = llm.invoke(prompt)
            content = getattr(response, "content", response)
            result = convert_response_to_string(content)
            if not result or not result.strip():
                raise ValueError("Empty response content received from Gemini")
            logger.info("invoke_with_retry completed successfully")
            return result
        except Exception as error:
            last_error = error
            message = str(error)
            if is_quota_error(message):
                logger.warning(f"Quota exceeded detected: {message}")
            else:
                logger.warning(f"Temporary failure: {message}")

            if attempt < MAX_RETRIES:
                delay = BACKOFF_BASE_SECONDS * (2 ** (attempt - 1))
                logger.info(f"Retry attempt {attempt + 1} after {delay} seconds")
                time.sleep(delay)
                continue

            logger.error("All retry attempts failed")
            raise RuntimeError(message) from error

    raise RuntimeError("invoke_with_retry failed without a specific error")


def extract_language(analysis: str) -> str:
    """
    Extract the detected language from analysis text.

    Simple heuristic to find language name in analysis.

    Args:
        analysis (str): The analysis text from the analyzer node.

    Returns:
        str: The detected programming language or "Unknown" if not found.
    """
    languages = [
        "Python",
        "Java",
        "JavaScript",
        "TypeScript",
        "Go",
        "Rust",
        "C++",
        "C#",
        "PHP",
        "SQL",
        "HTML",
        "CSS",
        "React",
        "Vue",
        "Angular",
        "Ruby",
        "Swift",
        "Kotlin",
        "Scala",
        "R",
    ]

    for lang in languages:
        if lang.lower() in analysis.lower():
            return lang
    return "Unknown"


def format_final_report(
    language: str,
    analysis: str,
    summary: str,
    explanation: str,
    bugs: str,
    retrieved_context: str = "",
    retrieved_sources: list[str] | None = None,
) -> str:
    """Build a final formatted report from node outputs."""
    recommendations = [
        "Review identified issues and update the code accordingly.",
        "Add documentation and type hints where helpful.",
        "Maintain consistent style and remove any dead code.",
    ]
    if "no significant issues detected" in bugs.lower():
        recommendations.insert(0, "No major issues were found. Continue regular reviews.")

    report_sections = [
        f"## Code Explainer Agent Report\n",
        f"\n",
        f"### 1. Programming Language\n",
        f"{language}\n",
        f"\n",
        f"### 2. Code Analysis\n",
        f"{analysis}\n",
        f"\n",
        f"### 3. Summary\n",
        f"{summary}\n",
        f"\n",
        f"### 4. Line-by-Line Explanation\n",
        f"{explanation}\n",
        f"\n",
        f"### 5. Bug Report\n",
        f"{bugs}\n",
    ]

    if retrieved_context.strip():
        report_sections.extend([
            f"\n",
            f"### 6. Retrieved Context\n",
            f"{retrieved_context[:4000]}\n",
        ])

    sources = retrieved_sources or []
    if sources:
        sources_block = "\n".join(f"- {source}" for source in sources)
        report_sections.extend([
            f"\n",
            f"### 7. Retrieved Sources\n",
            f"{sources_block}\n",
            f"\n",
        ])

    report_sections.extend([
        f"\n",
        f"### 8. Recommendations\n",
        f"- " + "\n- ".join(recommendations),
    ])
    return "".join(report_sections)


def build_retrieval_query(state: CodeState) -> str:
    """Build a compact retrieval query from the user question and current code."""
    question = str(state.get("question", "") or "").strip()
    code = str(state.get("code", "") or "").strip()
    if question:
        return f"{question} {code[:400]}".strip()
    if code:
        return code[:400]
    return ""


def _normalize_sources(results: list[dict[str, Any]]) -> list[str]:
    """Extract unique source names from retrieval results."""
    names: list[str] = []
    seen: set[str] = set()
    for result in results:
        metadata = result.get("metadata") or {}
        filename = metadata.get("filename") or metadata.get("filepath") or ""
        if not filename:
            continue
        short_name = filename.split("/")[-1]
        if short_name and short_name not in seen:
            seen.add(short_name)
            names.append(short_name)
    return names


def retrieval_node(state: CodeState) -> Dict[str, Any]:
    """Retrieve relevant project context once for the current request."""
    logger.info("Starting retrieval_node")
    try:
        project_path = str(state.get("project_path", "") or "").strip()
        if not project_path:
            logger.info("No project path provided; skipping retrieval")
            return {
                "retrieved_context": "",
                "retrieved_sources": [],
            }

        query = build_retrieval_query(state)
        if not query:
            logger.info("No retrieval query available; skipping retrieval")
            return {
                "retrieved_context": "",
                "retrieved_sources": [],
            }

        logger.info("Retrieval started for query: %s", query)
        start_time = time.perf_counter()
        results = retrieve(query, k=5)
        elapsed = time.perf_counter() - start_time
        logger.info("Retrieved %s document(s) in %.2f seconds", len(results), elapsed)

        if not results:
            logger.info("No relevant chunks found; activating fallback")
            return {
                "retrieved_context": "",
                "retrieved_sources": [],
            }

        context_parts = [str(result.get("text", "")).strip() for result in results if str(result.get("text", "")).strip()]
        retrieved_context = "\n\n---\n\n".join(context_parts)
        retrieved_sources = _normalize_sources(results)
        logger.info("Retrieved file names: %s", retrieved_sources)
        return {
            "retrieved_context": retrieved_context,
            "retrieved_sources": retrieved_sources,
        }
    except Exception as exc:
        logger.warning("Retrieval failed; activating fallback: %s", exc)
        return {
            "retrieved_context": "",
            "retrieved_sources": [],
        }


def code_analyzer_node(state: CodeState) -> Dict[str, Any]:
    """
    Analyze code to detect language, framework, functions, classes, and imports.
    """
    logger.info("Starting code_analyzer_node")

    try:
        code = state.get("code", "")
        if not code or not code.strip():
            logger.error("No code provided for analysis")
            return {
                "language": "Unknown",
                "analysis": "Error: No code provided for analysis.",
            }

        if TEST_MODE:
            logger.info("TEST_MODE enabled: returning mock analyzer response")
            return {
                "language": "Python",
                "analysis": "Mock analysis",
            }

        question = state.get("question", "") or ""
        retrieved_context = state.get("retrieved_context", "") or ""
        if retrieved_context:
            logger.info("LLM using retrieved context for code_analyzer_node")
        prompt = ANALYZER_PROMPT.format(
            question=question,
            retrieved_context=retrieved_context,
            code=code,
        )
        analysis = invoke_with_retry(prompt)
        language = extract_language(analysis)

        logger.info("code_analyzer_node completed")
        return {"language": language, "analysis": analysis}
    except Exception as e:
        logger.error(f"Unexpected error in code_analyzer_node: {e}")
        logger.info("Fallback response used for code_analyzer_node")
        return {
            "language": "Unknown",
            "analysis": "Error during analysis. Fallback response used.",
        }

def summary_node(state: CodeState) -> Dict[str, Any]:
    """
    Generate a high-level summary of the code.
    """
    logger.info("Starting summary_node")

    try:
        code = state.get("code", "")
        if not code or not code.strip():
            logger.error("No code provided for summary")
            return {"summary": "Error: No code provided for summary."}

        if TEST_MODE:
            logger.info("TEST_MODE enabled: returning mock summary response")
            return {"summary": "Mock summary"}

        question = state.get("question", "") or ""
        retrieved_context = state.get("retrieved_context", "") or ""
        if retrieved_context:
            logger.info("LLM using retrieved context for summary_node")
        prompt = SUMMARY_PROMPT.format(
            question=question,
            retrieved_context=retrieved_context,
            code=code,
        )
        summary = invoke_with_retry(prompt)

        logger.info("summary_node completed")
        return {"summary": summary}
    except Exception as e:
        logger.error(f"Unexpected error in summary_node: {e}")
        logger.info("Fallback response used for summary_node")
        return {"summary": "Error during summary generation. Fallback response used."}

def line_explanation_node(state: CodeState) -> Dict[str, Any]:
    """
    Provide detailed line-by-line explanation of the code.
    """
    logger.info("Starting line_explanation_node")

    try:
        code = state.get("code", "")
        if not code or not code.strip():
            logger.error("No code provided for explanation")
            return {
                "explanation": "Error: No code provided for line-by-line explanation."
            }

        if TEST_MODE:
            logger.info("TEST_MODE enabled: returning mock explanation response")
            return {"explanation": "Mock explanation"}

        question = state.get("question", "") or ""
        retrieved_context = state.get("retrieved_context", "") or ""
        if retrieved_context:
            logger.info("LLM using retrieved context for line_explanation_node")
        numbered_code = "\n".join(
            f"{line_number} | {line}"
            for line_number, line in enumerate(code.splitlines(), start=1)
        )
        prompt = EXPLANATION_PROMPT.format(
            question=question,
            retrieved_context=retrieved_context,
            code=numbered_code,
        )
        explanation = invoke_with_retry(prompt)

        logger.info("line_explanation_node completed")
        return {"explanation": explanation}
    except Exception as e:
        logger.error(f"Unexpected error in line_explanation_node: {e}")
        logger.info("Fallback response used for line_explanation_node")
        return {
            "explanation": "Error during line explanation. Fallback response used."
        }

def bug_detection_node(state: CodeState) -> Dict[str, Any]:
    """
    Detect bugs, security issues, and code quality problems.
    """
    logger.info("Starting bug_detection_node")

    try:
        code = state.get("code", "")
        if not code or not code.strip():
            logger.error("No code provided for bug detection")
            return {"bugs": "No significant issues detected."}

        if TEST_MODE:
            logger.info("TEST_MODE enabled: returning mock bug detection response")
            return {"bugs": "No significant issues detected."}

        question = state.get("question", "") or ""
        retrieved_context = state.get("retrieved_context", "") or ""
        if retrieved_context:
            logger.info("LLM using retrieved context for bug_detection_node")
        prompt = BUG_DETECTION_PROMPT.format(
            question=question,
            retrieved_context=retrieved_context,
            code=code,
        )
        bugs = invoke_with_retry(prompt)
        if not bugs or not bugs.strip():
            bugs = "No significant issues detected."

        logger.info("bug_detection_node completed")
        return {"bugs": bugs}
    except Exception as e:
        logger.error(f"Unexpected error in bug_detection_node: {e}")
        logger.info("Fallback response used for bug_detection_node")
        return {"bugs": "Error during bug detection. Fallback response used."}

def formatter_node(state: CodeState) -> Dict[str, Any]:
    """
    Combine all analysis outputs into a professional report.
    """
    logger.info("Starting formatter_node")

    language = state.get("language", "Unknown")
    analysis = state.get("analysis", "No analysis available.")
    summary = state.get("summary", "No summary available.")
    explanation = state.get("explanation", "No explanation available.")
    bugs = state.get("bugs", "No bug report available.")

    final_report = format_final_report(
        language,
        analysis,
        summary,
        explanation,
        bugs,
        retrieved_context=state.get("retrieved_context", "") or "",
        retrieved_sources=state.get("retrieved_sources", []) or [],
    )
    logger.info("formatter_node completed")
    return {"final_report": final_report}

def create_sample_state() -> CodeState:
    return {
        "code": """def add(a, b):\n    return a + b\n""",
        "language": "",
        "analysis": "",
        "summary": "",
        "explanation": "",
        "bugs": "",
        "final_report": "",
        "question": "",
        "project_path": "",
        "retrieved_context": "",
        "retrieved_sources": [],
    }


def test_analyzer() -> None:
    state = create_sample_state()
    result = code_analyzer_node(state)
    print("code_analyzer_node result:")
    print(result)


def test_summary() -> None:
    state = create_sample_state()
    result = summary_node(state)
    print("summary_node result:")
    print(result)


def test_explanation() -> None:
    state = create_sample_state()
    result = line_explanation_node(state)
    print("line_explanation_node result:")
    print(result)


def test_bug_detector() -> None:
    state = create_sample_state()
    result = bug_detection_node(state)
    print("bug_detection_node result:")
    print(result)


def test_formatter() -> None:
    state = create_sample_state()
    state.update({
        "language": "Python",
        "analysis": "Mock analysis",
        "summary": "Mock summary",
        "explanation": "Mock explanation",
        "bugs": "No significant issues detected.",
    })
    result = formatter_node(state)
    print("formatter_node result:")
    print(result)


def main() -> None:
    available_tests = {
        "analyzer": test_analyzer,
        "summary": test_summary,
        "explanation": test_explanation,
        "bug_detector": test_bug_detector,
        "formatter": test_formatter,
    }

    if len(sys.argv) < 2:
        print("Specify one of the following tests:")
        for name in available_tests:
            print(f"- {name}")
        return

    test_name = sys.argv[1].lower()
    if test_name not in available_tests:
        print(f"Unknown test: {test_name}")
        print("Available tests:")
        for name in available_tests:
            print(f"- {name}")
        return

    set_test_mode(True)
    available_tests[test_name]()


if __name__ == "__main__":
    main()
