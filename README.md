# 📚 ISA Audit Assistant Agent (ISA 감사 에이전트) 사용자 가이드

**ISA Audit Assistant Agent**는 국제감사기준서(ISA)를 기반으로 신입공인회계사가 실무 현장에서 활용할 수 있도록 **감사절차 안내, 실수(Pitfall) 검출, 감사조서 리뷰, 전기조서 비교 분석**을 지원하는 TDD 기반 에이전트 시스템입니다.

---

## 🚀 빠른 시작 (Quick Start)

### 1. 환경 요건
- Python 3.10 이상
- `pytest` (테스트 실행용)

### 2. 설치 및 실행
별도의 외부 라이브러리 의존성 없이 표준 Python 환경에서 실행할 수 있습니다.

```bash
# 1. 저장소 이동
cd D:\taeyun\ISA

# 2. 전체 단위 테스트 실행 (TDD 검증)
python -m pytest

# 3. 데모 예제 스크립트 실행
python example_usage.py
```

---

## 🛠️ 주요 기능 및 사용법

### 1. ISA 감사절차 질의응답 (Q&A 모드)
계정과목이나 감사절차 키워드(예: `매출채권 외부확인`, `재고자산 실사`)를 입력하여 관련 ISA 문단과 단계별 감사절차 가이드를 안내받을 수 있습니다.

```python
from isa_agent.agent_interface import ISAAuditAgent

agent = ISAAuditAgent()
qa_result = agent.execute_command("/qa", {"query": "매출채권 외부확인 절차"})
print(agent.render_markdown_report("qa", qa_result))
```

### 2. 감사조서 완전성 & 실수(Pitfall) 검토 모드
ISA 230(감사문서화) 요건에 따른 조서 필수 구성요소(목적, 절차, 증거, 결론, 연서) 누락 여부 및 자주하는 실수 패턴(대체절차 누락, 샘플링 편향, 후속사건 누락 등)을 검출합니다.

```python
from isa_agent.models import AuditWorkingPaper

wp = AuditWorkingPaper(
    paper_id="WP-A100",
    title="매출채권 실증확인 조서",
    account_name="매출채권",
    prepared_by="김신입 회계사",
    prepared_date="2026-01-20",
    objective="기말 매출채권 잔액의 존재성 검증",
    procedures=["거래처 실증확인서 발송 및 회수"],
    evidence=["실증확인서"],
    conclusion="", # 결론 누락
    reviewed_by=None # 검토자 서명 누락
)

review_result = agent.execute_command("/review", {"working_paper": wp})
print(agent.render_markdown_report("review", review_result))
```

### 3. 전기조서(Prior Year Working Paper) 비교 분석 모드
전기 감사조서의 주요 지적사항/감사수정사항이 당기 조서에 제대로 이월 반영되었는지 확인하고, 당기 환경 변화(유의적 위험 증가 등)에도 전기 조서를 단순 복사(Roll-forward)했는지 검출합니다.

```python
py_wp = AuditWorkingPaper(
    paper_id="WP-PY-A100",
    title="전기 매출채권 조서",
    account_name="매출채권",
    prepared_by="이전기 회계사",
    prepared_date="2025-01-20",
    objective="존재성 검증",
    procedures=["전기 실증확인서 발송"],
    evidence=["확인서"],
    conclusion="전기 대손충당금 10,000,000원 감사수정사항 반영"
)

compare_result = agent.execute_command(
    "/compare_py",
    {
        "cy_wp": wp,
        "py_wp": py_wp,
        "environmental_changes": ["신규 거래처 급증 및 대손위험 증가"]
    }
)
```

---

## 📂 프로젝트 구조

```
D:\taeyun\ISA
├── isa_agent/                   # 메인 에이전트 패키지
│   ├── __init__.py
│   ├── models.py                # ISA 도메인 데이터 모델 (ISAKnowledgeItem, AuditWorkingPaper, PitfallRule)
│   ├── qa_engine.py             # 지식베이스 및 Q&A 엔진 (ISAKnowledgeBase, ISAQAEngine)
│   ├── pitfall_engine.py        # 신입회계사 실수 검출 엔진 (PitfallDetector)
│   ├── review_engine.py         # 감사조서 검토 & 피드백 엔진 (WorkingPaperReviewEngine)
│   ├── py_comparison_engine.py  # 전기조서 비교 및 Roll-forward 감지 엔진 (PriorYearComparisonEngine)
│   └── agent_interface.py       # 대화형 에이전트 인터페이스 (ISAAuditAgent)
├── tests/                       # TDD 단위 테스트 스위트
│   ├── test_models.py
│   ├── test_qa_engine.py
│   ├── test_pitfall_engine.py
│   ├── test_review_engine.py
│   ├── test_py_comparison_engine.py
│   └── test_agent_interface.py
├── plan.md                      # TDD 개발 체크리스트
├── GEMINI.md                    # 개발 및 원칙 가이드
├── example_usage.py             # 사용자 실행 예제 스크립트
└── README.md                    # 사용자 가이드 문서
```

---

## 🧪 테스트 실행

전체 TDD 테스트 스위트를 검증하려면 아래 명령어를 수행하세요.

```bash
python -m pytest -v
```
