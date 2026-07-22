import sys
import os

# Set stdout/stdin encoding to UTF-8 for Windows compatibility
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdin.reconfigure(encoding="utf-8")
    except Exception:
        pass

from isa_agent.models import ISAStandardKnowledgeItem, AuditWorkingPaper, PitfallRule
from isa_agent.agent_interface import ISAAuditAgent

def load_default_knowledge_and_rules(agent: ISAAuditAgent):
    # Default ISA Knowledge Items
    agent.kb.add_item(ISAStandardKnowledgeItem(
        standard_number="ISA 505",
        title="외부확인 (External Confirmations)",
        paragraph="ISA 505.A10",
        category="실증절차/존재성",
        description="금융기관 및 매출채권 실증확인서 발송 및 미회수 시 대체절차 수행",
        audit_procedures=[
            "매출채권 거래처 명부에서 확인서 발송 대상 샘플링",
            "확인서 직접 발송 및 회수 추적",
            "미회수 확인서건에 대해 후속 수금 입금표 및 출하증빙 검토 (대체절차 수행)"
        ]
    ))
    agent.kb.add_item(ISAStandardKnowledgeItem(
        standard_number="ISA 501",
        title="재고자산 입회 (Inventory Observation)",
        paragraph="ISA 501.A1",
        category="실증절차/실재성",
        description="기말 재고자산 실사 입회 및 수량 불일치 분석",
        audit_procedures=[
            "기말 실물 재고실사 현장 입회 및 입출고 컷오프 확인",
            "실사 수량과 재고자산 수불부(장부) 간 불일치 차이 분석"
        ]
    ))
    agent.kb.add_item(ISAStandardKnowledgeItem(
        standard_number="ISA 530",
        title="감사샘플링 (Audit Sampling)",
        paragraph="ISA 530.A12",
        category="샘플링",
        description="감사샘플링 무작위 및 체계적 추출 대표성 확보",
        audit_procedures=[
            "전체 모집단 중 금액 및 위험 기준 표본 추출",
            "무작위/체계적 추출 방식에 따른 샘플링 근거 문서화"
        ]
    ))

    # Default Pitfall Rules
    agent.pitfall_detector.add_rule(PitfallRule(
        rule_id="PITFALL-505-01",
        title="실증확인서 미회수 시 대체절차 누락",
        isa_ref="ISA 505.A10",
        account_category="매출채권",
        risk_level="HIGH",
        check_condition_keyword="대체절차",
        description="확인서 미회수건에 대한 후속수금 확인 등 대체절차가 조서에 작성되지 않음",
        remedy_guide="은행 입금표, 세금계산서, 출하증빙을 확인하여 대체절차 섹션을 작성하세요."
    ))
    agent.pitfall_detector.add_rule(PitfallRule(
        rule_id="PITFALL-530-01",
        title="감사샘플링 대표성 미달 및 편향 추출",
        isa_ref="ISA 530.A12",
        account_category="샘플링",
        risk_level="HIGH",
        check_condition_keyword="무작위 추출",
        description="임의로 상위 금액만 선택하여 표본의 대표성이 결여됨",
        remedy_guide="ISA 530에 따라 표본 추출 기준과 무작위/체계적 추출 근거를 문서화하세요."
    ))

