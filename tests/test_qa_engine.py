import pytest
from isa_agent.models import ISAStandardKnowledgeItem
from isa_agent.qa_engine import ISAKnowledgeBase

def test_should_query_isa_standard_by_topic_or_keyword():
    kb = ISAKnowledgeBase()
    
    item1 = ISAStandardKnowledgeItem(
        standard_number="ISA 505",
        title="외부확인",
        paragraph="ISA 505.A10",
        category="실증절차",
        description="금융상품 실증확인서 발송 및 미회수 시 대체절차 수행",
        audit_procedures=["은행 confirmation 수령", "미회수건 입금증빙 확인"]
    )
    item2 = ISAStandardKnowledgeItem(
        standard_number="ISA 501",
        title="재고자산 입회",
        paragraph="ISA 501.A1",
        category="실증절차",
        description="재고자산 실사 입회 및 실물 확인",
        audit_procedures=["기말 재고실사 입회", "수량 차이 분석"]
    )
    
    kb.add_item(item1)
    kb.add_item(item2)

    results = kb.query("금융상품 실증확인")
    assert len(results) == 1
    assert results[0].standard_number == "ISA 505"

    results_inventory = kb.query("재고자산 실사")
    assert len(results_inventory) == 1
    assert results_inventory[0].standard_number == "ISA 501"

def test_should_generate_structured_qa_response_with_isa_citations():
    from isa_agent.qa_engine import ISAQAEngine
    
    kb = ISAKnowledgeBase()
    item = ISAStandardKnowledgeItem(
        standard_number="ISA 505",
        title="외부확인",
        paragraph="ISA 505.A10",
        category="실증절차",
        description="금융기관 및 매출채권 실증확인서 발송 및 미회수 시 대체절차 수행",
        audit_procedures=[
            "1. 매출채권 거래처 명부에서 확인서 발송 대상 샘플링",
            "2. 확인서 직접 발송 및 회수 추적",
            "3. 미회수건 후속 수금 확인 및 출하증빙 검토"
        ]
    )
    kb.add_item(item)
    
    qa_engine = ISAQAEngine(knowledge_base=kb)
    response = qa_engine.generate_qa_response("매출채권 외부확인 절차")
    
    assert "ISA 505.A10" in response["citations"]
    assert len(response["procedure_steps"]) == 3
    assert "1. 매출채권 거래처 명부에서 확인서 발송 대상 샘플링" in response["procedure_steps"]
    assert "ISA 505.A10" in response["formatted_response"]

def test_should_explain_audit_assertion_and_procedure_mapping():
    from isa_agent.qa_engine import ISAQAEngine
    
    kb = ISAKnowledgeBase()
    item1 = ISAStandardKnowledgeItem(
        standard_number="ISA 505",
        title="외부확인",
        paragraph="ISA 505.A10",
        category="존재성",
        description="매출채권 기말 잔액의 존재성 검증을 위한 외부확인 절차",
        audit_procedures=["거래처 잔액 실증확인서 발송"]
    )
    item2 = ISAStandardKnowledgeItem(
        standard_number="ISA 540",
        title="회계추정치 감사",
        paragraph="ISA 540.A15",
        category="평가",
        description="매출채권 대손충당금 평가 적정성 검증",
        audit_procedures=["연체 대손충당금 설정율 및 경과기간 분석"]
    )
    kb.add_item(item1)
    kb.add_item(item2)

    qa_engine = ISAQAEngine(knowledge_base=kb)
    mapping_existence = qa_engine.explain_assertion_mapping(assertion="존재성", account="매출채권")
    
    assert mapping_existence["assertion"] == "존재성"
    assert mapping_existence["account"] == "매출채권"
    assert len(mapping_existence["recommended_procedures"]) == 1
    assert "ISA 505.A10" in mapping_existence["recommended_procedures"][0]["isa_ref"]
    assert "거래처 잔액 실증확인서 발송" in mapping_existence["recommended_procedures"][0]["procedures"]

    mapping_valuation = qa_engine.explain_assertion_mapping(assertion="평가", account="매출채권")
    assert mapping_valuation["assertion"] == "평가"
    assert "ISA 540.A15" in mapping_valuation["recommended_procedures"][0]["isa_ref"]


