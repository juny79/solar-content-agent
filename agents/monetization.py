from typing import Dict, Any, List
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
            affiliate_md = f"\n\n---\n\n### {matched_affiliate['recommendation_title']}\n"
            for prod in matched_affiliate["products"]:
                affiliate_md += f"- 🛒 **[{prod['name']}]({prod['link']})**\n"
            affiliate_md += f"\n> {Config.DEFAULT_AFFILIATE_DISCLAIMER}\n"

        adsense_slot_1 = "\n\n<!-- ADSENSE_RESPONSIVE_INLINE_TOP -->\n\n"
        adsense_slot_bottom = "\n\n<!-- ADSENSE_RESPONSIVE_BOTTOM -->\n\n"
        
        if "## 1." in content:
            content = content.replace("## 1.", f"{adsense_slot_1}## 1.")
        else:
            content = f"{adsense_slot_1}{content}"

        lead_cta_md = f"\n\n---\n\n{Config.NEWSLETTER_CTA_TEXT}\n"
        enriched_content = f"{content}{affiliate_md}{adsense_slot_bottom}{lead_cta_md}"

        return {
            "is_fallback": blog_post.get("is_fallback", False),
            "fallback_reason": blog_post.get("fallback_reason", ""),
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
