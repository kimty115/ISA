# ISA Audit Assistant Agent (ISA 감사 에이전트) 개발 계획 (plan.md)

이 개발 계획은 **회계감사기준서(ISA)**를 기반으로 신입공인회계사가 실무에서 활용할 수 있는 **감사절차 안내, 실수 검토, 감사조서 리뷰, 전기조서 비교** 기능을 가진 대화형 에이전트 툴 개발을 목표로 합니다.
모든 기능 개발은 **TDD (Red → Green → Refactor)** 및 **Tidy First** 원칙에 따라 이 루틴을 준수하며 진행됩니다.

---

## 📋 TDD 개발 체크리스트 (Test Plan)

### Phase 1: 핵심 도메인 모델 및 데이터 구조 구축
- [x] `test_should_create_isa_standard_knowledge_item`: ISA 기준서(ISA 200, 230, 315, 330, 500, 505 등)의 조항, 제목, 내용, 관련 감사절차 데이터 모델 생성 테스트
- [x] `test_should_create_audit_working_paper_model`: 감사조서(Working Paper) 데이터 모델 (제목, 계정과목, 목적, 수행절차, 감사증거, 결론, 전기조서 참조 등) 생성 테스트
- [x] `test_should_create_pitfall_rule_model`: 신입회계사 자주 하는 실수(Pitfall Rule) 및 검토 가이드 데이터 모델 생성 테스트

### Phase 2: ISA 감사기준서 지식베이스 및 질의응답 (Q&A) 엔진
- [x] `test_should_query_isa_standard_by_topic_or_keyword`: 계정과목/감사절차 키워드(예: "금융상품 실증확인", "재고자산 실사") 입력 시 관련 ISA 기준서 항목 조회 테스트
- [x] `test_should_generate_structured_qa_response_with_isa_citations`: 신입회계사의 질문에 대해 ISA 문단 번호와 함께 단계별 감사절차 가이드 생성 테스트
- [x] `test_should_explain_audit_assertion_and_procedure_mapping`: 감사주장(Assertion: 존재성, 완전성, 평가 등)과 ISA 추천 감사절차 매핑 답변 테스트

### Phase 3: 신입회계사 자주 하는 실수(Pitfall) 검출 엔진
- [x] `test_should_detect_missing_confirmation_procedure_for_bank_and_receivables`: 예적금/채권 실증확인서(Confirmation) 수령 및 미회수 시 대체절차 누락 검출 테스트
- [x] `test_should_detect_insufficient_sample_size_or_selection_bias`: ISA 530 기준 감사샘플링 요건 미달 및 편향 추출 경고 검출 테스트
- [x] `test_should_detect_subsequent_events_review_omission`: ISA 560 기준 재무제표일 이후 사건(후속사건) 검토 누락 경고 테스트
- [x] `test_should_detect_management_representation_letter_omission`: ISA 580 기준 경영진 진술서 미수령 또는 필수 항목 누락 검출 테스트

### Phase 4: 감사조서 검토(Working Paper Review) & 피드백 엔진
- [x] `test_should_validate_working_paper_completeness_by_isa_230`: ISA 230(감사문서화) 기준 감사조서 필수 구성요소(목적, 절차, 증거, 결론, 검토자 연서) 완전성 검증 테스트
- [x] `test_should_generate_constructive_review_comments`: 감사조서 미흡 사항에 대한 신입회계사 맞춤형 피드백 및 수정가이드 생성 테스트
- [x] `test_should_check_conclusion_consistency_with_audit_findings`: 감사증거 및 수행절차 결과와 최종 결론의 논리적 일치 여부 검증 테스트

### Phase 5: 전기조서(Prior Year Working Paper) 참조 및 비교 분석 엔진
- [x] `test_should_load_and_parse_prior_year_working_paper`: 전기 감사조서 데이터 로드 및 당기조서와 비교 분석 환경 구성 테스트
- [x] `test_should_detect_unreflected_prior_year_audit_findings_or_adjustments`: 전기 감사수정사항 또는 주요 감사지적사항의 당기 반영 여부 검토 테스트
- [x] `test_should_flag_blind_copy_paste_from_prior_year`: 당기 환경 변화(유의적 위험 증가, 사업구조 변경 등)에도 전기 조서를 단순 복사(Roll-forward)한 부분 검출 및 경고 테스트

### Phase 6: 대화형 에이전트 인터페이스 (Interactive Agent CLI / Web API)
- [x] `test_should_process_interactive_user_dialogue_state`: 신입회계사와 질의응답 대화 상태 관리 및 컨텍스트 유지 테스트
- [x] `test_should_handle_agent_commands_for_qa_review_and_py_comparison`: Q&A 모드, 조서검토 모드, 전기조서 비교 모드 등 사용자 명령어 처리 테스트
- [x] `test_should_output_formatted_markdown_audit_report`: 감사절차 가이드 및 조서 검토 결과 리포트 Markdown 포맷 출력 테스트
