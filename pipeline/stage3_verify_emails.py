from typing import List
from services.easyreach_service import EasyReachService
from models.contact import Contact
from utils.file_handler import save_json
from utils.helpers import APIError
from utils.logger import logger
from config.constants import VERIFIED_EMAILS_FILE


class Stage3VerifyEmails:
    def __init__(self):
        self.service = EasyReachService()

    def run(self, contacts: List[Contact]) -> List[Contact]:
        logger.info(f"\n[3/4] Resolving verified emails for {len(contacts)} contacts...")
        verified: List[Contact] = []

        for i, contact in enumerate(contacts, 1):
            logger.debug(f"  [{i}/{len(contacts)}] Resolving email for {contact.name} @ {contact.company}...")
            try:
                contact = self.service.resolve_email(contact)
                if contact.email and contact.verified:
                    verified.append(contact)
                    logger.debug(f"    ✓ {contact.email} (verified)")
                else:
                    logger.debug(f"    ✗ No verified email for {contact.name}")
            except APIError as e:
                logger.warning(f"  Skipping {contact.name}: {e}")
                continue

        if not verified:
            logger.warning("Stage 3: No verified emails found.")
            return []

        save_json(
            [{"name": c.name, "email": c.email, "verified": c.verified} for c in verified],
            VERIFIED_EMAILS_FILE,
        )
        logger.info(f"Verified {len(verified)} emails → saved to {VERIFIED_EMAILS_FILE}")
        return verified