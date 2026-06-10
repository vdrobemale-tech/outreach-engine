from typing import List
from services.prospeo_service import ProspeoService
from models.company import Company
from models.contact import Contact
from utils.file_handler import save_json
from utils.helpers import APIError
from utils.logger import logger
from config.constants import CONTACTS_FILE


class Stage2FindContacts:
    def __init__(self):
        self.service = ProspeoService()

    def run(self, companies: List[Company]) -> List[Contact]:
        logger.info(f"\n[2/4] Finding decision makers for {len(companies)} companies...")
        all_contacts: List[Contact] = []

        for i, company in enumerate(companies, 1):
            logger.debug(f"  [{i}/{len(companies)}] Searching contacts for {company.domain}...")
            try:
                contacts = self.service.find_contacts(company.domain)
                all_contacts.extend(contacts)
                if contacts:
                    logger.debug(f"    → {len(contacts)} contacts found for {company.name}")
            except APIError as e:
                logger.warning(f"  Skipping {company.domain}: {e}")
                continue

        if not all_contacts:
            logger.warning("Stage 2: No contacts found across all companies.")
            return []

        save_json(all_contacts, CONTACTS_FILE)
        logger.info(f"Found {len(all_contacts)} contacts → saved to {CONTACTS_FILE}")
        return all_contacts