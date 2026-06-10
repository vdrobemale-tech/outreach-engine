from pydantic import BaseModel
from typing import Optional


class Contact(BaseModel):
    name: str
    title: str
    company: str
    linkedin: Optional[str] = None
    email: Optional[str] = None
    verified: Optional[bool] = None

    def __repr__(self):
        return f"<Contact name={self.name} title={self.title} company={self.company}>"