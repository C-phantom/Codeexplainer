import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest


class AppConfigurationTests(unittest.TestCase):
    def test_analysis_without_gemini_key_shows_setup_error(self) -> None:
        with patch("config.GEMINI_API_KEY", None):
            app = AppTest.from_file("app.py", default_timeout=10).run()
            app = app.text_area[0].set_value("print('hello')").run()
            analyze_button = next(
                button for button in app.button if button.label == "🚀 Analyze Code"
            )

            app = analyze_button.click().run()

            self.assertTrue(
                any("GEMINI_API_KEY" in error.value for error in app.error)
            )


if __name__ == "__main__":
    unittest.main()