def start_interactive_cli():
    agent = ISAAuditAgent()
    load_default_knowledge_and_rules(agent)

    print("=" * 65)
    print(" 💼 ISA Audit Assistant Agent (ISA 감사 에이전트 대화형 CLI)")
    print("=" * 65)
    print(" 신입회계사를 위한 대화형 감사 안내 및 조서 검토 시스템입니다.")
    print(" 사용 가능한 명령어:")
    print("   - 질문하기: 일반 자연어로 질문 입력 (예: '매출채권 외부확인 절차 알려줘')")
    print("   - /qa <질의어>        : ISA 지식베이스 감사절차 질의")
    print("   - /demo_review       : 예시 감사조서 조서 검토 & Pitfall 실수 검출 테스트")
    print("   - /demo_compare      : 예시 전기조서 Roll-forward 비교 검토 테스트")
    print("   - /help              : 도움말 출력")
    print("   - /exit              : 종료")
    print("=" * 65 + "\n")

    while True:
        try:
            user_input = input("ISA-Agent> ").strip()
            if not user_input:
                continue

            if user_input.lower() in ["/exit", "exit", "quit", "q"]:
                print("\nISA 감사 에이전트를 종료합니다. 수고하셨습니다!\n")
                break

            elif user_input.lower() in ["/help", "help"]:
                print("\n[도움말]")
                print(" 1. 자연어 질문: 예) '매출채권 외부확인' or '재고자산 실사'")
                print(" 2. /demo_review: 작성된 조서의 미흡사항 및 실수 자동 검토")
                print(" 3. /demo_compare: 전기조서와의 단순복사/미반영사항 자동 비교\n")

            elif user_input.startswith("/qa"):
                query = user_input[3:].strip()
                if not query:
                    print("[안내] 검색할 키워드를 입력해 주세요. 예: /qa 매출채권")
                    continue
                qa_res = agent.execute_command("/qa", {"query": query})
                print("\n" + agent.render_markdown_report("qa", qa_res) + "\n")

            elif user_input.startswith("/demo_review"):
                print("\n[예시 감사조서 검토 진행 중...]")
                sample_wp = AuditWorkingPaper(
                    paper_id="WP-2026-A01",
                    title="매출채권 실증확인 조서",
                    account_name="매출채권",
                    prepared_by="김신입 회계사",
                    prepared_date="2026-01-20",
                    objective="매출채권 잔액의 존재성 검증",
                    procedures=["거래처 실증확인서 발송"], # 대체절차 missing!
                    evidence=["실증확인서"],
                    conclusion="", # conclusion missing!
                    reviewed_by=None # reviewer signature missing!
                )
                review_res = agent.execute_command("/review", {"working_paper": sample_wp})
                print("\n" + agent.render_markdown_report("review", review_res) + "\n")

            elif user_input.startswith("/demo_compare"):
                print("\n[전기조서 vs 당기조서 비교 검토 진행 중...]")
                cy_wp = AuditWorkingPaper(
                    paper_id="WP-2026-B01",
                    title="2025기말 수익인식 조서",
                    account_name="매출액",
                    prepared_by="김신입 회계사",
                    prepared_date="2026-01-20",
                    objective="수익인식 발생사실 검증",
                    procedures=["상위 10개 거래처 계약서 검토"],
                    evidence=["계약서"],
                    conclusion="이상 없음",
                    prior_year_ref="WP-2025-B01"
                )
                py_wp = AuditWorkingPaper(
                    paper_id="WP-2025-B01",
                    title="2024기말 수익인식 조서",
                    account_name="매출액",
                    prepared_by="이전기 회계사",
                    prepared_date="2025-01-20",
                    objective="수익인식 발생사실 검증",
                    procedures=["상위 10개 거래처 계약서 검토"],
                    evidence=["계약서"],
                    conclusion="전기 감사수정사항 반영"
                )
                compare_res = agent.execute_command("/compare_py", {
                    "cy_wp": cy_wp,
                    "py_wp": py_wp,
                    "environmental_changes": ["신규 복합계약 모델 도입으로 유의적 위험 증가"]
                })
                print(f"\n[전기 지적사항 미반영 여부]: {compare_res['has_unreflected_finding']}")
                print(f"[상세 내용]: {compare_res['finding_details']}")
                print(f"[Roll-forward 경고]: {compare_res['blind_roll_forward']['warning_message']}\n")

            else:
                # General conversation / QA processing
                qa_res = agent.execute_command("/qa", {"query": user_input})
                if qa_res["citations"]:
                    print("\n" + agent.render_markdown_report("qa", qa_res) + "\n")
                else:
                    agent_reply = agent.process_input(user_input)
                    print(f"\n{agent_reply}\n")

        except (KeyboardInterrupt, EOFError):
            print("\nISA 감사 에이전트를 종료합니다.\n")
            break

if __name__ == "__main__":
    start_interactive_cli()
