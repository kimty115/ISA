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
