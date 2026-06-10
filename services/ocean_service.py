import time
import requests
from typing import List
from config.settings import settings
from config.constants import HTTP_TOO_MANY_REQUESTS, HTTP_UNAUTHORIZED
from models.company import Company
from utils.helpers import APIError, RateLimitError, safe_get, retry_on_rate_limit
from utils.logger import logger


class OceanService:
    def __init__(self):
        self.base_url = settings.OCEAN_BASE_URL
        self.api_key = settings.OCEAN_API_KEY
        self.timeout = settings.REQUEST_TIMEOUT
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        })

    @retry_on_rate_limit()
    def find_similar_companies(self, domain: str, limit: int = None) -> List[Company]:
        limit = limit or settings.MAX_COMPANIES
        url = f"{self.base_url}/companies/lookalike"
        payload = {
            "domain": domain,
            "limit": limit,
            "filters": {"similar_to": domain},
        }

        logger.debug(f"OceanService: POST {url} | domain={domain} limit={limit}")

        try:
            response = self.session.post(url, json=payload, timeout=self.timeout)
        except requests.RequestException as e:
            raise APIError(f"OceanService network error: {e}")

        if response.status_code == HTTP_TOO_MANY_REQUESTS:
            raise RateLimitError("Ocean.io rate limit hit", status_code=429)
        if response.status_code == HTTP_UNAUTHORIZED:
            raise APIError("Ocean.io: invalid API key", status_code=401)
        if not response.ok:
            raise APIError(f"Ocean.io error {response.status_code}: {response.text[:300]}", status_code=response.status_code)

        data = response.json()
        companies = []

        for item in data.get("companies", []):
            name = safe_get(item, "name") or safe_get(item, "company_name")
            domain_val = safe_get(item, "domain") or safe_get(item, "website")
            if not name or not domain_val:
                continue
            companies.append(Company(
                name=name,
                domain=domain_val.replace("https://", "").replace("http://", "").strip("/"),
                industry=safe_get(item, "industry"),
                size=safe_get(item, "employee_count"),
                description=safe_get(item, "description"),
            ))

        time.sleep(settings.RATE_LIMIT_DELAY)
        logger.debug(f"OceanService: found {len(companies)} companies for {domain}")
        return companies