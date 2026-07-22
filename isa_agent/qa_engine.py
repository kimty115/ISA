from typing import List
from isa_agent.models import ISAStandardKnowledgeItem

class ISAKnowledgeBase:
    def __init__(self):
        self.items: List[ISAStandardKnowledgeItem] = []

    def add_item(self, item: ISAStandardKnowledgeItem) -> None:
        self.items.append(item)

    def query(self, keyword: str) -> List[ISAStandardKnowledgeItem]:
        results = []
        keywords = keyword.split()
        for item in self.items:
            # Search in title, description, category, standard_number, and audit_procedures
            searchable_text = f"{item.standard_number} {item.title} {item.category} {item.description} {' '.join(item.audit_procedures)}"
            if any(kw in searchable_text for kw in keywords):
                results.append(item)
        return results

class ISAQAEngine:
    def __init__(self, knowledge_base: ISAKnowledgeBase):
        self.kb = knowledge_base

    def generate_qa_response(self, user_query: str) -> dict:
        matching_items = self.kb.query(user_query)
        citations = [item.paragraph for item in matching_items if item.paragraph]
        procedure_steps = []
        for item in matching_items:
            procedure_steps.extend(item.audit_procedures)
        
        formatted_lines = [f"[질의]: {user_query}", f"[관련 ISA 근거]: {', '.join(citations)}", "[단계별 감사절차 가이드]:"]
        formatted_lines.extend(procedure_steps)
        formatted_response = "\n".join(formatted_lines)
        
        return {
            "query": user_query,
            "citations": citations,
            "procedure_steps": procedure_steps,
            "formatted_response": formatted_response
        }

    def explain_assertion_mapping(self, assertion: str, account: str) -> dict:
        recommended = []
        for item in self.kb.items:
            # Check matching category/assertion or description/title keyword match
            if assertion in item.category or assertion in item.description:
                if account in item.description or account in item.title or account in item.category:
                    recommended.append({
                        "title": item.title,
                        "isa_ref": item.paragraph,
                        "procedures": item.audit_procedures
                    })
        
        return {
            "assertion": assertion,
            "account": account,
            "recommended_procedures": recommended
        }


