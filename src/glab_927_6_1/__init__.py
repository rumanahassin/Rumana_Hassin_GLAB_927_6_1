
"""NovaMart AI customer support application."""

import argparse


def main() -> None:
    """Provide the main command-line interface."""

    parser = argparse.ArgumentParser(
        prog="glab-927-6-1",
        description=(
            "NovaMart AI Customer Support Application - "
            "GLAB 927.6.1"
        ),
        epilog=(
            "Developed by Rumana Hassin for Per Scholas. "
            "This application uses fictional customer support "
            "and order information for educational purposes."
        ),
    )

    parser.add_argument(
        "workflow",
        nargs="?",
        choices=["faq", "order", "evaluate"],
        help="Select the customer support workflow to execute.",
    )

    args = parser.parse_args()

    if args.workflow == "faq":
        from glab_927_6_1.customer_support import main as faq_main

        faq_main()

    elif args.workflow == "order":
        from glab_927_6_1.order_support import main as order_main

        order_main()

    elif args.workflow == "evaluate":
        from glab_927_6_1.evaluation import main as evaluation_main

        evaluation_main()

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
