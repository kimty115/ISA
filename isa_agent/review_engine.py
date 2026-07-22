from typing import Dict, Any, List
from isa_agent.models import AuditWorkingPaper

class WorkingPaperReviewEngine:
    REQUIRED_FIELDS = {
        "objective": "감사목적",
        "procedures": "수행절차",
        "evidence": "감사증거",
        "conclusion": "감사결론",
        "prepared_by": "작성자 Signature",
        "reviewed_by": "검토자 연서 Signature"
    }

    def validate_completeness(self, wp: AuditWorkingPaper) -> Dict[str, Any]:
        missing_fields = []
        
        if not wp.objective or not wp.objective.strip():
            missing_fields.append("objective")
        if not wp.procedures:
            missing_fields.append("procedures")
        if not wp.evidence:
            missing_fields.append("evidence")
        if not wp.conclusion or not wp.conclusion.strip():
            missing_fields.append("conclusion")
        if not wp.prepared_by or not wp.prepared_by.strip():
            missing_fields.append("prepared_by")
        if not wp.reviewed_by or not wp.reviewed_by.strip():
            missing_fields.append("reviewed_by")

        return {
            "paper_id": wp.paper_id,
            "is_complete": len(missing_fields) == 0,
            "missing_fields": missing_fields
        }

    def generate_review_comments(self, wp: AuditWorkingPaper) -> List[str]:
        validation = self.validate_completeness(wp)
        comments = []

        field_guides = {
            "objective": "[리뷰 피드백] 감사목적이 명시되지 않았습니다. ISA 230에 따라 수행할 감사절차의 목적을 기술해 주세요.",
            "procedures": "[리뷰 피드백] 수행절차가 비어있습니다. 구체적인 감사 테스팅 단계별 수행내역을 기록해 주세요.",
            "evidence": "[리뷰 피드백] 감사증거(evidence) 누락: 절차 수행 결과 수집된 증빙문서(세금계산서, 계약서, Confirmation 등) 목록을 첨부하세요.",
            "conclusion": "[리뷰 피드백] 감사결론(conclusion) 누락: 감사목적 달성 여부 및 최종 감사 의견 결론을 명확히 명시해 주세요.",
            "prepared_by": "[리뷰 피드백] 작성자 서명이 누락되었습니다.",
            "reviewed_by": "[리뷰 피드백] 검토자(In-charge/Manager) 연서 서명이 누락되었습니다."
        }

        for field in validation["missing_fields"]:
            if field in field_guides:
                comments.append(field_guides[field])

        return comments

    def check_conclusion_consistency(self, wp: AuditWorkingPaper) -> Dict[str, Any]:
        procedures_text = " ".join(wp.procedures)
        evidence_text = " ".join(wp.evidence)
        findings_text = f"{procedures_text} {evidence_text}"

        conflict_keywords = ["차이 발생", "불일치", "미회수", "오류 발견", "수정필요", "누락"]
        positive_conclusion_keywords = ["이상 없음", "적정", "적합", "문제 없음"]

        has_finding_issues = any(kw in findings_text for kw in conflict_keywords)
        conclusion_claims_clean = any(kw in wp.conclusion for kw in positive_conclusion_keywords)

        if has_finding_issues and conclusion_claims_clean:
            return {
                "is_consistent": False,
                "reason": "수행절차 또는 감사증거에 불일치/차이 발견 내용이 기재되어 있으나 결론은 '이상 없음/적정'으로 작성되어 논리적 불일치가 존재합니다."
            }

        return {
            "is_consistent": True,
            "reason": "감사수행 결과와 최종 결론이 논리적으로 일치합니다."
        }


