from dataclasses import dataclass, field
from typing import List

@dataclass
class ISAStandardKnowledgeItem:
    standard_number: str
    title: str
    paragraph: str
    category: str
    description: str
    audit_procedures: List[str] = field(default_factory=list)
