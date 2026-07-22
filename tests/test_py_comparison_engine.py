import pytest
from isa_agent.models import AuditWorkingPaper
from isa_agent.py_comparison_engine import PriorYearComparisonEngine

def test_should_load_and_parse_prior_year_working_paper():
    engine = PriorYearComparisonEngine()
    
    cy_wp = AuditWorkingPaper(
        paper_id="WP-CY-100",
        title="2025기말 매출채권 조서",
        account_name="매출채권",
        prepared_by="김신입",
        prepared_date="2026-01-15",
        objective="매출채권 잔액 검증",
        procedures=["거래처 실증확인서 발송 및 회수"],
        evidence=["확인서"],
        conclusion="잔액 적정함",
        prior_year_ref="WP-PY-100"
    )
    
    py_wp = AuditWorkingPaper(
        paper_id="WP-PY-100",
        title="2024기말 매출채권 조서",
        account_name="매출채권",
        prepared_by="이전기",
        prepared_date="2025-01-15",
        objective="매출채권 잔액 검증",
        procedures=["전기 거래처 실증확인서 발송"],
        evidence=["전기 확인서"],
        conclusion="전기 대손충당금 10,000,000원 추가 설정 감사조정 반영"
    )
    
    paired_data = engine.pair_working_papers(cy_wp, py_wp)
    assert paired_data["current_year_id"] == "WP-CY-100"
    assert paired_data["prior_year_id"] == "WP-PY-100"
    assert paired_data["account_name"] == "매출채권"

def test_should_detect_unreflected_prior_year_audit_findings_or_adjustments():
    engine = PriorYearComparisonEngine()
    
    cy_wp = AuditWorkingPaper(
        paper_id="WP-CY-100",
        title="2025기말 매출채권 조서",
        account_name="매출채권",
        prepared_by="김신입",
        prepared_date="2026-01-15",
        objective="매출채권 잔액 검증",
        procedures=["거래처 실증확인서 발송 및 잔액 확인"], # 전기 지적사항 반영 확인 절차 누락!
        evidence=["확인서"],
        conclusion="잔액 적정함",
        prior_year_ref="WP-PY-100"
    )
    
    py_wp = AuditWorkingPaper(
        paper_id="WP-PY-100",
        title="2024기말 매출채권 조서",
        account_name="매출채권",
        prepared_by="이전기",
        prepared_date="2025-01-15",
        objective="매출채권 잔액 검증",
        procedures=["전기 감사수정사항 반영 확인"],
        evidence=["전기 조정분개"],
        conclusion="전기 대손충당금 10,000,000원 감사수정사항 발생 및 이월 관리 필요"
    )
    
    result = engine.check_unreflected_findings(cy_wp, py_wp)
    assert result["has_unreflected_finding"] is True
    assert "감사수정사항" in result["finding_details"]
    assert "WP-PY-100" in result["py_ref"]

def test_should_flag_blind_copy_paste_from_prior_year():
    engine = PriorYearComparisonEngine()
    
    # Exact copy-paste of procedures and objectives
    cy_wp = AuditWorkingPaper(
        paper_id="WP-CY-200",
        title="2025기말 수익인식 조서",
        account_name="매출액",
        prepared_by="김신입",
        prepared_date="2026-01-18",
        objective="매출 발생 사실 및 기말 컷오프 검증",
        procedures=["상위 10개 거래처 매출계약서 검토", "기말 전후 5일 컷오프 테스팅"],
        evidence=["매출계약서", "출하증빙"],
        conclusion="수익인식 기말 잔액 적정함",
        prior_year_ref="WP-PY-200"
    )
    
    py_wp = AuditWorkingPaper(
        paper_id="WP-PY-200",
        title="2024기말 수익인식 조서",
        account_name="매출액",
        prepared_by="이전기",
        prepared_date="2025-01-18",
        objective="매출 발생 사실 및 기말 컷오프 검증",
        procedures=["상위 10개 거래처 매출계약서 검토", "기말 전후 5일 컷오프 테스팅"],
        evidence=["매출계약서", "출하증빙"],
        conclusion="수익인식 기말 잔액 적정함"
    )
    
    # Environmental changes in current year (e.g. significant risk increase)
    env_changes = ["신규 복합계약 모델 도입으로 인한 수익인식 유의적 위험 증가"]
    
    result = engine.detect_blind_roll_forward(cy_wp, py_wp, environmental_changes=env_changes)
    assert result["is_blind_roll_forward"] is True
    assert "유의적 위험" in result["warning_message"] or "단순 복사" in result["warning_message"]


