import json
from typing import Dict, Any, List, Optional
from openai import OpenAI
from config import Config

class OmniChannelAgent:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or Config.UPSTAGE_API_KEY
        if self.api_key:
            self.client = OpenAI(api_key=self.api_key, base_url=Config.UPSTAGE_BASE_URL)
        else:
            self.client = None

    def convert_to_multi_channel(self, blog_post: Dict[str, Any]) -> Dict[str, Any]:
        title = blog_post.get("title", "")
        content = blog_post.get("content_markdown", "")
        tags = blog_post.get("tags", [])

        prompt = (
            "당신은 소셜 미디어 바이럴 마케터이자 숏폼 크리에이터입니다.\n"
            "아래 블로그를 바탕으로 [Threads/X 스레드], [인스타그램 카드뉴스], [숏폼 대본]을 JSON으로 생성하세요.\n\n"
            f"제목: {title}\n내용: {content[:1500]}\n\n"
            "반드시 JSON 포맷으로 응답하세요:\n"
            '{"threads_x_thread": ["..."], "instagram_card_news": [{"slide": 1, "headline": "...", "body": "...", "visual_prompt": "..."}], "shortform_video_script": [{"time_sec": "0-3s", "visual": "...", "narration": "...", "subtitle": "..."}]}'
        )

        fallback_reason = "API 키 미설정"
        if self.client:
            try:
                response = self.client.chat.completions.create(
                    model=Config.SOLAR_MODEL_PRO,
                    messages=[
                        {"role": "system", "content": "You are a social media viral growth specialist. Always return valid JSON output."},
                        {"role": "user", "content": prompt}
                    ],
                    response_format={"type": "json_object"},
                    temperature=0.7
                )
                multi = json.loads(response.choices[0].message.content)
                channels = ("threads_x_thread", "instagram_card_news", "shortform_video_script")
                if not isinstance(multi, dict) or not any(multi.get(c) for c in channels):
                    raise ValueError("응답에 채널 콘텐츠가 없습니다")
                return {**multi, "is_fallback": False}
            except Exception as e:
                print(f"[OmniChannel] API Error ({e}), using default fallback.")
                fallback_reason = f"Solar API 오류 ({type(e).__name__})"

        tag_str = " ".join([f"#{t}" for t in tags[:4]])
        return {
            "is_fallback": True,
            "fallback_reason": fallback_reason,
            "threads_x_thread": [
                f'🚨 지금 화제인 "{title}" 아직도 모르신다면 딱 1분만 주목하세요! 🧵👇',
                "1️⃣ 핵심 배경: 기존 패러다임을 뒤흔드는 새로운 트렌드의 시작\n2️⃣ 꼭 챙겨야 할 변화: 놓치면 손해보는 주요 혜택들",
                "전문가들도 주목하는 향후 전망! 앞으로 우리의 일상이 빠르게 바뀔 것으로 보입니다.",
                f"📌 더 자세한 심층 분석과 FAQ는 블로그 본문에서 확인하세요!\n👉 링크: [블로그 바로가기]\n\n{tag_str}"
            ],
            "instagram_card_news": [
                {"slide": 1, "headline": title, "body": "지금 모르면 손해보는 핵심 이슈 총정리", "visual_prompt": "모던하고 깔끔한 그래픽"},
                {"slide": 2, "headline": "왜 지금 난리일까?", "body": "실시간 검색어 및 커뮤니티를 달군 핵심 배경", "visual_prompt": "상승 그래프와 아이콘"},
                {"slide": 3, "headline": "우리가 챙겨야 할 핵심 3가지", "body": "1. 실질적 혜택\n2. 시장 파급력\n3. 주의점 체크", "visual_prompt": "체크리스트 레이아웃"},
                {"slide": 4, "headline": "도움이 되셨다면?", "body": "❤️ 좋아요 | 💾 저장해두고 보기 | 🔗 프로필 링크 확인", "visual_prompt": "프로필 링크 안내 아이콘"}
            ],
            "shortform_video_script": [
                {"time_sec": "0-3s", "visual": "화면을 응시하며 깜짝 놀란 제스처와 빠른 줌인", "narration": "아직도 이거 모르셨어요? 지금 커뮤니티 난리 났습니다!", "subtitle": "🚨 지금 모르면 무조건 손해?!"},
                {"time_sec": "4-15s", "visual": "핵심 키워드 텍스트 팝업과 관련 헤드라인 화면", "narration": "최근 화제인 이 이슈, 딱 30초 만에 완벽 정리해 드릴게요.", "subtitle": "30초 만에 팩트만 요약!"},
                {"time_sec": "16-30s", "visual": "3가지 포인트가 차례대로 전환되는 역동적 모션", "narration": "첫째, 실질적 혜택이 확대되고 둘째, 시장 판도가 바뀝니다.", "subtitle": "핵심 혜택 & 판도 변화"},
                {"time_sec": "31-40s", "visual": "고정 댓글 / 프로필 링크를 가리키는 손동작", "narration": "더 자세한 정보는 고정 댓글 링크를 확인하세요! 유익하셨다면 구독!", "subtitle": "👉 고정 댓글 링크 확인 & 구독!"}
            ]
        }
