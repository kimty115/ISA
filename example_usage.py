from isa_agent.models import ISAStandardKnowledgeItem, AuditWorkingPaper, PitfallRule
from isa_agent.agent_interface import ISAAuditAgent

def main():
    print("=== ISA Audit Assistant Agent Demo ===")
    
    # 1. Initialize Agent
    agent = ISAAuditAgent()

    # 2. Add ISA Knowledge Base Items
    item1 = ISAStandardKnowledgeItem(
        standard_number="ISA 505",
        title="외부확인 (External Confirmations)",
        paragraph="ISA 505.A10",
        category="실증절차",
        description="금융기관 및 매출채권 실증확인서 발송 및 미회수 시 대체절차 수행",
        audit_procedures=[
            "1. 매출채권 거래처 명부에서 확인서 발송 대상 샘플링",
            "2. 확인서 직접 발송 및 회수 추적",
            "3. 미회수건 후속 수금 확인 및 출하증빙 검토"
        ]
    )
    agent.kb.add_item(item1)

    # 3. Add Pitfall Rules
    rule1 = PitfallRule(
        rule_id="PITFALL-505-01",
        title="실증확인서 미회수 시 대체절차 누락",
        isa_ref="ISA 505.A10",
        account_category="매출채권",
        risk_level="HIGH",
        check_condition_keyword="대체절차",
        description="확인서 미회수건에 대한 후속수금 확인 등 대체절차가 조서에 작성되지 않음",
        remedy_guide="은행 입금표, 세금계산서, 출하증빙을 확인하여 대체절차 섹션을 작성하세요."
    )
    agent.pitfall_detector.add_rule(rule1)

    # 4. Process Interactive Q&A
    print("\n--- [1. Q&A 모드 실행] ---")
    qa_result = agent.execute_command("/qa", {"query": "매출채권 외부확인 절차 알려줘"})
    qa_report = agent.render_markdown_report("qa", qa_result)
    print(qa_report)


    # 5. Working Paper Review
    print("\n--- [2. 감사조서 검토 모드 실행] ---")
    working_paper = AuditWorkingPaper(
        paper_id="WP-A100",
        title="매출채권 실증확인 조서",
        account_name="매출채권",
        prepared_by="김신입 회계사",
        prepared_date="2026-01-20",
        objective="기말 매출채권 잔액의 존재성 검증",
        procedures=["거래처 실증확인서 발송 및 회수"], # "대체절차" missing!
        evidence=["실증확인서"],
        conclusion="", # empty conclusion!
        reviewed_by=None
    )
    
    review_result = agent.execute_command("/review", {"working_paper": working_paper})
    review_report = agent.render_markdown_report("review", review_result)
    print(review_report)

    # 6. Prior Year Comparison
    print("\n--- [3. 전기조서 비교 분석 모드 실행] ---")
    py_working_paper = AuditWorkingPaper(
        paper_id="WP-PY-A100",
        title="전기 매출채권 실증확인 조서",
        account_name="매출채권",
        prepared_by="이전기 회계사",
        prepared_date="2025-01-20",
        objective="기말 매출채권 잔액의 존재성 검증",
        procedures=["거래처 실증확인서 발송 및 회수"],
        evidence=["실증확인서"],
        conclusion="전기 대손충당금 10,000,000원 감사수정사항 반영"
    )
    
    compare_result = agent.execute_command(
        "/compare_py",
        {
            "cy_wp": working_paper,
            "py_wp": py_working_paper,
            "environmental_changes": ["신규 거래처 급증 및 대손위험 증가"]
        }
    )
    print(f"전기 지적사항 미반영 여부: {compare_result['has_unreflected_finding']}")
    print(f"상세 내용: {compare_result['finding_details']}")
    print(f"단순복사(Roll-forward) 경고: {compare_result['blind_roll_forward']['warning_message']}")

if __name__ == "__main__":
    main()
