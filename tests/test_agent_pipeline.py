import os
import pytest
from agents.trend_hunter import TrendHunterAgent
from agents.solar_creator import SolarContentCreatorAgent
from agents.omni_channel import OmniChannelAgent
from agents.monetization import MonetizationAgent
from publishers.markdown_publisher import MarkdownPublisher
from pipeline import SolarContentOrchestrator

def test_trend_hunter():
    agent = TrendHunterAgent()
    topics = agent.fetch_trending_topics(limit=2)
    assert len(topics) >= 1
    assert 'keyword' in topics[0]

def test_solar_creator():
    agent = SolarContentCreatorAgent(api_key='mock_key')
    topic = {'keyword': 'AI Tech', 'summary': 'Next Gen HBM'}
    blog = agent.generate_blog_post(topic)
    assert 'title' in blog
    assert 'content_markdown' in blog
    assert 'tags' in blog

def test_monetization_injection():
    agent = MonetizationAgent()
    sample_blog = {
        'title': '2026 청년 정책 및 금융 혜택 총정리',
        'content_markdown': '# 2026 청년 정책\n\n## 1. 개요\n청년 지원금과 대출 혜택 분석.',
        'tags': ['청년', '정책', '금융']
    }
    monetized = agent.inject_monetization(sample_blog)
    assert 'ADSENSE' in monetized['content_markdown']
    assert 'monetization_meta' in monetized

def test_omni_channel():
    agent = OmniChannelAgent(api_key='mock_key')
    sample_blog = {
        'title': 'AI Tech Trend',
        'content_markdown': 'Market is growing fast.',
        'tags': ['AI', 'Tech']
    }
    multi = agent.convert_to_multi_channel(sample_blog)
    assert 'threads_x_thread' in multi
    assert 'instagram_card_news' in multi
    assert 'shortform_video_script' in multi

def test_orchestrator_pipeline(tmp_path):
    orchestrator = SolarContentOrchestrator()
    orchestrator.md_publisher.output_dir = str(tmp_path)
    
    topic = {
        'keyword': 'Tech Trend 2026',
        'summary': 'Next generation innovation',
        'news_items': []
    }
    result = orchestrator.run_pipeline_for_topic(topic)
    assert os.path.exists(result['saved_files']['blog_file'])
    assert os.path.exists(result['saved_files']['sns_file'])
    assert os.path.exists(result['saved_files']['meta_file'])
