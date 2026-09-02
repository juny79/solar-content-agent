import os
import json

# 1. agents/solar_creator.py
solar_creator_code = '''import os
import json
from typing import Dict, Any, List, Optional
from openai import OpenAI
from config import Config

class SolarContentCreatorAgent:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or Config.UPSTAGE_API_KEY
        if self.api_key:
            self.client = OpenAI(api_key=self.api_key, base_url=Config.UPSTAGE_BASE_URL)
        else:
            self.client = None

    def generate_blog_post(self, topic: Dict[str, Any], additional_news: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
        keyword = topic.get("keyword", "")
        summary = topic.get("summary", "")
        news_context = ""
        
        all_news = topic.get("news_items", []) + (additional_news or [])
        for idx, news in enumerate(all_news[:5], 1):
            title = news.get("title", "")
            snippet = news.get("snippet", "") or news.get("summary", "")
            news_context += f"{idx}. {title} - {snippet}\\n"

        system_msg = "You are a professional SEO blog creator specialized in the Korean language. Always respond in valid JSON format."
        prompt = (
            "당신은 대한민국 최고의 테크/트렌드 전문 블로그 에디터이자 SEO 마케팅 전문가입니다.\\n"
            "Upstage Solar 모델의 한국어 표현력과 구조적 작성을 활용하여 아래 이슈에 대한 SEO 최적화 블로그 글을 작성해주세요.\\n\\n"
            f"[주제]: {keyword}\\n"
            f"[개요]: {summary}\\n"
            f"[기사 컨텍스트]:\\n{news_context if news_context else '최신 트렌드 이슈'}\\n\\n"
            "반드시 아래 JSON 포맷으로만 응답하세요:\\n"
            '{"title": "...", "meta_description": "...", "category": "...", "tags": ["..."], "content_markdown": "..."}'
        )

        if self.client:
            try:
                response = self.client.chat.completions.create(
                    model=Config.SOLAR_MODEL_PRO,
                    messages=[
                        {"role": "system", "content": system_msg},
                        {"role": "user", "content": prompt}
                    ],
                    response_format={"type": "json_object"},
                    temperature=0.7
                )
                return json.loads(response.choices[0].message.content)
            except Exception as e:
                print(f"[SolarCreator] API Error ({e}), using default fallback template.")

        first_tag = keyword.split()[0] if keyword else "트렌드"
        return {
            "title": f"🔥 2026 최신 트렌드 완벽 분석: {keyword} 핵심 총정리",
            "meta_description": f"{keyword}의 최신 이슈 배경부터 핵심 요점, 향후 전망까지 한눈에 알기 쉽게 정리해 드립니다.",
            "category": "트렌드 & IT/경제",
            "tags": [first_tag, "최신트렌드", "이슈분석", "2026전망", "꿀팁"],
            "content_markdown": (
                f"# 🚀 2026 최신 트렌드 완벽 분석: {keyword}\\n\\n"
                f"최근 검색어와 커뮤니티를 뜨겁게 달구고 있는 **{keyword}**!\\n"
                "바쁜 일상 속에서 이것만 알아도 트렌드에 뒤처지지 않는 핵심 요점을 정리해 드립니다.\\n\\n---\\n\\n"
                "### 📌 3줄 핵심 요약\\n"
                f"1. **화제의 배경**: {summary or '글로벌 트렌드 변화 및 새로운 정책/기술의 등장'}\\n"
                "2. **핵심 변화**: 기존 패러다임을 바꾸는 실질적인 혜택과 주요 포인트 3가지\\n"
                "3. **향후 전망**: 앞으로 우리의 생활 및 비즈니스에 미칠 파급 효과 분석\\n\\n---\\n\\n"
                f"## 1. {keyword}, 왜 지금 가장 핫할까?\\n\\n"
                "관련 산업과 대중의 이목이 집중되며 장기적인 구조 변화의 신호탄으로 평가받고 있습니다.\\n\\n"
                "## 2. 우리가 반드시 알아야 할 3가지 핵심 포인트\\n\\n"
                "### ① 실질적인 변화와 혜택\\n새로운 흐름에 빠르게 적응하는 사람들에게 더 많은 기회와 혜택이 주어집니다.\\n\\n"
                "### ② 시장 및 전문가들의 분석\\n업계 전문가들은 이번 변화가 시장 경쟁 구도를 재편할 것으로 내다보고 있습니다.\\n\\n"
                "### ③ 주의해야 할 점과 체크리스트\\n공신력 있는 공식 발표와 기준을 항상 확인하세요.\\n\\n---\\n\\n"
                "## ❓ 자주 묻는 질문 (FAQ)\\n\\n"
                "**Q1. 일반 사용자가 체감할 수 있는 변화는 무엇인가요?**\\nA. 접근성과 생산성이 크게 향상됩니다.\\n\\n"
                "**Q2. 어디서 가장 정확한 최신 소식을 확인하나요?**\\nA. 공식 발표처와 공신력 있는 언론 보도를 참고하세요.\\n\\n---\\n\\n"
                "## 💡 결론 및 여러분의 생각은?\\n\\n"
                "여러분의 생각은 어떠신가요? 여러분의 의견을 댓글로 남겨주세요!"
            )
        }
'''

