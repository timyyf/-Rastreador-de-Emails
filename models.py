"""
Modelos de dados do sistema
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Contact:
    company_name: str
    category: str
    country: str
    city: str
    website: str
    email: str
    phone: Optional[str] = None
    address: Optional[str] = None
    source: str = ""
    confidence: int = 0
    social_media: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "empresa": self.company_name,
            "categoria": self.category,
            "pais": self.country,
            "cidade": self.city,
            "website": self.website,
            "email": self.email,
            "telefone": self.phone or "",
            "endereco": self.address or "",
            "fonte": self.source,
            "confianca": f"{self.confidence}%",
            "redes_sociais": self.social_media,
        }
