import unittest

from main import resolve_mode


class CliModeTests(unittest.TestCase):
    def test_auto_mode_selects_interactive_for_terminal_input(self) -> None:
        self.assertEqual(resolve_mode("auto", True), "interactive")

    def test_auto_mode_selects_mcp_for_piped_input(self) -> None:
        self.assertEqual(resolve_mode("auto", False), "mcp")

    def test_explicit_mode_overrides_auto_detection(self) -> None:
        self.assertEqual(resolve_mode("mcp", True), "mcp")
        self.assertEqual(resolve_mode("interactive", False), "interactive")


if __name__ == "__main__":
    unittest.main()
