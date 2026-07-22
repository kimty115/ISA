from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class ISAStandardKnowledgeItem:
    standard_number: str
    title: str
    paragraph: str
    category: str
    description: str
    audit_procedures: List[str] = field(default_factory=list)

@dataclass
class AuditWorkingPaper:
    paper_id: str
    title: str
    account_name: str
    prepared_by: str
    prepared_date: str
    objective: str
    procedures: List[str] = field(default_factory=list)
    evidence: List[str] = field(default_factory=list)
    conclusion: str = ""
    prior_year_ref: Optional[str] = None
    reviewed_by: Optional[str] = None
    review_comments: List[str] = field(default_factory=list)

@dataclass
class PitfallRule:
    rule_id: str
    title: str
    isa_ref: str
    account_category: str
    risk_level: str
    check_condition_keyword: str
    description: str
    remedy_guide: str
