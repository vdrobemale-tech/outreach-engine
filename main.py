#!/usr/bin/env python3
"""
Cold Outreach Automation Engine
Usage: python main.py --domain stripe.com
"""

import sys
import argparse
import time

from utils.file_handler import ensure_output_dirs
from utils.validators import validate_domain, clean_domain
from utils.logger import logger
from config.settings import settings
from pipeline.stage1_find_companies import Stage1FindCompanies
from pipeline.stage2_find_contacts import Stage2FindContacts
from pipeline.stage3_verify_emails import Stage3VerifyEmails
from pipeline.stage4_send_emails import Stage4SendEmails


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Cold Outreach Automation Engine — B2B pipeline from a single domain.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --domain stripe.com
  python main.py --domain shopify.com --skip-send
        """,
    )
    parser.add_argument(
        "--domain",
        required=True,
        help="Seed company domain (e.g. stripe.com)",
    )
    parser.add_argument(
        "--skip-send",
        action="store_true",
        default=False,
        help="Run stages 1–3 only. Skip email sending.",
    )
    parser.add_argument(
        "--no-validate",
        action="store_true",
        default=False,
        help="Skip API key validation (useful for dry runs).",
    )
    return parser.parse_args()


def run_pipeline(domain: str, skip_send: bool = False) -> None:
    start = time.time()
    logger.info("=" * 60)
    logger.info(f"  Cold Outreach Engine — Seed domain: {domain}")
    logger.info("=" * 60)

    companies = Stage1FindCompanies().run(domain)
    if not companies:
        logger.error("Pipeline aborted: no companies found in Stage 1.")
        sys.exit(1)

    contacts = Stage2FindContacts().run(companies)
    if not contacts:
        logger.error("Pipeline aborted: no contacts found in Stage 2.")
        sys.exit(1)

    verified = Stage3VerifyEmails().run(contacts)
    if not verified:
        logger.error("Pipeline aborted: no verified emails in Stage 3.")
        sys.exit(1)

    if skip_send:
        logger.info("\n[4/4] Skipping email sending (--skip-send flag).")
    else:
        Stage4SendEmails().run(verified)

    elapsed = time.time() - start
    logger.info("\n" + "=" * 60)
    logger.info(f"  Pipeline completed successfully in {elapsed:.1f}s")
    logger.info("=" * 60)


def main():
    args = parse_args()
    ensure_output_dirs()

    domain = clean_domain(args.domain)
    if not validate_domain(domain):
        logger.error(f"Invalid domain: '{domain}'. Please provide a valid domain like stripe.com")
        sys.exit(1)

    if not args.no_validate:
        try:
            settings.validate()
        except EnvironmentError as e:
            logger.error(str(e))
            sys.exit(1)

    run_pipeline(domain, skip_send=args.skip_send)


if __name__ == "__main__":
    main()