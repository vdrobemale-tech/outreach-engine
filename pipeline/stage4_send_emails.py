from typing import List
from services.brevo_service import BrevoService
from models.contact import Contact
from models.outreach import OutreachResult, OutreachStatus
from utils.file_handler import save_json
from utils.validators import sanitize_name
from utils.helpers import APIError
from utils.logger import logger
from config.constants import SENT_EMAILS_FILE, EMAIL_PROMPT_FILE
from config.settings import settings


class Stage4SendEmails:
    def __init__(self):
        self.service = BrevoService()
        self.email_template = self._load_template()

    def _load_template(self) -> str:
        try:
            with open(EMAIL_PROMPT_FILE, "r", encoding="utf-8") as f:
                return f.read()
        except FileNotFoundError:
            logger.warning(f"Email template not found at {EMAIL_PROMPT_FILE}. Using default.")
            return (
                "Subject: Quick idea for {company_name}\n\n"
                "Hi {first_name},\n\n"
                "I noticed {company_name} is scaling engineering efforts.\n\n"
                "I build automation systems that reduce repetitive workflows and operational overhead.\n\n"
                "Would love to connect and share some ideas.\n\n"
                "Best,\n"
                "{sender_name}"
            )

    def _build_email(self, contact: Contact) -> tuple[str, str]:
        company_display = contact.company.replace(".com", "").replace(".io", "").capitalize()
        first_name = sanitize_name(contact.name)

        filled = self.email_template.format(
            first_name=first_name,
            company_name=company_display,
            sender_name=settings.SENDER_NAME,
            title=contact.title,
        )

        lines = filled.strip().splitlines()
        subject_line = ""
        body_lines = []

        for i, line in enumerate(lines):
            if line.lower().startswith("subject:"):
                subject_line = line.split(":", 1)[1].strip()
            else:
                body_lines.extend(lines[i:])
                break

        body = "\n".join(body_lines).strip()
        subject = subject_line or f"Quick idea for {company_display}"
        return subject, body

    def run(self, contacts: List[Contact]) -> List[OutreachResult]:
        logger.info(f"\n[4/4] Sending outreach to {len(contacts)} verified contacts...")
        results: List[OutreachResult] = []

        for i, contact in enumerate(contacts, 1):
            if not contact.email:
                results.append(OutreachResult(
                    email="unknown", name=contact.name, company=contact.company,
                    status=OutreachStatus.SKIPPED, error="No email address",
                ))
                continue

            subject, body = self._build_email(contact)
            logger.debug(f"  [{i}/{len(contacts)}] Sending to {contact.email} | {subject!r}")

            try:
                success = self.service.send_email(
                    to_email=contact.email,
                    to_name=contact.name,
                    subject=subject,
                    body=body,
                )
                status = OutreachStatus.SENT if success else OutreachStatus.FAILED
                results.append(OutreachResult(
                    email=contact.email, name=contact.name,
                    company=contact.company, subject=subject, status=status,
                ))
            except APIError as e:
                logger.warning(f"  Failed to send to {contact.email}: {e}")
                results.append(OutreachResult(
                    email=contact.email, name=contact.name, company=contact.company,
                    subject=subject, status=OutreachStatus.FAILED, error=str(e),
                ))

        sent = [r for r in results if r.status == OutreachStatus.SENT]
        save_json(
            [{"email": r.email, "status": r.status.value} for r in results],
            SENT_EMAILS_FILE,
        )
        logger.info(f"Sent {len(sent)}/{len(contacts)} emails → saved to {SENT_EMAILS_FILE}")
        return results