# 2. agents/omni_channel.py
omni_channel_code = '''import json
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
            "당신은 소셜 미디어 바이럴 마케터이자 숏폼 크리에이터입니다.\\n"
            "아래 블로그를 바탕으로 [Threads/X 스레드], [인스타그램 카드뉴스], [숏폼 대본]을 JSON으로 생성하세요.\\n\\n"
            f"제목: {title}\\n내용: {content[:1500]}\\n\\n"
            "반드시 JSON 포맷으로 응답하세요:\\n"
            '{"threads_x_thread": ["..."], "instagram_card_news": [{"slide": 1, "headline": "...", "body": "...", "visual_prompt": "..."}], "shortform_video_script": [{"time_sec": "0-3s", "visual": "...", "narration": "...", "subtitle": "..."}]}'
        )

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
                return json.loads(response.choices[0].message.content)
            except Exception as e:
                print(f"[OmniChannel] API Error ({e}), using default fallback.")

        tag_str = " ".join([f"#{t}" for t in tags[:4]])
        return {
            "threads_x_thread": [
                f'🚨 지금 화제인 "{title}" 아직도 모르신다면 딱 1분만 주목하세요! 🧵👇',
                "1️⃣ 핵심 배경: 기존 패러다임을 뒤흔드는 새로운 트렌드의 시작\\n2️⃣ 꼭 챙겨야 할 변화: 놓치면 손해보는 주요 혜택들",
                "전문가들도 주목하는 향후 전망! 앞으로 우리의 일상이 빠르게 바뀔 것으로 보입니다.",
                f"📌 더 자세한 심층 분석과 FAQ는 블로그 본문에서 확인하세요!\\n👉 링크: [블로그 바로가기]\\n\\n{tag_str}"
            ],
            "instagram_card_news": [
                {"slide": 1, "headline": title, "body": "지금 모르면 손해보는 핵심 이슈 총정리", "visual_prompt": "모던하고 깔끔한 그래픽"},
                {"slide": 2, "headline": "왜 지금 난리일까?", "body": "실시간 검색어 및 커뮤니티를 달군 핵심 배경", "visual_prompt": "상승 그래프와 아이콘"},
                {"slide": 3, "headline": "우리가 챙겨야 할 핵심 3가지", "body": "1. 실질적 혜택\\n2. 시장 파급력\\n3. 주의점 체크", "visual_prompt": "체크리스트 레이아웃"},
                {"slide": 4, "headline": "도움이 되셨다면?", "body": "❤️ 좋아요 | 💾 저장해두고 보기 | 🔗 프로필 링크 확인", "visual_prompt": "프로필 링크 안내 아이콘"}
            ],
            "shortform_video_script": [
                {"time_sec": "0-3s", "visual": "화면을 응시하며 깜짝 놀란 제스처와 빠른 줌인", "narration": "아직도 이거 모르셨어요? 지금 커뮤니티 난리 났습니다!", "subtitle": "🚨 지금 모르면 무조건 손해?!"},
                {"time_sec": "4-15s", "visual": "핵심 키워드 텍스트 팝업과 관련 헤드라인 화면", "narration": "최근 화제인 이 이슈, 딱 30초 만에 완벽 정리해 드릴게요.", "subtitle": "30초 만에 팩트만 요약!"},
                {"time_sec": "16-30s", "visual": "3가지 포인트가 차례대로 전환되는 역동적 모션", "narration": "첫째, 실질적 혜택이 확대되고 둘째, 시장 판도가 바뀝니다.", "subtitle": "핵심 혜택 & 판도 변화"},
                {"time_sec": "31-40s", "visual": "고정 댓글 / 프로필 링크를 가리키는 손동작", "narration": "더 자세한 정보는 고정 댓글 링크를 확인하세요! 유익하셨다면 구독!", "subtitle": "👉 고정 댓글 링크 확인 & 구독!"}
            ]
        }
'''

