from typing import List, Dict, Any
from isa_agent.models import AuditWorkingPaper, PitfallRule

class PitfallDetector:
    def __init__(self, rules: List[PitfallRule] = None):
        self.rules: List[PitfallRule] = rules if rules is not None else []

    def add_rule(self, rule: PitfallRule) -> None:
        self.rules.append(rule)

    def detect_pitfalls(self, wp: AuditWorkingPaper) -> List[Dict[str, Any]]:
        warnings = []
        procedures_text = " ".join(wp.procedures)
        evidence_text = " ".join(wp.evidence)
        combined_text = f"{wp.title} {wp.account_name} {wp.objective} {procedures_text} {evidence_text}"

        for rule in self.rules:
            # Check if the rule applies to this working paper
            category_applies = (
                rule.account_category == "ALL" or
                rule.account_category in combined_text or
                ("샘플링" in rule.account_category and any(kw in combined_text for kw in ["샘플", "테스팅", "추출", "선택"])) or
                any(kw in wp.account_name or kw in wp.title for kw in rule.account_category.split("/"))
            )

            if category_applies:
                # If required check condition keyword is missing from working paper
                if rule.check_condition_keyword not in combined_text:
                    warnings.append({
                        "rule_id": rule.rule_id,
                        "title": rule.title,
                        "isa_ref": rule.isa_ref,
                        "risk_level": rule.risk_level,
                        "description": rule.description,
                        "remedy_guide": rule.remedy_guide
                    })
        return warnings


