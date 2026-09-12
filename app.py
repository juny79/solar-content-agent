import os
import glob
import json
import streamlit as st
from pipeline import SolarContentOrchestrator
from config import Config

# Page Configuration
st.set_page_config(
    page_title="Solar AI Content Agent Dashboard",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Modern Dashboard Styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E293B;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #64748B;
        margin-bottom: 1.5rem;
    }
    .stCard {
        background-color: #F8FAFC;
        border-radius: 12px;
        padding: 20px;
        border: 1px solid #E2E8F0;
        margin-bottom: 1rem;
    }
    .metric-box {
        background: linear-gradient(135deg, #6366F1 0%, #4F46E5 100%);
        color: white;
        padding: 15px;
        border-radius: 10px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# Header Section
st.markdown('<div class="main-header">🚀 Upstage Solar 멀티채널 콘텐츠 & 마케팅 Agent</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">실시간 트렌드 분석 ➔ SEO 블로그 자동 생성 ➔ SNS/숏폼 영상 변환 ➔ 수익화 마케팅</div>', unsafe_allow_html=True)

# Sidebar Controls
with st.sidebar:
    st.header("⚙️ Agent 파이프라인 제어")
    
    # 보안: API 키는 화면에 노출하지 않고 .env 로컬 환경변수에서만 안전하게 로드
    has_api_key = bool(Config.UPSTAGE_API_KEY and Config.UPSTAGE_API_KEY.strip() and Config.UPSTAGE_API_KEY != "your_upstage_api_key_here")
    
    st.markdown("### 🔒 보안 인증 상태")
    if has_api_key:
        st.success("🟢 Upstage API Key 로드 완료 (보안 모드)")
        st.caption("🔒 API Key는 `.env` 파일에 안전하게 격리되어 있으며 화면 및 클라이언트에 노출되지 않습니다.")
    else:
        st.warning("🟡 API Key 미설정 (시뮬레이션/Mock 모드)")
        st.caption("💡 `.env` 파일에 `UPSTAGE_API_KEY`를 설정하면 정식 API로 전환됩니다.")
    
    st.markdown("---")
    st.subheader("🎯 생성 모드 선택")
    mode = st.radio("모드 선택", ["실시간 급상승 트렌드 자동 탐색", "직접 키워드 입력"])
    
    custom_keyword = ""
    limit_count = 1
    if mode == "직접 키워드 입력":
        custom_keyword = st.text_input("이슈/키워드 입력", placeholder="예: 2026 AI 반도체 혁신 동향")
    else:
        limit_count = st.slider("수집할 트렌드 개수", min_value=1, max_value=5, value=1)
        
    start_btn = st.button("🚀 파이프라인 가동하기", type="primary", use_container_width=True)

# Main Content Layout Tabs
tab_run, tab_archive, tab_settings = st.tabs(["⚡ 실시간 실행 & 모니터링", "📁 생성된 콘텐츠 아카이브", "💡 수익화 & 보안 가이드"])

orchestrator = SolarContentOrchestrator()

with tab_run:
    if start_btn:
        st.subheader("실행 파이프라인 상태")
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Determine topics
        if mode == "직접 키워드 입력" and custom_keyword:
            topics = [{
                "keyword": custom_keyword,
                "approx_traffic": "사용자 지정",
                "published": "오늘",
                "summary": f"'{custom_keyword}' 관련 최신 동향 및 핵심 분석",
                "news_items": []
            }]
        else:
            status_text.text("🌐 [1/5] 실시간 급상승 키워드를 수집하는 중...")
            progress_bar.progress(15)
            topics = orchestrator.trend_agent.fetch_trending_topics(limit=limit_count)

        for i, topic in enumerate(topics, 1):
            st.markdown(f"### 🔥 주제 {i}: `{topic['keyword']}`")
            
            with st.status(f"🚀 '{topic['keyword']}' 콘텐츠 생성 파이프라인 진행 중...", expanded=True) as status:
                st.write("🔍 **Step 1**: 관련 뉴스 검색 및 팩트체크 컨텍스트 수집...")
                progress_bar.progress(30)
                
                st.write("✍️ **Step 2**: Upstage Solar LLM으로 SEO 최적화 블로그 생성 중...")
                progress_bar.progress(55)
                
                st.write("💰 **Step 3**: 맞춤형 제휴마케팅 링크, AdSense 슬롯, 뉴스레터 CTA 주입...")
                progress_bar.progress(75)
                
                st.write("📱 **Step 4**: Threads/X, 인스타그램 카드뉴스, 숏폼 대본 OSMU 변환...")
                progress_bar.progress(90)
                
                # Execute Pipeline
                result = orchestrator.run_pipeline_for_topic(topic)
                
                st.write("💾 **Step 5**: 마크다운 파일 및 메타데이터 로컬 저장 완료!")
                progress_bar.progress(100)
                status.update(label="✅ 모든 멀티채널 콘텐츠 생성 완료!", state="complete", expanded=False)
            
            # Display Results in Structured Columns
            col_b, col_s = st.columns([1.2, 1])
            
            with col_b:
                st.markdown("#### 📝 SEO 블로그 포스팅")
                blog = result["blog_post"]
                st.info(f"**카테고리**: {blog.get('category')} | **태그**: {', '.join(blog.get('tags', []))}")
                with st.expander("📄 블로그 본문 전체 보기", expanded=True):
                    st.markdown(blog.get("content_markdown"))
                    
            with col_s:
                st.markdown("#### 📱 SNS & 숏폼 영상 패키지")
                multi = result["multi_channel"]
                
                s_tab1, s_tab2, s_tab3 = st.tabs(["🧵 Threads/X", "🖼️ Instagram", "🎬 YouTube Shorts"])
                
                with s_tab1:
                    for idx, t in enumerate(multi.get("threads_x_thread", []), 1):
                        st.text_area(f"Tweet {idx}", t, height=80)
                        
                with s_tab2:
                    for card in multi.get("instagram_card_news", []):
                        st.markdown(f"**Slide {card.get('slide')}: {card.get('headline')}**")
                        st.write(card.get("body"))
                        st.caption(f"🎨 이미지 프롬프트: `{card.get('visual_prompt')}`")
                        st.divider()
                        
                with s_tab3:
                    for sc in multi.get("shortform_video_script", []):
                        st.markdown(f"**⏱️ {sc.get('time_sec')}**")
                        st.write(f"🗣️ **나레이션**: {sc.get('narration')}")
                        st.write(f"👀 **화면**: {sc.get('visual')}")
                        st.info(f"✨ **자막**: {sc.get('subtitle')}")
                        st.divider()
                        
            st.success(f"🎉 저장 완료: `{result['saved_files']['blog_file']}`")
            st.divider()
    else:
        st.info("👈 왼쪽 사이드바에서 모드를 선택하고 **[🚀 파이프라인 가동하기]** 버튼을 클릭하세요.")

with tab_archive:
    st.subheader("📂 최근 생성된 콘텐츠 목록")
    output_dir = "output"
    meta_files = sorted(glob.glob(os.path.join(output_dir, "meta_*.json")), reverse=True)
    
    if meta_files:
        selected_meta = st.selectbox("보관된 아티팩트 선택", meta_files)
        if selected_meta:
            with open(selected_meta, "r", encoding="utf-8") as f:
                saved_data = json.load(f)
                
            arc_col1, arc_col2 = st.columns([1.2, 1])
            with arc_col1:
                st.markdown("### 📄 블로그 포스팅")
                st.markdown(saved_data.get("blog_post", {}).get("content_markdown", ""))
            with arc_col2:
                st.markdown("### 📱 SNS / 영상 대본")
                st.json(saved_data.get("multi_channel", {}))
    else:
        st.write("아직 생성된 아카이브 파일이 없습니다.")

with tab_settings:
    st.subheader("🔒 보안 및 시스템 아키텍처 안내")
    st.markdown("""
    ### 🛡️ API 보안 정책
    1. **화면 노출 원천 차단**: 웹 UI 상에서 API 키 텍스트박스나 값을 렌더링하지 않으며, 서버 측 로컬 `.env` 파일에서만 직접 로드합니다.
    2. **Git 추적 제외 (`.gitignore`)**: `.env` 파일은 Git 버전 관리에 절대 포함되지 않아 GitHub 리포지토리에 커밋/푸시되지 않습니다.
    3. **메모리 보안**: 생성된 아티팩트(JSON/Markdown) 내부에도 API Key 등의 민감한 인증 정보는 기록되지 않습니다.

    ---
    ### 💡 시스템 아키텍처
    - **Upstage Solar LLM**: 한국어 문맥 이해 및 최신 SEO 최적화 글쓰기에 특화된 모델.
    - **자동 제휴마케팅 (Affiliate)**: 이슈 키워드에 맞춰 관련 도서/가젯 링크 자동 삽입.
    - **구글 애드센스 (AdSense)**: 상단 인라인 및 하단 최적 위치에 반응형 광고 태그 배치.
    - **OSMU 확장**: 1개의 블로그 글을 X/Threads, 인스타그램 카드뉴스, 숏폼 스크립트로 즉시 재생산.
    """)