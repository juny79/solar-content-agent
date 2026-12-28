import re
import urllib.parse
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from html import unescape
from html.parser import HTMLParser
from typing import List, Dict, Any
import feedparser
import requests

REQUEST_HEADERS = {'User-Agent': 'Mozilla/5.0 (compatible; NewsSummaryReader/1.0)'}
MAX_PAGE_BYTES = 1_000_000
MAX_SNIPPET_CHARS = 400

class _MetaDescriptionParser(HTMLParser):
    """기사 페이지의 공개용 요약문(meta description)만 읽는 파서"""

    def __init__(self):
        super().__init__()
        self.descriptions = []

    def handle_starttag(self, tag, attrs):
        if tag == 'meta':
            attr = dict(attrs)
            name = (attr.get('property') or attr.get('name') or '').lower()
            if name in ('og:description', 'description') and attr.get('content'):
                self.descriptions.append(attr['content'])

def _clean_text(text: str) -> str:
    text = re.sub(r'<[^>]+>', ' ', unescape(text or ''))
    return re.sub(r'\s+', ' ', text).strip()

def _local_name(element: ET.Element) -> str:
    return element.tag.rsplit('}', 1)[-1]

class TrendHunterAgent:
    def __init__(self):
        self.google_trends_rss = 'https://trends.google.co.kr/trending/rss?geo=KR'
        self.google_news_rss = 'https://news.google.com/rss/search?q={query}&hl=ko&gl=KR&ceid=KR:ko'

    def _get(self, url: str) -> requests.Response:
        response = requests.get(url, headers=REQUEST_HEADERS, timeout=10)
        response.raise_for_status()
        return response

    def _parse_trends(self, xml: bytes, limit: int) -> List[Dict[str, Any]]:
        """feedparser는 주제 하나에 여러 개인 ht:news_item을 읽지 못해 직접 파싱"""
        topics = []
        for entry in list(ET.fromstring(xml).iter('item'))[:limit]:
            fields = {_local_name(child): _clean_text(child.text) for child in entry}
            news_items = []
            for item in entry:
                if _local_name(item) != 'news_item':
                    continue
                news = {_local_name(child): _clean_text(child.text) for child in item}
                if news.get('news_item_title'):
                    news_items.append({
                        'title': news['news_item_title'],
                        'snippet': news.get('news_item_snippet', ''),
                        'url': news.get('news_item_url', ''),
                        'source': news.get('news_item_source', '')
                    })
            if fields.get('title'):
                topics.append({
                    'keyword': fields['title'],
                    'approx_traffic': fields.get('approx_traffic') or 'N/A',
                    'published': fields.get('pubDate', ''),
                    'news_items': news_items,
                    'summary': fields.get('description', '')
                })
        return topics

    def _fetch_description(self, url: str) -> str:
        """기사 페이지의 요약문을 반환. 접근이 거부되거나 실패하면 빈 문자열"""
        if not url.startswith(('http://', 'https://')):
            return ''
        try:
            with requests.get(url, headers=REQUEST_HEADERS, timeout=5, stream=True) as response:
                response.raise_for_status()
                page = b''
                for chunk in response.iter_content(65536):
                    page += chunk
                    if len(page) >= MAX_PAGE_BYTES or b'</head>' in page:
                        break
                declared = re.search(rb'charset=["\']?([\w-]+)', response.headers.get('Content-Type', '').encode() + page[:4096], re.I)
            try:
                text = page.decode(declared.group(1).decode() if declared else 'utf-8', 'replace')
            except LookupError:
                text = page.decode('utf-8', 'replace')
            parser = _MetaDescriptionParser()
            parser.feed(text)
            return max(map(_clean_text, parser.descriptions), key=len, default='')[:MAX_SNIPPET_CHARS]
        except Exception as e:
            print(f'[TrendHunter] 기사 요약을 가져오지 못함: {urllib.parse.urlsplit(url).netloc} ({type(e).__name__})')
            return ''

    def _fill_snippets(self, news_items: List[Dict[str, str]]) -> None:
        missing = [item for item in news_items if not item['snippet'] and item['url']]
        with ThreadPoolExecutor(max_workers=6) as pool:
            for item, snippet in zip(missing, pool.map(lambda i: self._fetch_description(i['url']), missing)):
                item['snippet'] = snippet

    def fetch_trending_topics(self, limit: int = 5) -> List[Dict[str, Any]]:
        try:
            topics = self._parse_trends(self._get(self.google_trends_rss).content, limit)
            self._fill_snippets([item for topic in topics for item in topic['news_items']])
            if topics:
                return topics
        except Exception as e:
            print(f'[TrendHunter] RSS fetch error: {e}')

        return [
            {
                'is_sample': True,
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
                'is_sample': True,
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
            feed = feedparser.parse(self._get(url).content)
            for entry in feed.entries[:limit]:
                title = _clean_text(entry.title)
                source = _clean_text(entry.get('source', {}).get('title', ''))
                headline = title.removesuffix(f' - {source}') if source else title
                summary = _clean_text(getattr(entry, 'summary', ''))
                # Google 뉴스의 요약은 보통 제목을 반복하므로 내용이 있을 때만 사용
                snippet = '' if summary.startswith(headline) else summary
                articles.append({
                    'title': title,
                    'link': entry.link,
                    'published': getattr(entry, 'published', ''),
                    'snippet': snippet,
                    'source': source
                })
        except Exception as e:
            print(f'[TrendHunter] News search error: {e}')
        return articles
