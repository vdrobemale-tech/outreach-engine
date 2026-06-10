import time
import requests
from config.settings import settings
from config.constants import HTTP_TOO_MANY_REQUESTS, HTTP_UNAUTHORIZED
from utils.helpers import APIError, RateLimitError, retry_on_rate_limit
from utils.logger import logger


class BrevoService:
    def __init__(self):
        self.base_url = settings.BREVO_BASE_URL
        self.api_key = settings.BREVO_API_KEY
        self.timeout = settings.REQUEST_TIMEOUT
        self.session = requests.Session()
        self.session.headers.update({
            "api-key": self.api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        })

    @retry_on_rate_limit()
    def send_email(self, to_email: str, to_name: str, subject: str, body: str) -> bool:
        url = f"{self.base_url}/smtp/email"
        payload = {
            "sender": {"name": settings.SENDER_NAME, "email": settings.SENDER_EMAIL},
            "to": [{"email": to_email, "name": to_name}],
            "subject": subject,
            "textContent": body,
        }

        logger.debug(f"BrevoService: sending email to {to_email} | subject={subject!r}")

        try:
            response = self.session.post(url, json=payload, timeout=self.timeout)
        except requests.RequestException as e:
            raise APIError(f"BrevoService network error: {e}")

        if response.status_code == HTTP_TOO_MANY_REQUESTS:
            raise RateLimitError("Brevo rate limit hit", status_code=429)
        if response.status_code == HTTP_UNAUTHORIZED:
            raise APIError("Brevo: invalid API key", status_code=401)
        if not response.ok:
            logger.warning(f"BrevoService: failed to send to {to_email} — {response.status_code}: {response.text[:200]}")
            return False

        time.sleep(settings.RATE_LIMIT_DELAY)
        return True