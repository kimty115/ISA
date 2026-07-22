from typing import List, Dict, Any, Optional
from isa_agent.qa_engine import ISAKnowledgeBase, ISAQAEngine
from isa_agent.review_engine import WorkingPaperReviewEngine
from isa_agent.py_comparison_engine import PriorYearComparisonEngine
from isa_agent.pitfall_engine import PitfallDetector

class ISAAuditAgent:
    def __init__(self, knowledge_base: ISAKnowledgeBase = None):
        self.kb = knowledge_base if knowledge_base is not None else ISAKnowledgeBase()
        self.qa_engine = ISAQAEngine(self.kb)
        self.review_engine = WorkingPaperReviewEngine()
        self.py_comparison_engine = PriorYearComparisonEngine()
        self.pitfall_detector = PitfallDetector()
        self.history: List[Dict[str, str]] = []
        self.context: Dict[str, Any] = {
            "current_account": None,
            "topic": None
        }

    def process_input(self, user_input: str) -> str:
        self.history.append({"role": "user", "content": user_input})
        
        # Simple context tracking
        if "매출채권" in user_input:
            self.context["current_account"] = "매출채권"
            self.context["topic"] = "매출채권 외부확인"
        elif "재고자산" in user_input:
            self.context["current_account"] = "재고자산"
            self.context["topic"] = "재고자산 실사"

        response = f"ISA 에이전트 응답: '{user_input}' (현재 계정과목: {self.context['current_account']})"
        self.history.append({"role": "assistant", "content": response})
        return response

    def get_last_context(self) -> Dict[str, Any]:
        return self.context

    def execute_command(self, command: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        if command == "/qa":
            query = payload.get("query", "")
            qa_res = self.qa_engine.generate_qa_response(query)
            qa_res["type"] = "qa"
            return qa_res

        elif command == "/review":
            wp = payload.get("working_paper")
            completeness = self.review_engine.validate_completeness(wp)
            comments = self.review_engine.generate_review_comments(wp)
            consistency = self.review_engine.check_conclusion_consistency(wp)
            pitfalls = self.pitfall_detector.detect_pitfalls(wp)
            
            return {
                "type": "review",
                "paper_id": wp.paper_id,
                "is_complete": completeness["is_complete"],
                "missing_fields": completeness["missing_fields"],
                "review_comments": comments,
                "consistency": consistency,
                "pitfalls": pitfalls
            }

        elif command == "/compare_py":
            cy_wp = payload.get("cy_wp")
            py_wp = payload.get("py_wp")
            env_changes = payload.get("environmental_changes", [])

            paired = self.py_comparison_engine.pair_working_papers(cy_wp, py_wp)
            unreflected = self.py_comparison_engine.check_unreflected_findings(cy_wp, py_wp)
            blind_roll_forward = self.py_comparison_engine.detect_blind_roll_forward(cy_wp, py_wp, env_changes)

            return {
                "type": "compare_py",
                "paired_data": paired,
                "has_unreflected_finding": unreflected["has_unreflected_finding"],
                "finding_details": unreflected["finding_details"],
                "blind_roll_forward": blind_roll_forward
            }

        raise ValueError(f"Unknown command: {command}")

    def render_markdown_report(self, report_type: str, data: Dict[str, Any]) -> str:
        lines = []
        if report_type == "review":
            lines.append("# [ISA 감사조서 검토 및 피드백 리포트]")
            lines.append(f"**조서 ID**: {data.get('paper_id')}")
            lines.append(f"**완전성 상태**: {'완전' if data.get('is_complete') else '불완전 (수정 필요)'}")
            lines.append("")
            lines.append("## [미흡 항목 및 수정 가이드]")
            
            comments = data.get("review_comments", [])
            if comments:
                for c in comments:
                    lines.append(f"- {c}")
            else:
                lines.append("- 미흡한 필수 항목이 없습니다.")

            lines.append("")
            lines.append("## [결론 논리성 및 실수(Pitfall) 검토]")
            consistency = data.get("consistency", {})
            lines.append(f"- **결론 일치성**: {'적정' if consistency.get('is_consistent') else '불일치'}")
            lines.append(f"  - {consistency.get('reason')}")

            pitfalls = data.get("pitfalls", [])
            if pitfalls:
                for p in pitfalls:
                    lines.append(f"> [!WARNING]\n> **{p['title']} ({p['isa_ref']})**\n> {p['description']}\n> *조치 가이드*: {p['remedy_guide']}")
        
        elif report_type == "qa":
            lines.append("# [ISA 감사절차 Q&A 가이드]")
            lines.append(f"**질의**: {data.get('query')}")
            lines.append(f"**관련 ISA 문단**: {', '.join(data.get('citations', []))}")
            lines.append("")
            lines.append("## [단계별 감사절차]")
            for step in data.get("procedure_steps", []):
                lines.append(f"1. {step}")
                
        return "\n".join(lines)



