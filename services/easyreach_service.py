import time
import requests
from config.settings import settings
from config.constants import HTTP_TOO_MANY_REQUESTS, HTTP_UNAUTHORIZED
from models.contact import Contact
from utils.helpers import APIError, RateLimitError, safe_get, retry_on_rate_limit
from utils.validators import validate_email
from utils.logger import logger


class EasyReachService:
    def __init__(self):
        self.base_url = settings.EASYREACH_BASE_URL
        self.api_key = settings.EASYREACH_API_KEY
        self.timeout = settings.REQUEST_TIMEOUT
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        })

    @retry_on_rate_limit()
    def resolve_email(self, contact: Contact) -> Contact:
        url = f"{self.base_url}/email/find"
        payload = {
            "full_name": contact.name,
            "company_domain": contact.company,
            "linkedin_url": contact.linkedin or "",
        }

        logger.debug(f"EasyReachService: resolving email for {contact.name} @ {contact.company}")

        try:
            response = self.session.post(url, json=payload, timeout=self.timeout)
        except requests.RequestException as e:
            raise APIError(f"EasyReachService network error: {e}")

        if response.status_code == HTTP_TOO_MANY_REQUESTS:
            raise RateLimitError("EasyReach rate limit hit", status_code=429)
        if response.status_code == HTTP_UNAUTHORIZED:
            raise APIError("EasyReach: invalid API key", status_code=401)
        if not response.ok:
            logger.warning(f"EasyReachService: {response.status_code} for {contact.name} — skipping")
            contact.verified = False
            return contact

        data = response.json()
        email = safe_get(data, "email") or safe_get(data, "data", "email")
        verified = safe_get(data, "verified", default=False) or safe_get(data, "data", "verified", default=False)

        if email and validate_email(email):
            contact.email = email
            contact.verified = bool(verified)
        else:
            contact.verified = False

        time.sleep(settings.RATE_LIMIT_DELAY)
        return contact