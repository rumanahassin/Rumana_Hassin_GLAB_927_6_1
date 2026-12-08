
"""Automated tests for the NovaMart command-line interface."""

import io
import unittest

from contextlib import redirect_stdout, redirect_stderr
from unittest.mock import patch

from glab_927_6_1 import main


class TestCommandLineInterface(unittest.TestCase):
    """Verify CLI behavior without external API calls."""

    def test_default_command_displays_help(self):
        """Verify that the default command displays application help."""

        output = io.StringIO()

        with patch("sys.argv", ["glab-927-6-1"]):
            with redirect_stdout(output):
                main()

        result = output.getvalue()

        self.assertIn("NovaMart AI Customer Support", result)
        self.assertIn("GLAB 927.6.1", result)
        self.assertIn("faq", result)
        self.assertIn("order", result)
        self.assertIn("evaluate", result)

    def test_explicit_help_command(self):
        """Verify that --help displays help and exits successfully."""

        output = io.StringIO()

        with patch("sys.argv", ["glab-927-6-1", "--help"]):
            with redirect_stdout(output):
                with self.assertRaises(SystemExit) as context:
                    main()

        self.assertEqual(context.exception.code, 0)
        self.assertIn(
            "NovaMart AI Customer Support",
            output.getvalue(),
        )

    def test_faq_workflow_routing(self):
        """Verify that the FAQ argument invokes the FAQ workflow."""

        with patch("sys.argv", ["glab-927-6-1", "faq"]):
            with patch(
                "glab_927_6_1.customer_support.main"
            ) as mock_faq:

                main()

                mock_faq.assert_called_once_with()

    def test_order_workflow_routing(self):
        """Verify that the order argument invokes order support."""

        with patch("sys.argv", ["glab-927-6-1", "order"]):
            with patch(
                "glab_927_6_1.order_support.main"
            ) as mock_order:

                main()

                mock_order.assert_called_once_with()

    def test_evaluation_workflow_routing(self):
        """Verify evaluation routing without running experiments."""

        with patch("sys.argv", ["glab-927-6-1", "evaluate"]):
            with patch(
                "glab_927_6_1.evaluation.main"
            ) as mock_evaluation:

                main()

                mock_evaluation.assert_called_once_with()

    def test_invalid_workflow_argument(self):
        """Verify that unsupported workflow arguments are rejected."""

        error_output = io.StringIO()

        with patch(
            "sys.argv",
            ["glab-927-6-1", "invalid"],
        ):
            with redirect_stderr(error_output):
                with self.assertRaises(SystemExit) as context:
                    main()

        self.assertEqual(context.exception.code, 2)
        self.assertIn(
            "invalid choice",
            error_output.getvalue(),
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