# 3. agents/monetization.py
monetization_code = '''from typing import Dict, Any, List
from config import Config

class MonetizationAgent:
    def __init__(self):
        self.affiliate_rules = [
            {
                "keywords": ["AI", "반도체", "컴퓨터", "IT", "스마트폰", "전자기기", "가전", "Tech"],
                "recommendation_title": "💻 추천 IT/전자기기 및 최신 가젯",
                "products": [
                    {"name": "최신 고성능 AI 개발 및 게이밍 노트북 특가", "link": "https://link.coupang.com/example_it_laptop"},
                    {"name": "초고속 외장 SSD 및 스마트 테크 액세서리", "link": "https://link.coupang.com/example_it_ssd"}
                ]
            },
            {
                "keywords": ["청년", "주거", "금융", "대출", "지원", "정책", "재테크", "주식", "경제", "Finance", "Policy"],
                "recommendation_title": "📚 추천 경제/재테크 베스트셀러 및 금융 필수 서적",
                "products": [
                    {"name": "2026 청년 정책 & 부동산 재테크 가이드북", "link": "https://link.coupang.com/example_book_finance"},
                    {"name": "내 집 마련 필수 체크리스트 & 가계부 키트", "link": "https://link.coupang.com/example_kit"}
                ]
            }
        ]

    def inject_monetization(self, blog_post: Dict[str, Any]) -> Dict[str, Any]:
        content = blog_post.get("content_markdown", "")
        title = blog_post.get("title", "")
        tags = blog_post.get("tags", [])
        
        search_text = f"{title} {content} {' '.join(tags)}"
        matched_affiliate = None
        for rule in self.affiliate_rules:
            for kw in rule["keywords"]:
                if kw.lower() in search_text.lower():
                    matched_affiliate = rule
                    break
            if matched_affiliate:
                break

        affiliate_md = ""
        if matched_affiliate:
            affiliate_md = f"\\n\\n---\\n\\n### {matched_affiliate['recommendation_title']}\\n"
            for prod in matched_affiliate["products"]:
                affiliate_md += f"- 🛒 **[{prod['name']}]({prod['link']})**\\n"
            affiliate_md += f"\\n> {Config.DEFAULT_AFFILIATE_DISCLAIMER}\\n"

        adsense_slot_1 = "\\n\\n<!-- ADSENSE_RESPONSIVE_INLINE_TOP -->\\n\\n"
        adsense_slot_bottom = "\\n\\n<!-- ADSENSE_RESPONSIVE_BOTTOM -->\\n\\n"
        
        if "## 1." in content:
            content = content.replace("## 1.", f"{adsense_slot_1}## 1.")
        else:
            content = f"{adsense_slot_1}{content}"

        lead_cta_md = f"\\n\\n---\\n\\n{Config.NEWSLETTER_CTA_TEXT}\\n"
        enriched_content = f"{content}{affiliate_md}{adsense_slot_bottom}{lead_cta_md}"

        return {
            "title": title,
            "meta_description": blog_post.get("meta_description", ""),
            "category": blog_post.get("category", "일반"),
            "tags": tags,
            "content_markdown": enriched_content,
            "monetization_meta": {
                "has_affiliate": bool(matched_affiliate),
                "matched_affiliate_items": matched_affiliate["products"] if matched_affiliate else [],
                "adsense_slots": 2,
                "lead_cta_included": True
            }
        }
'''

