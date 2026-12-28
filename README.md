# 🚀 Solar Multi-Channel Content Agent

Upstage의 **Solar LLM**(`solar-pro-4`, `solar-mini-4-5`)을 활용하여 실시간 이슈 탐색부터 SEO 최적화 블로그 글 작성, 멀티채널(Threads/X, Instagram, YouTube Shorts) 변환, 수익화 마케팅(제휴 링크, 애드센스, 뉴스레터 CTA)까지 원스톱으로 자동화하는 자율형 Agent 시스템입니다.

---

## 🌟 주요 기능

1. **Trend Hunter Agent (`agents/trend_hunter.py`)**
   - Google Trends RSS 및 구글 뉴스 RSS를 실시간 모니터링하여 급상승 검색어 및 관련 기사 수집.
2. **Solar Content Creator Agent (`agents/solar_creator.py`)**
   - Upstage Solar LLM을 기반으로 팩트 중심(Fact-Grounding)의 고품질 SEO 블로그 본문, 메타 설명, 태그, FAQ 자동 생성.
3. **Omni-Channel Adaptor Agent (`agents/omni_channel.py`)**
   - OSMU(One-Source Multi-Use) 기술로 블로그 본문을 다음과 같이 자동 변환:
     - **Threads / X**: 후킹 ➔ 2단계 요약 ➔ 블로그 백링크 유도 스레드
     - **Instagram**: 슬라이드별 카드뉴스 기획 및 비주얼 디자인 프롬프트
     - **YouTube Shorts / TikTok**: 구간별 시각 큐, AI 보이스 나레이션, 강조 자막 대본
4. **Monetization & Marketing Agent (`agents/monetization.py`)**
   - 본문 키워드 맞춤형 제휴마케팅(쿠팡 파트너스 등) 링크 매칭 및 공정위 필수 문구 삽입.
   - AdSense 인라인/하단 슬롯 및 뉴스레터 리드 수집 CTA 자동 주입.
5. **Publishers (`publishers/`)**
   - 프론트매터가 포함된 Markdown/JSON 로컬 저장 및 WordPress REST API 연동 지원.

---

## 📁 디렉토리 구조

```
solar_content_agent/
├── agents/
│   ├── trend_hunter.py       # 실시간 트렌드 & 뉴스 수집 Agent
│   ├── solar_creator.py      # Upstage Solar 기반 SEO 블로그 생성 Agent
│   ├── omni_channel.py       # Threads/X, 인스타, 숏폼 대본 OSMU 변환 Agent
│   └── monetization.py       # 제휴마케팅 및 AdSense/CTA 수익화 Agent
├── publishers/
│   ├── markdown_publisher.py # 마크다운 & JSON 로컬 저장기
│   └── wordpress_publisher.py# 워드프레스 REST API 발행기
├── output/                   # 생성된 콘텐츠 산출물 디렉토리
├── tests/
│   └── test_agent_pipeline.py# Pytest 단위 & 통합 테스트 슈트
├── config.py                 # 환경변수 및 설정 관리
├── pipeline.py               # 5단계 End-to-End 오케스트레이터
├── main.py                   # 실행용 CLI 엔트리포인트
├── requirements.txt          # 의존성 목록
└── README.md
```

---

## 🚀 빠른 시작 가이드 (Quick Start)

### 1. 패키지 설치
```bash
pip install -r requirements.txt
```

### 2. 환경 변수 설정
프로젝트 루트 디렉토리에 `.env` 파일을 생성하고 Upstage API Key를 입력합니다:
```env
UPSTAGE_API_KEY=up_xxxxxxxxxxxxxxxxxxxxxxxx
```

### 3. 실행 방법
```bash
# 1. 실시간 급상승 키워드 1개 자동 탐색 및 생성
python main.py

# 2. 특정 이슈 키워드를 지정하여 생성
python main.py --keyword "차세대 고대역폭 메모리 HBM 기술 동향"

# 3. 실시간 급상승 키워드 상위 3건 일괄 생성
python main.py --limit 3
```

---

## 🧪 테스트 실행
```bash
pytest tests/test_agent_pipeline.py -v
```