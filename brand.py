"""ZARCHSTRUC — Product Identity (single source of truth)."""
from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class Brand:
    product_name: str = "ZARCHSTRUC"
    full_name: str = "Architectural Structural Engineering"
    subtitle: str = "Structural Analysis, Design & Detailing for Architecture"
    developer: str = "IZENTH LAB"
    creator: str = "Hayyu Abdillah Nurfaiz"
    author: str = "Hayyu Abdillah Nurfaiz"
    product_owner: str = "Hayyu Abdillah Nurfaiz"
    contact: str = "hayyuabdillahnf@gmail.com"
    ai_partner: str = "DeepSeek"
    category: str = "Educational Engineering Software"
    primary_audience: str = "Architecture students"
    brand_tagline: str = "Engineering Beyond Limits"
    product_tagline: str = "Making Structural Engineering Simpler."
    copyright: str = "© 2026 IZENTH LAB. All rights reserved."
    version: str = "5.0-A-preview"
    license: Optional[str] = None

    def splash_text(self) -> str:
        return f"""{self.developer}
{self.product_name}
{self.subtitle}
{self.category}

Created & Directed by {self.creator}
Founder & Product Owner
{self.contact}

Developed under {self.developer}
AI-Assisted Development with {self.ai_partner}
Version: {self.version}

{self.product_tagline}
{self.copyright}"""

    def footer_text(self) -> str:
        return f"{self.product_name} | Developed under {self.developer}"

    def to_dict(self):
        return asdict(self)


BRAND = Brand()


def get_brand() -> Brand:
    return BRAND