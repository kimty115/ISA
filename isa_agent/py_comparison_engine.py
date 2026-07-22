from typing import Dict, Any, List
from isa_agent.models import AuditWorkingPaper

class PriorYearComparisonEngine:
    def pair_working_papers(self, cy_wp: AuditWorkingPaper, py_wp: AuditWorkingPaper) -> Dict[str, Any]:
        return {
            "current_year_id": cy_wp.paper_id,
            "prior_year_id": py_wp.paper_id,
            "account_name": cy_wp.account_name,
            "cy_wp": cy_wp,
            "py_wp": py_wp
        }

    def check_unreflected_findings(self, cy_wp: AuditWorkingPaper, py_wp: AuditWorkingPaper) -> Dict[str, Any]:
        finding_keywords = ["감사수정사항", "지적사항", "조정분개", "이월", "추가 설정"]
        py_text = f"{py_wp.conclusion} {' '.join(py_wp.procedures)} {' '.join(py_wp.evidence)}"
        cy_text = f"{cy_wp.conclusion} {' '.join(cy_wp.procedures)} {' '.join(cy_wp.evidence)}"

        py_findings = [kw for kw in finding_keywords if kw in py_text]

        if py_findings:
            # Check if current year procedures/evidence verify electric year findings
            checked_in_cy = any(kw in cy_text for kw in ["전기", "수정사항", "이월", "반영 확인"])
            if not checked_in_cy:
                return {
                    "has_unreflected_finding": True,
                    "finding_details": f"전기 조서에서 중요 지적사항({', '.join(py_findings)})이 발견되었으나, 당기 조서에 이에 대한 검토 및 반영 확인 절차가 누락되었습니다.",
                    "py_ref": py_wp.paper_id
                }

        return {
            "has_unreflected_finding": False,
            "finding_details": "전기 지적사항이 당기 조서에 정상적으로 확인되었습니다.",
            "py_ref": py_wp.paper_id
        }

    def detect_blind_roll_forward(
        self,
        cy_wp: AuditWorkingPaper,
        py_wp: AuditWorkingPaper,
        environmental_changes: List[str] = None
    ) -> Dict[str, Any]:
        env_changes = environmental_changes or []
        
        # Check procedure similarity
        cy_proc = set(cy_wp.procedures)
        py_proc = set(py_wp.procedures)

        # High similarity (or identical procedures)
        procedures_identical = (cy_proc == py_proc) or (cy_wp.procedures == py_wp.procedures)

        if procedures_identical and env_changes:
            return {
                "is_blind_roll_forward": True,
                "warning_message": (
                    f"[경고] 당기 환경 변화({', '.join(env_changes)})가 존재함에도 불구하고, "
                    f"전기 조서의 감사절차가 단순 복사(Roll-forward)되었습니다. 추가적인 감사절차가 필요합니다."
                )
            }

        return {
            "is_blind_roll_forward": False,
            "warning_message": "당기 환경 변화에 따른 감사절차가 적절히 반영되었습니다."
        }


