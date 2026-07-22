import pytest
from isa_agent.models import AuditWorkingPaper
from isa_agent.review_engine import WorkingPaperReviewEngine

def test_should_validate_working_paper_completeness_by_isa_230():
    reviewer = WorkingPaperReviewEngine()
    
    # Incomplete working paper (missing conclusion & reviewed_by)
    incomplete_wp = AuditWorkingPaper(
        paper_id="WP-C100",
        title="유형자산 실무 조서",
        account_name="유형자산",
        prepared_by="김신입",
        prepared_date="2026-01-18",
        objective="유형자산 실재성 및 취득원가 검증",
        procedures=["실물 실사 및 취득 증빙 확인"],
        evidence=["취득 세금계산서"],
        conclusion="", # empty conclusion!
        reviewed_by=None # missing review signature!
    )
    
    result = reviewer.validate_completeness(incomplete_wp)
    assert result["is_complete"] is False
    assert "conclusion" in result["missing_fields"]
    assert "reviewed_by" in result["missing_fields"]

    # Complete working paper
    complete_wp = AuditWorkingPaper(
        paper_id="WP-C101",
        title="유형자산 실무 조서",
        account_name="유형자산",
        prepared_by="김신입",
        prepared_date="2026-01-18",
        objective="유형자산 실재성 및 취득원가 검증",
        procedures=["실물 실사 및 취득 증빙 확인"],
        evidence=["취득 세금계산서"],
        conclusion="유형자산 기말 잔액은 적정하게 계상됨",
        reviewed_by="박매니저 회계사"
    )
    
    result_complete = reviewer.validate_completeness(complete_wp)
    assert result_complete["is_complete"] is True
    assert len(result_complete["missing_fields"]) == 0

def test_should_generate_constructive_review_comments():
    reviewer = WorkingPaperReviewEngine()
    
    incomplete_wp = AuditWorkingPaper(
        paper_id="WP-C100",
        title="유형자산 실무 조서",
        account_name="유형자산",
        prepared_by="김신입",
        prepared_date="2026-01-18",
        objective="유형자산 실재성 검증",
        procedures=["실물 실사 진행"],
        evidence=[], # missing evidence!
        conclusion="", # missing conclusion!
        reviewed_by=None
    )
    
    comments = reviewer.generate_review_comments(incomplete_wp)
    assert len(comments) >= 2
    # Should include constructive guide on missing conclusion and evidence
    assert any("결론(conclusion)" in comment or "감사결론" in comment for comment in comments)
    assert any("증거(evidence)" in comment or "감사증거" in comment for comment in comments)

def test_should_check_conclusion_consistency_with_audit_findings():
    reviewer = WorkingPaperReviewEngine()
    
    # Inconsistent working paper: procedures note unresolved difference ("차이 발생"), but conclusion says "이상 없음"
    inconsistent_wp = AuditWorkingPaper(
        paper_id="WP-C102",
        title="재고자산 실사 조서",
        account_name="재고자산",
        prepared_by="김신입",
        prepared_date="2026-01-19",
        objective="재고자산 실재성 및 수량 검증",
        procedures=["기말 재고실사 입회", "실사 결과 장부와 50,000,000원 불일치 차이 발생"],
        evidence=["재고실사 집계표"],
        conclusion="재고자산 기말 잔액은 적정하며 특이사항 및 이상 없음",
        reviewed_by="박매니저"
    )
    
    consistency = reviewer.check_conclusion_consistency(inconsistent_wp)
    assert consistency["is_consistent"] is False
    assert "차이" in consistency["reason"] or "불일치" in consistency["reason"]

    # Consistent working paper
    consistent_wp = AuditWorkingPaper(
        paper_id="WP-C103",
        title="재고자산 실사 조서",
        account_name="재고자산",
        prepared_by="김신입",
        prepared_date="2026-01-19",
        objective="재고자산 실재성 검증",
        procedures=["기말 재고실사 입회 및 장부 일치 확인"],
        evidence=["재고실사 집계표"],
        conclusion="재고자산 기말 잔액은 실사 결과 일치하여 이상 없음",
        reviewed_by="박매니저"
    )
    
    consistency_ok = reviewer.check_conclusion_consistency(consistent_wp)
    assert consistency_ok["is_consistent"] is True


