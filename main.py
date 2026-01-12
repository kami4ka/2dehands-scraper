#!/usr/bin/env python3
"""CLI entry point for 2dehands.be scraper."""

import argparse
import logging
import os
import sys

from config import (
    CATEGORIES,
    DEFAULT_CATEGORIES,
    DEFAULT_CSV_FILENAME,
    DEFAULT_JSON_FILENAME,
    DEFAULT_OUTPUT_DIR,
)
from scraper import TwedehandsScraper


def setup_logging(verbose: bool = False) -> None:
    """Configure logging."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def list_categories() -> None:
    """Print available categories."""
    print("\nAvailable categories:\n")
    for slug, name in sorted(CATEGORIES.items()):
        print(f"  {slug:<50} {name}")
    print()


def main() -> int:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Scrape product listings from 2dehands.be",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py -v
  python main.py --categories "computers-en-software/windows-laptops" -v
  python main.py --pages 3 -v
  python main.py --all-categories -v
  python main.py --list-categories
        """,
    )

    parser.add_argument(
        "-c",
        "--categories",
        nargs="+",
        help="Categories to scrape (space-separated slugs)",
    )
    parser.add_argument(
        "-p",
        "--pages",
        type=int,
        default=1,
        help="Number of pages to scrape per category (default: 1)",
    )
    parser.add_argument(
        "-a",
        "--all-categories",
        action="store_true",
        help="Scrape all available categories",
    )
    parser.add_argument(
        "-l",
        "--list-categories",
        action="store_true",
        help="List all available categories and exit",
    )
    parser.add_argument(
        "-o",
        "--output-csv",
        default=os.path.join(DEFAULT_OUTPUT_DIR, DEFAULT_CSV_FILENAME),
        help=f"Output CSV file path (default: {DEFAULT_OUTPUT_DIR}/{DEFAULT_CSV_FILENAME})",
    )
    parser.add_argument(
        "-j",
        "--output-json",
        default=os.path.join(DEFAULT_OUTPUT_DIR, DEFAULT_JSON_FILENAME),
        help=f"Output JSON file path (default: {DEFAULT_OUTPUT_DIR}/{DEFAULT_JSON_FILENAME})",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable verbose logging",
    )

    args = parser.parse_args()

    if args.list_categories:
        list_categories()
        return 0

    setup_logging(args.verbose)
    logger = logging.getLogger(__name__)

    # Determine categories to scrape
    if args.all_categories:
        categories = list(CATEGORIES.keys())
    elif args.categories:
        categories = args.categories
    else:
        categories = DEFAULT_CATEGORIES

    # Validate categories
    invalid = [c for c in categories if c not in CATEGORIES]
    if invalid:
        logger.error(f"Invalid categories: {invalid}")
        logger.info("Use --list-categories to see available options")
        return 1

    logger.info(f"Starting scrape of {len(categories)} categories, {args.pages} pages each")

    try:
        scraper = TwedehandsScraper()
        collection = scraper.scrape_categories(categories, args.pages)

        if len(collection) > 0:
            # Ensure output directory exists
            os.makedirs(os.path.dirname(args.output_csv) or ".", exist_ok=True)

            # Export results
            collection.to_csv(args.output_csv)
            logger.info(f"Saved {len(collection)} listings to {args.output_csv}")

            collection.to_json(args.output_json)
            logger.info(f"Saved {len(collection)} listings to {args.output_json}")
        else:
            logger.warning("No listings found")

        return 0

    except ValueError as e:
        logger.error(str(e))
        return 1
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
        return 130


if __name__ == "__main__":
    sys.exit(main())
