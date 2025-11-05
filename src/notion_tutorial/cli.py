# @CODE:ENV-001
"""
Command-line interface for tutorial generation.

This module provides the CLI entry point for the automated
Notion tutorial generation system.

@SPEC:NOTION-002-FR-001, FR-009 → @CODE:ENV-001
"""

import argparse
from typing import Optional


def create_parser() -> argparse.ArgumentParser:
    """
    Create argument parser for CLI.

    Returns:
        Configured ArgumentParser

    @SPEC:NOTION-002-FR-001
    """
    parser = argparse.ArgumentParser(
        description="Notion MCP-based Database Tutorial Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "--sql", required=True, help="Path to SQL file"
    )

    parser.add_argument(
        "--data", required=True, help="Path to CSV dataset"
    )

    parser.add_argument(
        "--notion-page",
        required=True,
        help="Notion parent page URL or ID",
    )

    parser.add_argument(
        "--reference",
        default="mysql/01_car/car.sql",
        help="Reference SQL file for style (default: mysql/01_car/car.sql)",
    )

    parser.add_argument(
        "--validate",
        type=bool,
        default=True,
        help="Enable MySQL validation (default: True)",
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging",
    )

    parser.add_argument(
        "--output-dir",
        default="output/",
        help="Output directory for intermediate files (default: output/)",
    )

    return parser


def main(args: Optional[list] = None) -> int:
    """
    Main entry point for CLI.

    Args:
        args: Command-line arguments (for testing)

    Returns:
        Exit code (0 for success, 1 for failure)

    @SPEC:NOTION-002-FR-001
    """
    parser = create_parser()
    parsed_args = parser.parse_args(args)

    # Placeholder implementation
    print("Tutorial generation CLI placeholder")
    return 0


if __name__ == "__main__":
    exit(main())
