import pytest
from isa_agent.models import ISAStandardKnowledgeItem

def test_should_create_isa_standard_knowledge_item():
    item = ISAStandardKnowledgeItem(
        standard_number="ISA 505",
        title="외부확인 (External Confirmations)",
        paragraph="ISA 505.A10",
        category="실증절차",
        description="금융기관 및 채권채무 실증확인서 발송 및 미회수 시 대체절차 수행",
        audit_procedures=[
            "은행 및 거래처 확인서 직접 발송",
            "미회수 확인서에 대한 후속 수금 확인 및 입출금 증빙 검토"
        ]
    )

    assert item.standard_number == "ISA 505"
    assert item.title == "외부확인 (External Confirmations)"
    assert item.paragraph == "ISA 505.A10"
    assert item.category == "실증절차"
    assert len(item.audit_procedures) == 2
    assert "은행 및 거래처 확인서 직접 발송" in item.audit_procedures

def test_should_create_audit_working_paper_model():
    from isa_agent.models import AuditWorkingPaper

    wp = AuditWorkingPaper(
        paper_id="WP-A100",
        title="매출채권 실증확인 및 대체절차 조서",
        account_name="매출채권",
        prepared_by="김신입 회계사",
        prepared_date="2026-01-15",
        objective="기말 매출채권의 존재성 및 실재성 검증",
        procedures=["거래처 실증확인서 발송", "미회수 거래처 후속 입금 확인"],
        evidence=["입금 확인서", "세금계산서"],
        conclusion="매출채권 기말 잔액은 실재성이 검증됨",
        prior_year_ref="PY-WP-A100"
    )

    assert wp.paper_id == "WP-A100"
    assert wp.account_name == "매출채권"
    assert wp.prepared_by == "김신입 회계사"
    assert len(wp.procedures) == 2
    assert wp.prior_year_ref == "PY-WP-A100"
    assert wp.reviewed_by is None

def test_should_create_pitfall_rule_model():
    from isa_agent.models import PitfallRule

    rule = PitfallRule(
        rule_id="PITFALL-505-01",
        title="실증확인서 미회수 시 대체절차 누락",
        isa_ref="ISA 505.A10",
        account_category="매출채권",
        risk_level="HIGH",
        check_condition_keyword="대체절차",
        description="확인서 미회수건에 대한 후속수금 확인 등 대체절차가 조서에 작성되지 않음",
        remedy_guide="은행 입금표, 세금계산서, 출하증빙을 확인하여 대체절차 섹션을 작성하세요."
    )

    assert rule.rule_id == "PITFALL-505-01"
    assert rule.risk_level == "HIGH"
    assert rule.check_condition_keyword == "대체절차"
    assert rule.isa_ref == "ISA 505.A10"


