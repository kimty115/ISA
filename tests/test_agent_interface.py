import pytest
from isa_agent.agent_interface import ISAAuditAgent

def test_should_process_interactive_user_dialogue_state():
    agent = ISAAuditAgent()
    
    # User sends initial greeting / question
    resp1 = agent.process_input("안녕하세요, 매출채권 외부확인에 대해 문의하고 싶습니다.")
    assert len(agent.history) == 2 # 1 user msg + 1 assistant msg
    assert "매출채권" in agent.get_last_context()["topic"] or "매출채권" in agent.history[0]["content"]

    resp2 = agent.process_input("미회수 되었을 때는 어떻게 해야 하나요?")
    assert len(agent.history) == 4 # 2 turns
    # Context should retain topic "매출채권" from previous message
    assert resp2 is not None
    assert agent.context["current_account"] == "매출채권"

def test_should_handle_agent_commands_for_qa_review_and_py_comparison():
    from isa_agent.models import AuditWorkingPaper
    agent = ISAAuditAgent()
    
    # QA Command
    qa_result = agent.execute_command("/qa", {"query": "매출채권 외부확인"})
    assert qa_result["type"] == "qa"
    assert "query" in qa_result
    
    # Review Command
    wp = AuditWorkingPaper(
        paper_id="WP-TEST-1",
        title="매출채권 조서",
        account_name="매출채권",
        prepared_by="김신입",
        prepared_date="2026-01-20",
        objective="매출채권 검증",
        procedures=["실증확인서 발송"],
        evidence=[],
        conclusion=""
    )
    review_result = agent.execute_command("/review", {"working_paper": wp})
    assert review_result["type"] == "review"
    assert review_result["is_complete"] is False

    # PY Compare Command
    py_wp = AuditWorkingPaper(
        paper_id="WP-PY-TEST-1",
        title="전기 매출채권 조서",
        account_name="매출채권",
        prepared_by="이전기",
        prepared_date="2025-01-20",
        objective="매출채권 검증",
        procedures=["전기 실증확인서 발송"],
        evidence=[],
        conclusion="전기 대손충당금 1,000,000원 추가 설정 감사수정사항 반영"
    )
    compare_result = agent.execute_command("/compare_py", {"cy_wp": wp, "py_wp": py_wp})
    assert compare_result["type"] == "compare_py"
    assert "has_unreflected_finding" in compare_result

def test_should_output_formatted_markdown_audit_report():
    from isa_agent.models import AuditWorkingPaper
    agent = ISAAuditAgent()
    
    wp = AuditWorkingPaper(
        paper_id="WP-RPT-01",
        title="매출채권 실증확인 조서",
        account_name="매출채권",
        prepared_by="김신입",
        prepared_date="2026-01-20",
        objective="매출채권 존재성 검증",
        procedures=["확인서 발송"],
        evidence=[],
        conclusion=""
    )
    
    review_result = agent.execute_command("/review", {"working_paper": wp})
    markdown_output = agent.render_markdown_report("review", review_result)
    
    assert "# [ISA 감사조서 검토 및 피드백 리포트]" in markdown_output
    assert "## [미흡 항목 및 수정 가이드]" in markdown_output
    assert "WP-RPT-01" in markdown_output
    assert "conclusion" in markdown_output or "감사결론" in markdown_output


