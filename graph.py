import logging
from typing import Any, Dict
from langgraph.graph import END, START, StateGraph
from state import CodeState
from node import (
    bug_detection_node,
    code_analyzer_node,
    formatter_node,
    line_explanation_node,
    retrieval_node,
    summary_node,
)
logger = logging.getLogger("code_explainer_graph")
logger.setLevel(logging.INFO)
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)


def build_graph() -> Any:
    """Build and compile the Code Explainer graph."""
    try:
        logger.info("Building Code Explainer graph")
        builder = StateGraph(CodeState)

        builder.add_node("code_analyzer", code_analyzer_node)
        builder.add_node("retrieval", retrieval_node)
        builder.add_node("summary", summary_node)
        builder.add_node("line_explanation", line_explanation_node)
        builder.add_node("bug_detection", bug_detection_node)
        builder.add_node("formatter", formatter_node)

        builder.add_edge(START, "code_analyzer")
        builder.add_edge("code_analyzer", "retrieval")
        builder.add_edge("retrieval", "summary")
        builder.add_edge("summary", "line_explanation")
        builder.add_edge("line_explanation", "bug_detection")
        builder.add_edge("bug_detection", "formatter")
        builder.add_edge("formatter", END)

        compiled_graph = builder.compile()
        logger.info("Graph compiled successfully")
        return compiled_graph

    except Exception as error:
        logger.error("Failed to build Code Explainer graph", exc_info=True)
        raise


graph = build_graph()


def invoke_graph(state: CodeState) -> Dict[str, Any]:
    """Invoke the compiled graph with the provided CodeState."""
    try:
        logger.info("Invoking Code Explainer graph")
        result = graph.invoke(state)
        if isinstance(result, dict):
            return result
        return {"final_report": str(result)}
    except Exception as error:
        logger.error("Graph invocation failed", exc_info=True)
        return {
            "language": state.get("language", "Unknown"),
            "analysis": state.get("analysis", ""),
            "summary": state.get("summary", ""),
            "explanation": state.get("explanation", ""),
            "bugs": state.get("bugs", ""),
            "final_report": f"Graph invocation failed: {error}",
        }


def create_sample_state() -> CodeState:
    """Create a sample state for local graph testing."""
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


if __name__ == "__main__":
    sample_state = create_sample_state()

    output = invoke_graph(sample_state)

    print("Detected Language:", output.get("language", "Unknown"))
    print("\nSummary:\n", output.get("summary", ""))
    print("\nExplanation:\n", output.get("explanation", ""))
    print("\nBug Report:\n", output.get("bugs", ""))
    print("\nFinal Report:\n", output.get("final_report", ""))