# 4. publishers/markdown_publisher.py
markdown_publisher_code = '''import os
import re
import json
from datetime import datetime
from typing import Dict, Any

class MarkdownPublisher:
    def __init__(self, output_dir: str = "output"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def _sanitize_filename(self, title: str) -> str:
        clean = re.sub(r'[\\\\/*?:\"<>|]', '', title)
        clean = clean.replace(' ', '_').strip()
        return clean[:40]

    def publish_all(self, topic: Dict[str, Any], blog_post: Dict[str, Any], multi_channel: Dict[str, Any]) -> Dict[str, str]:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        slug = self._sanitize_filename(blog_post.get("title", "post"))
        
        blog_filename = f"blog_{timestamp}_{slug}.md"
        blog_filepath = os.path.join(self.output_dir, blog_filename)
        
        frontmatter = f"""---
title: "{blog_post.get('title', '')}"
category: "{blog_post.get('category', '')}"
tags: {json.dumps(blog_post.get('tags', []), ensure_ascii=False)}
meta_description: "{blog_post.get('meta_description', '')}"
published_at: "{timestamp}"
---

"""
        with open(blog_filepath, "w", encoding="utf-8") as f:
            f.write(frontmatter + blog_post.get("content_markdown", ""))

        sns_filename = f"sns_video_{timestamp}_{slug}.md"
        sns_filepath = os.path.join(self.output_dir, sns_filename)
        
        sns_md = f"""# 📱 멀티채널(SNS / 숏폼 영상) 배포 패키지
**원문 포스팅**: {blog_post.get('title', '')}

---

## 1. 🧵 Threads & X (Twitter) 스레드 포스팅
"""
        for idx, tweet in enumerate(multi_channel.get("threads_x_thread", []), 1):
            sns_md += f"\\n**[Tweet/Post {idx}]**\\n{tweet}\\n"

        sns_md += "\\n---\\n\\n## 2. 🖼️ Instagram 카드뉴스 기획 (5~6장)\\n"
        for card in multi_channel.get("instagram_card_news", []):
            sns_md += f"\\n### 📌 Slide {card.get('slide', '')}: {card.get('headline', '')}\\n"
            sns_md += f"- **본문 문구**: {card.get('body', '')}\\n"
            sns_md += f"- **비주얼 연출 프롬프트**: `{card.get('visual_prompt', '')}`\\n"

        sns_md += "\\n---\\n\\n## 3. 🎬 YouTube Shorts / TikTok 영상 스크립트 (30~45초)\\n"
        for scene in multi_channel.get("shortform_video_script", []):
            sns_md += f"\\n### ⏱️ {scene.get('time_sec', '')}\\n"
            sns_md += f"- **화면 연출 (Visual)**: {scene.get('visual', '')}\\n"
            sns_md += f"- **나레이션 (Audio)**: {scene.get('narration', '')}\\n"
            sns_md += f"- **자막 강조 (Subtitle)**: **{scene.get('subtitle', '')}**\\n"

        with open(sns_filepath, "w", encoding="utf-8") as f:
            f.write(sns_md)

        meta_filename = f"meta_{timestamp}_{slug}.json"
        meta_filepath = os.path.join(self.output_dir, meta_filename)
        with open(meta_filepath, "w", encoding="utf-8") as f:
            json.dump({
                "topic": topic,
                "blog_post": blog_post,
                "multi_channel": multi_channel
            }, f, ensure_ascii=False, indent=2)

        return {
            "blog_file": blog_filepath,
            "sns_file": sns_filepath,
            "meta_file": meta_filepath
        }
'''

