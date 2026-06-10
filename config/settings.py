import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    OCEAN_API_KEY: str = os.getenv("OCEAN_API_KEY", "")
    PROSPEO_API_KEY: str = os.getenv("PROSPEO_API_KEY", "")
    EASYREACH_API_KEY: str = os.getenv("EASYREACH_API_KEY", "")
    BREVO_API_KEY: str = os.getenv("BREVO_API_KEY", "")

    SENDER_NAME: str = os.getenv("SENDER_NAME", "Ritik")
    SENDER_EMAIL: str = os.getenv("SENDER_EMAIL", "")

    OCEAN_BASE_URL: str = "https://api.ocean.io/v1"
    PROSPEO_BASE_URL: str = "https://api.prospeo.io/v1"
    EASYREACH_BASE_URL: str = "https://api.easyreach.io/v1"
    BREVO_BASE_URL: str = "https://api.brevo.com/v3"

    MAX_COMPANIES: int = int(os.getenv("MAX_COMPANIES", "20"))
    MAX_CONTACTS_PER_COMPANY: int = int(os.getenv("MAX_CONTACTS_PER_COMPANY", "5"))
    REQUEST_TIMEOUT: int = int(os.getenv("REQUEST_TIMEOUT", "30"))
    RATE_LIMIT_DELAY: float = float(os.getenv("RATE_LIMIT_DELAY", "1.0"))

    TARGET_TITLES: list = [
        "CEO", "Founder", "Co-Founder", "CTO",
        "VP Engineering", "VP Product", "Head of Engineering",
    ]

    OUTPUT_DIR: str = "output"
    LOGS_DIR: str = "logs"

    def validate(self):
        missing = []
        for key in ["OCEAN_API_KEY", "PROSPEO_API_KEY", "EASYREACH_API_KEY", "BREVO_API_KEY", "SENDER_EMAIL"]:
            if not getattr(self, key):
                missing.append(key)
        if missing:
            raise EnvironmentError(
                f"Missing required environment variables: {', '.join(missing)}\n"
                "Please configure them in your .env file."
            )


settings = Settings()