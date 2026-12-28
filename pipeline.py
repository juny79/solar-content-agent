import sys
from typing import Dict, Any, List, Optional
from agents.trend_hunter import TrendHunterAgent
from agents.solar_creator import SolarContentCreatorAgent, select_news
from agents.omni_channel import OmniChannelAgent
from agents.monetization import MonetizationAgent
from publishers.markdown_publisher import MarkdownPublisher
from publishers.wordpress_publisher import WordPressPublisher

# Windows 콘솔 및 Streamlit 서브프로세스 표준 출력 인코딩 UTF-8 강제
if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

def get_fallback_notes(blog_post: Dict[str, Any], multi_channel: Dict[str, Any]) -> List[str]:
    """Solar API 대신 템플릿으로 만들어진 항목과 이유 (모두 AI로 생성됐으면 빈 목록)"""
    return [
        f"{name}: {data.get('fallback_reason') or '원인 미상'}"
        for name, data in (("블로그", blog_post), ("SNS/영상 대본", multi_channel))
        if data.get("is_fallback")
    ]

def get_source_note(topic: Dict[str, Any], additional_news: List[Dict[str, str]]) -> str:
    """글의 근거가 부족하면 경고 문구, 충분하면 빈 문자열"""
    if topic.get("is_sample"):
        return "트렌드 수집에 실패해 실제 뉴스가 아닌 예시 주제로 작성했습니다. 발행하지 마세요."
    if not any(news.get("snippet") for news in select_news(topic, additional_news)):
        return "기사 내용을 확보하지 못한 상태로 작성했습니다. 발행 전에 사실을 확인하세요."
    return ""

class SolarContentOrchestrator:
    def __init__(self, api_key: Optional[str] = None):
        self.trend_agent = TrendHunterAgent()
        self.solar_creator = SolarContentCreatorAgent(api_key=api_key)
        self.omni_channel = OmniChannelAgent(api_key=api_key)
        self.monetizer = MonetizationAgent()
        self.md_publisher = MarkdownPublisher()
        self.wp_publisher = WordPressPublisher()

    def run_pipeline_for_topic(self, topic: Dict[str, Any]) -> Dict[str, Any]:
        keyword = topic.get("keyword", "")
        # Windows 콘솔 환경 cp949 인코딩 충돌 방지를 위해 안전한 텍스트로 로깅
        print(f"\n[1/5] [SEARCH] '{keyword}' 관련 최신 뉴스 수집 및 팩트체크 중...", flush=True)
        additional_news = self.trend_agent.search_news_for_keyword(keyword, limit=3)
        used_news = select_news(topic, additional_news)
        print(f"      기사 {len(used_news)}건 사용 (요약 확보 {sum(bool(n.get('snippet')) for n in used_news)}건)", flush=True)

        print(f"[2/5] [WRITE] Upstage Solar LLM으로 SEO 최적화 블로그 본문 작성 중...", flush=True)
        raw_blog = self.solar_creator.generate_blog_post(topic, additional_news)

        print(f"[3/5] [MONETIZE] 맞춤형 제휴마케팅 & 애드센스 & 리드 CTA 수익화 레이어 주입 중...", flush=True)
        monetized_blog = self.monetizer.inject_monetization(raw_blog)

        print(f"[4/5] [OSMU] 멀티채널(Threads/X, Instagram, 숏폼 영상 대본) 변환 중...", flush=True)
        multi_channel_content = self.omni_channel.convert_to_multi_channel(monetized_blog)

        print(f"[5/5] [SAVE] 산출물 로컬 저장 및 CMS 퍼블리싱 처리 중...", flush=True)
        saved_files = self.md_publisher.publish_all(topic, monetized_blog, multi_channel_content)

        return {
            "topic": topic,
            "blog_post": monetized_blog,
            "multi_channel": multi_channel_content,
            "saved_files": saved_files,
            "source_note": get_source_note(topic, additional_news),
            "fallback_notes": get_fallback_notes(monetized_blog, multi_channel_content)
        }