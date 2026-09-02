import urllib.parse
from typing import List, Dict, Any
import feedparser

class TrendHunterAgent:
    def __init__(self):
        self.google_trends_rss = 'https://trends.google.co.kr/trending/rss?geo=KR'
        self.google_news_rss = 'https://news.google.com/rss/search?q={query}&hl=ko&gl=KR&ceid=KR:ko'

    def fetch_trending_topics(self, limit: int = 5) -> List[Dict[str, Any]]:
        try:
            feed = feedparser.parse(self.google_trends_rss)
            topics = []
            for entry in feed.entries[:limit]:
                news_items = []
                if hasattr(entry, 'ht_news_item'):
                    items = entry.ht_news_item if isinstance(entry.ht_news_item, list) else [entry.ht_news_item]
                    for item in items:
                        news_items.append({
                            'title': getattr(item, 'ht_news_item_title', ''),
                            'snippet': getattr(item, 'ht_news_item_snippet', ''),
                            'url': getattr(item, 'ht_news_item_url', ''),
                            'source': getattr(item, 'ht_news_item_source', '')
                        })
                topics.append({
                    'keyword': entry.title,
                    'approx_traffic': getattr(entry, 'ht_approx_traffic', 'N/A'),
                    'published': getattr(entry, 'published', ''),
                    'news_items': news_items,
                    'summary': entry.get('summary', '')
                })
            if topics:
                return topics
        except Exception as e:
            print(f'[TrendHunter] RSS fetch error: {e}')

        return [
            {
                'keyword': 'AI 반도체 및 차세대 고대역폭 메모리(HBM) 혁신',
                'approx_traffic': '50,000+',
                'published': '2026-09-01',
                'news_items': [
                    {
                        'title': '차세대 HBM 시장 선점 경쟁 가열... 기술 동향과 산업 전망',
                        'snippet': '글로벌 빅테크 기업들의 AI 칩 수요 급증으로 고성능 메모리 반도체 공급 및 기술 혁신이 가속화되고 있다.',
                        'url': 'https://example.com/news/1',
                        'source': '테크데일리'
                    }
                ],
                'summary': 'AI 연산 고도화에 따른 차세대 HBM 및 AI 가속기 시장의 최신 트렌드'
            },
            {
                'keyword': '2026 청년 주거 및 금융 지원 정책 총정리',
                'approx_traffic': '20,000+',
                'published': '2026-09-01',
                'news_items': [
                    {
                        'title': '청년 주택청약 및 저금리 대출 혜택 확대 발표',
                        'snippet': '정부가 하반기 신규 청년 맞춤형 주거 정책과 특별 금융 지원 상품을 공개했다.',
                        'url': 'https://example.com/news/2',
                        'source': '경제신문'
                    }
                ],
                'summary': '올해 하반기 달라지는 청년 전월세 및 주거 금융 지원 혜택 분석'
            }
        ]

    def search_news_for_keyword(self, keyword: str, limit: int = 3) -> List[Dict[str, str]]:
        encoded_query = urllib.parse.quote(keyword)
        url = self.google_news_rss.format(query=encoded_query)
        articles = []
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries[:limit]:
                articles.append({
                    'title': entry.title,
                    'link': entry.link,
                    'published': getattr(entry, 'published', ''),
                    'summary': getattr(entry, 'summary', '')
                })
        except Exception as e:
            print(f'[TrendHunter] News search error: {e}')
        return articles
