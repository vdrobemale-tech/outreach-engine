import time
import requests
from typing import List
from config.settings import settings
from config.constants import HTTP_TOO_MANY_REQUESTS, HTTP_UNAUTHORIZED
from models.contact import Contact
from utils.helpers import APIError, RateLimitError, safe_get, retry_on_rate_limit
from utils.logger import logger


class ProspeoService:
    def __init__(self):
        self.base_url = settings.PROSPEO_BASE_URL
        self.api_key = settings.PROSPEO_API_KEY
        self.timeout = settings.REQUEST_TIMEOUT
        self.session = requests.Session()
        self.session.headers.update({
            "X-KEY": self.api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        })

    @retry_on_rate_limit()
    def find_contacts(self, domain: str) -> List[Contact]:
        url = f"{self.base_url}/domain-search"
        payload = {
            "company": domain,
            "limit": settings.MAX_CONTACTS_PER_COMPANY,
            "required_field": "linkedin",
        }

        logger.debug(f"ProspeoService: POST {url} | domain={domain}")

        try:
            response = self.session.post(url, json=payload, timeout=self.timeout)
        except requests.RequestException as e:
            raise APIError(f"ProspeoService network error: {e}")

        if response.status_code == HTTP_TOO_MANY_REQUESTS:
            raise RateLimitError("Prospeo rate limit hit", status_code=429)
        if response.status_code == HTTP_UNAUTHORIZED:
            raise APIError("Prospeo: invalid API key", status_code=401)
        if not response.ok:
            raise APIError(f"Prospeo error {response.status_code}: {response.text[:300]}", status_code=response.status_code)

        data = response.json()
        contacts = []
        target_titles_lower = [t.lower() for t in settings.TARGET_TITLES]

        for item in data.get("response", {}).get("results", []):
            title = safe_get(item, "job_title", default="")
            if not any(t in title.lower() for t in target_titles_lower):
                continue

            full_name = " ".join(filter(None, [
                safe_get(item, "first_name", default=""),
                safe_get(item, "last_name", default=""),
            ])).strip()
            if not full_name:
                continue

            contacts.append(Contact(
                name=full_name,
                title=title,
                company=domain,
                linkedin=safe_get(item, "linkedin_url") or safe_get(item, "linkedin"),
            ))

        time.sleep(settings.RATE_LIMIT_DELAY)
        logger.debug(f"ProspeoService: found {len(contacts)} contacts for {domain}")
        return contacts