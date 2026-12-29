import unittest
from unittest.mock import patch

from node import retrieval_node
from state import CodeState


class RetrievalNodeTests(unittest.TestCase):
    def test_retrieval_node_falls_back_when_retrieval_fails(self) -> None:
        state: CodeState = {
            "code": "def add(a, b):\n    return a + b\n",
            "language": "",
            "analysis": "",
            "summary": "",
            "explanation": "",
            "bugs": "",
            "final_report": "",
            "question": "What does this code do?",
            "project_path": "",
            "retrieved_context": "",
            "retrieved_sources": [],
        }

        with patch("node.retrieve", side_effect=RuntimeError("vector store unavailable")):
            result = retrieval_node(state)

        self.assertEqual(result.get("retrieved_context", ""), "")
        self.assertEqual(result.get("retrieved_sources", []), [])


if __name__ == "__main__":
    unittest.main()
