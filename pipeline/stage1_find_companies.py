from typing import List
from services.ocean_service import OceanService
from models.company import Company
from utils.file_handler import save_json
from utils.helpers import APIError
from utils.logger import logger
from config.constants import COMPANIES_FILE
from config.settings import settings


class Stage1FindCompanies:
    def __init__(self):
        self.service = OceanService()

    def run(self, domain: str) -> List[Company]:
        logger.info(f"\n[1/4] Finding lookalike companies for: {domain}")
        try:
            companies = self.service.find_similar_companies(domain, limit=settings.MAX_COMPANIES)
        except APIError as e:
            logger.error(f"Stage 1 failed: {e}")
            return []

        if not companies:
            logger.warning("Stage 1: No companies found. Check API key or domain validity.")
            return []

        save_json(companies, COMPANIES_FILE)
        logger.info(f"Found {len(companies)} companies → saved to {COMPANIES_FILE}")
        return companies