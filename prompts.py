ANALYZER_PROMPT = """
Analyze the following code and provide a detailed technical analysis.

User Question:
{question}

Retrieved Context:
{retrieved_context}

Current Code:
{code}

Please provide:
1. **Detected Language**: Identify the programming language precisely.
2. **Framework/Libraries**: List any frameworks or libraries detected (if any).
3. **Functions**: List all functions with their signatures and purposes.
4. **Classes**: List all classes with their methods and purposes.
5. **Imports**: List all imports and external dependencies.
6. **Code Purpose**: Provide a concise statement of what this code is designed to do.

Format your response as a structured report with clear sections and bullet points.
Be precise and technical in your analysis.
"""
SUMMARY_PROMPT = """
Provide a high-level summary of the following code.

User Question:
{question}

Retrieved Context:
{retrieved_context}

Current Code:
{code}

Please include:
1. **Purpose**: What is the primary purpose of this code?
2. **Main Functionality**: What are the key operations or workflows?
3. **Key Components**: What are the main functions, classes, or modules involved?
4. **Input/Output**: What does the code take as input and what does it produce?

Prefer retrieved context when it is relevant. Use the uploaded code for detailed analysis. Avoid inventing information not present in either source. Keep the summary concise (2-3 paragraphs) but informative. Focus on what the code does, not how it works in detail.
"""
EXPLANATION_PROMPT = """
Explain the source code line by line. This is not a request for a summary.

User Question:
{question}

Retrieved Context:
{retrieved_context}

Current Code (each source line starts with its original line number and a pipe):
{code}

For every non-empty source line, write one separate explanation entry in source order.
Use the exact original line number shown before the pipe. Do not group multiple
lines into one entry, and do not provide an overall summary, introduction, or
conclusion. Explain the specific operation or syntax on that line. Use retrieved
context only to clarify the source code, not to replace its explanation.

Format each entry exactly as:
- **Line X** (`source text`): explanation
"""
BUG_DETECTION_PROMPT = """
Analyze the following code for potential issues, bugs, and problems.

User Question:
{question}

Retrieved Context:
{retrieved_context}

Current Code:
{code}

Check for:
1. **Syntax Errors**: Are there any syntax issues?
2. **Runtime Risks**: Could this code crash or throw exceptions? Look for unhandled edge cases.
3. **Logical Issues**: Are there any logic errors or incorrect algorithms?
4. **Security Concerns**: Are there any security vulnerabilities (SQL injection, improper validation, etc.)?
5. **Best Practice Violations**: Does the code violate best practices or conventions?
6. **Code Smells**: Are there signs of poor code quality (inefficiency, duplication, etc.)?

Format as:
- **Category**: Issue description with severity (High/Medium/Low)

If no issues are found, explicitly state: "No significant issues detected."

Prefer retrieved context when it is relevant. Use the uploaded code for detailed analysis. Avoid inventing information not present in either source.

Be thorough and practical. Focus on issues that would actually affect functionality, security, or maintainability.
"""
FORMATTER_PROMPT = """
Combine the following analysis components into a professional, well-formatted report.

LANGUAGE: {language}
ANALYSIS: {analysis}
SUMMARY: {summary}
EXPLANATION: {explanation}
BUG_REPORT: {bugs}

Create a comprehensive report with these sections:
1. **Programming Language**: State the language clearly
2. **Code Analysis**: Include detected frameworks, functions, classes, imports, and purpose
3. **Summary**: High-level overview of functionality
4. **Line-by-Line Explanation**: Detailed explanation with line references
5. **Bug Report**: Issues found or confirmation of no issues
6. **Recommendations**: Provide actionable suggestions for improvement (if issues exist) or best practices

Format the report professionally with:
- Clear section headers
- Bullet points for readability
- Code snippets where relevant
- Proper hierarchy and organization

Make the report suitable for sharing with developers or stakeholders.
"""

__all__ = [
    "ANALYZER_PROMPT",
    "SUMMARY_PROMPT",
    "EXPLANATION_PROMPT",
    "BUG_DETECTION_PROMPT",
    "FORMATTER_PROMPT",
]
