from pydantic import BaseModel
from typing import Optional
from enum import Enum


class OutreachStatus(str, Enum):
    SENT = "sent"
    FAILED = "failed"
    SKIPPED = "skipped"


class OutreachResult(BaseModel):
    email: str
    name: str
    company: str
    subject: Optional[str] = None
    status: OutreachStatus
    error: Optional[str] = None

    def __repr__(self):
        return f"<OutreachResult email={self.email} status={self.status}>"