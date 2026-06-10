from pydantic import BaseModel
from typing import Optional


class Company(BaseModel):
    name: str
    domain: str
    industry: Optional[str] = None
    size: Optional[str] = None
    description: Optional[str] = None

    def __repr__(self):
        return f"<Company name={self.name} domain={self.domain}>"