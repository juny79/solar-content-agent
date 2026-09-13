# Upstage Solar 기반 멀티채널 이슈 블로그 자동 생성 및 수익화 Agent 시스템 구축 계획

이 프로젝트는 Upstage Solar LLM을 중심으로 실시간 이슈 탐색, 블로그 포스팅 생성, SNS/숏폼 영상 대본 변환, 그리고 수익화(제휴마케팅 링크, CTA, 애드센스 가이드) 파이프라인을 자동화하는 자율형 Agent 패키지를 구현합니다.

## User Review Required

> [!IMPORTANT]
> - 프로젝트는 `C:\Users\user\.gemini\antigravity\scratch\solar_content_agent` 디렉토리에 구축됩니다.
> - Upstage Solar API 키(`UPSTAGE_API_KEY`)를 환경변수 또는 `.env`에 설정하여 실제 생성 파이프라인을 구동할 수 있으며, API 키가 없을 때도 시스템 검증을 할 수 있도록 모의(Mock) 모드를 함께 지원합니다.
> - 워드프레스/티스토리 등 실제 CMS 및 SNS(X, Threads) 연동을 위한 모듈러 어댑터 구조를 포함합니다.

## Proposed Changes

### Core Architecture & Package Setup

`C:\Users\user\.gemini\antigravity\scratch\solar_content_agent` 내에 모듈화된 파이썬 프로젝트 구축:

#### [NEW] `requirements.txt`
- 의존성 명시: `openai` (Solar API는 OpenAI 호환 인터페이스 지원), `pydantic`, `python-dotenv`, `requests`, `feedparser`, `fastapi`, `uvicorn`, `rich`, `pytest` 등

#### [NEW] `config.py`
- 환경 설정, API 키(`UPSTAGE_API_KEY`), 채널 설정, 기본 프롬프트 템플릿 관리

#### [NEW] `agents/trend_hunter.py`
- Google Trends RSS / 뉴스 RSS 수집 및 최신 이슈 키워드 및 관련 기사 추출

#### [NEW] `agents/solar_creator.py`
- Upstage Solar API 클라이언트 연동
- Fact-grounding 기반 SEO 최적화 블로그(Markdown/HTML) 생성
- 카테고리, 태그, 메타 설명, FAQ 섹션 자동 생성

#### [NEW] `agents/omni_channel.py`
- One-Source Multi-Use (OSMU) 변환기:
  - X / Threads용 스레드 요약 숏카피
  - Instagram 카드뉴스 슬라이드 텍스트 (5~7장)
  - YouTube Shorts / TikTok용 영상 대본 (씬별 시각 큐 + 보이스 나레이션 + 자막 텍스트)

#### [NEW] `agents/monetization.py`
- 본문 및 이슈 키워드 분석 후 제휴 마케팅(쿠팡 파트너스, 테크/도서 등) 링크 추천 및 공정위 필수 문구 삽입
- 광고(AdSense) 최적 배치 태그 및 리드 수집(뉴스레터) CTA 자동 삽입

#### [NEW] `publishers/base.py` & `publishers/markdown_publisher.py` / `publishers/wordpress_publisher.py`
- 로컬 마크다운 아티팩트 저장 및 CMS(WordPress REST API 등) 퍼블리셔 인터페이스

#### [NEW] `pipeline.py` & `main.py`
- 전체 워크플로우를 관장하는 오케스트레이터 및 CLI 인터페이스 (Interactive & Batch 모드)
- 실행 시 터미널에서 실시간 이슈 선택 또는 자동 트렌드 기반 원스톱 생성 파이프라인 작동

#### [NEW] `tests/test_agent_pipeline.py`
- 모듈별 단위 테스트 및 파이프라인 통합 테스트

## Verification Plan

### Automated Tests
1. 가상환경 및 의존성 확인
2. `pytest tests/test_agent_pipeline.py` 실행을 통한 각 Agent 모듈(이슈 수집, Solar 포맷팅, OSMU 변환, 수익화 태깅) 검증

### Manual Verification
1. `python main.py --demo` 또는 실제 트렌드 키워드로 파이프라인 1회 전체 실행
2. 생성된 결과물 확인:
   - SEO 블로그 포스팅 (`output/blog_post_*.md`)
   - SNS 카드뉴스 & 스레드 (`output/sns_content_*.md`)
   - 숏폼 영상 스크립트 (`output/video_script_*.md`)
   - 수익화 링크 및 마케팅 보고서 (`output/monetization_*.json`)
