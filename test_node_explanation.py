import unittest
from unittest.mock import patch

from node import line_explanation_node


class LineExplanationNodeTests(unittest.TestCase):
    def test_node_requests_separate_explanations_for_numbered_source_lines(self) -> None:
        expected = "- **Line 1** (`value = 1`): Assigns one to value."
        state = {
            "code": "value = 1\nprint(value)",
            "question": "",
            "retrieved_context": "",
        }

        with patch("node.TEST_MODE", False), patch(
            "node.invoke_with_retry", return_value=expected
        ) as invoke:
            result = line_explanation_node(state)

        prompt = invoke.call_args.args[0]
        self.assertIn("1 | value = 1", prompt)
        self.assertIn("2 | print(value)", prompt)
        self.assertIn("do not provide an overall summary", prompt)
        self.assertEqual(result, {"explanation": expected})


if __name__ == "__main__":
    unittest.main()