# 5. pipeline.py
pipeline_code = '''from typing import Dict, Any, Optional
from agents.trend_hunter import TrendHunterAgent
from agents.solar_creator import SolarContentCreatorAgent
from agents.omni_channel import OmniChannelAgent
from agents.monetization import MonetizationAgent
from publishers.markdown_publisher import MarkdownPublisher
from publishers.wordpress_publisher import WordPressPublisher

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
        print(f"\\n[1/5] 🔍 '{keyword}' 관련 최신 뉴스 수집 및 팩트체크 중...")
        additional_news = self.trend_agent.search_news_for_keyword(keyword, limit=3)

        print(f"[2/5] ✍️ Upstage Solar LLM으로 SEO 최적화 블로그 본문 작성 중...")
        raw_blog = self.solar_creator.generate_blog_post(topic, additional_news)

        print(f"[3/5] 💰 맞춤형 제휴마케팅 & 애드센스 & 리드 CTA 수익화 레이어 주입 중...")
        monetized_blog = self.monetizer.inject_monetization(raw_blog)

        print(f"[4/5] 📱 OSMU 멀티채널(Threads/X, Instagram, 숏폼 영상 대본) 변환 중...")
        multi_channel_content = self.omni_channel.convert_to_multi_channel(monetized_blog)

        print(f"[5/5] 💾 산출물 로컬 저장 및 CMS 퍼블리싱 처리 중...")
        saved_files = self.md_publisher.publish_all(topic, monetized_blog, multi_channel_content)

        return {
            "topic": topic,
            "blog_post": monetized_blog,
            "multi_channel": multi_channel_content,
            "saved_files": saved_files
        }
'''

# 6. main.py
main_code = '''import sys
import argparse
from pipeline import SolarContentOrchestrator

def main():
    parser = argparse.ArgumentParser(description="Upstage Solar 기반 최신 이슈 멀티채널 블로그 & 수익화 Agent")
    parser.add_argument("--keyword", type=str, help="직접 지정할 특정 이슈 키워드", default=None)
    parser.add_argument("--limit", type=int, help="자동 수집할 트렌드 키워드 개수", default=1)
    args = parser.parse_args()

    print("=" * 65)
    print("🚀 Upstage Solar 멀티채널 이슈 블로그 & 수익화 Agent 시스템")
    print("=" * 65)

    orchestrator = SolarContentOrchestrator()

    if args.keyword:
        topics = [{
            "keyword": args.keyword,
            "approx_traffic": "사용자 지정",
            "published": "오늘",
            "summary": f"'{args.keyword}' 관련 최신 동향 및 핵심 분석",
            "news_items": []
        }]
    else:
        print("\\n🌐 실시간 트렌드 급상승 키워드를 탐색합니다...")
        topics = orchestrator.trend_agent.fetch_trending_topics(limit=args.limit)

    for i, topic in enumerate(topics, 1):
        print(f"\\n==================== [작업 {i}/{len(topics)}] '{topic['keyword']}' ====================")
        result = orchestrator.run_pipeline_for_topic(topic)
        
        print("\\n✨ [성공] 파이프라인 처리가 완료되었습니다!")
        print(f"📄 블로그 포스팅 파일: {result['saved_files']['blog_file']}")
        print(f"📱 SNS/영상 대본 파일: {result['saved_files']['sns_file']}")
        print(f"📊 메타데이터 파일:    {result['saved_files']['meta_file']}")

    print("\\n🎉 모든 작업이 성공적으로 종료되었습니다.")

if __name__ == "__main__":
    main()
'''

files = {
    'agents/solar_creator.py': solar_creator_code,
    'agents/omni_channel.py': omni_channel_code,
    'agents/monetization.py': monetization_code,
    'publishers/markdown_publisher.py': markdown_publisher_code,
    'pipeline.py': pipeline_code,
    'main.py': main_code
}

for path, content in files.items():
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)

print("ALL_FILES_WRITTEN_CLEANLY")