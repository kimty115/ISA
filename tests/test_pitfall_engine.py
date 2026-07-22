import pytest
from isa_agent.models import AuditWorkingPaper, PitfallRule
from isa_agent.pitfall_engine import PitfallDetector

def test_should_detect_missing_confirmation_procedure_for_bank_and_receivables():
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
    
    detector = PitfallDetector(rules=[rule])
    
    # Working paper missing "대체절차" in procedures
    wp = AuditWorkingPaper(
        paper_id="WP-A100",
        title="매출채권 조서",
        account_name="매출채권",
        prepared_by="김신입",
        prepared_date="2026-01-15",
        objective="매출채권 실재성 검증",
        procedures=["거래처 실증확인서 발송"], # 대체절차 missing!
        evidence=["세금계산서"]
    )
    
    warnings = detector.detect_pitfalls(wp)
    assert len(warnings) == 1
    assert warnings[0]["rule_id"] == "PITFALL-505-01"
    assert warnings[0]["risk_level"] == "HIGH"
    assert "대체절차" in warnings[0]["remedy_guide"]

def test_should_detect_insufficient_sample_size_or_selection_bias():
    rule = PitfallRule(
        rule_id="PITFALL-530-01",
        title="감사샘플링 무작위성/대표성 미달 및 편향 추출 경고",
        isa_ref="ISA 530.A12",
        account_category="샘플링",
        risk_level="HIGH",
        check_condition_keyword="무작위 추출",
        description="임의로 상위 금액만 임의 추출하여 샘플의 대표성이 결여됨",
        remedy_guide="ISA 530에 따라 표본 추출 기준과 무작위/체계적 추출 근거를 문서화하세요."
    )
    
    detector = PitfallDetector(rules=[rule])
    
    # Working paper with arbitrary selection without random/systematic selection rationale
    wp = AuditWorkingPaper(
        paper_id="WP-B200",
        title="매출 거래 세금계산서 테스팅 조서",
        account_name="매출",
        prepared_by="김신입",
        prepared_date="2026-01-16",
        objective="매출 발생 사실 검증",
        procedures=["상위 5개 거래처만 임의 선택하여 확인"], # "무작위 추출" keyword is missing!
        evidence=["세금계산서"]
    )
    
    warnings = detector.detect_pitfalls(wp)
    assert len(warnings) == 1
    assert warnings[0]["rule_id"] == "PITFALL-530-01"
    assert "ISA 530" in warnings[0]["remedy_guide"]

def test_should_detect_subsequent_events_review_omission():
    rule = PitfallRule(
        rule_id="PITFALL-560-01",
        title="재무제표일 이후 사건(후속사건) 검토 누락 경고",
        isa_ref="ISA 560.A6",
        account_category="후속사건",
        risk_level="HIGH",
        check_condition_keyword="후속사건 검토",
        description="감사보고서일 이전까지 발생한 후속사건에 대한 검토 절차가 누락됨",
        remedy_guide="ISA 560에 따라 이사회의사록, 경영진 인터뷰, 최신 월시산표를 검토하여 후속사건 절차를 수행하세요."
    )
    
    detector = PitfallDetector(rules=[rule])
    
    wp = AuditWorkingPaper(
        paper_id="WP-G100",
        title="기타 공시 및 종합 검토 조서",
        account_name="후속사건",
        prepared_by="김신입",
        prepared_date="2026-01-20",
        objective="기말 이후 중요 사건 파악",
        procedures=["경영진과 인터뷰 실시"], # "후속사건 검토" keyword missing!
        evidence=["인터뷰 메모"]
    )
    
    warnings = detector.detect_pitfalls(wp)
    assert len(warnings) == 1
    assert warnings[0]["rule_id"] == "PITFALL-560-01"
    assert "ISA 560" in warnings[0]["remedy_guide"]

def test_should_detect_management_representation_letter_omission():
    rule = PitfallRule(
        rule_id="PITFALL-580-01",
        title="경영진 진술서 미수령 및 필수항목 누락 검출",
        isa_ref="ISA 580.A10",
        account_category="경영진진술서",
        risk_level="HIGH",
        check_condition_keyword="경영진 진술서 수령",
        description="감사종결 시 대표이사 및 재무담당 이사의 서명이 날인된 경영진 진술서 수령 확인이 누락됨",
        remedy_guide="ISA 580에 따라 최종 감사보고서일 자로 날인된 경영진 진술서를 확보하고 조서에 첨부하세요."
    )
    
    detector = PitfallDetector(rules=[rule])
    
    wp = AuditWorkingPaper(
        paper_id="WP-G200",
        title="감사종결 체크리스트 조서",
        account_name="경영진진술서",
        prepared_by="김신입",
        prepared_date="2026-01-22",
        objective="종결 필수 서류 확인",
        procedures=["감사위원 의견서 확인"], # "경영진 진술서 수령" keyword missing!
        evidence=["의견서 사본"]
    )
    
    warnings = detector.detect_pitfalls(wp)
    assert len(warnings) == 1
    assert warnings[0]["rule_id"] == "PITFALL-580-01"
    assert "ISA 580" in warnings[0]["remedy_guide"]



