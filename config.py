import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    UPSTAGE_API_KEY = os.getenv('UPSTAGE_API_KEY', '')
    UPSTAGE_BASE_URL = os.getenv('UPSTAGE_BASE_URL', 'https://api.upstage.ai/v1/solar')
    SOLAR_MODEL_PRO = os.getenv('SOLAR_MODEL_PRO', 'solar-pro')
    SOLAR_MODEL_MINI = os.getenv('SOLAR_MODEL_MINI', 'solar-mini')
    DEFAULT_AFFILIATE_DISCLAIMER = '※ 본 포스팅은 제휴 마케팅 활동의 일환으로 일정액의 수수료를 제공받을 수 있습니다.'
    NEWSLETTER_CTA_TEXT = '🔔 최신 트렌드와 알짜 꿀팁을 매주 무료로 받아보시려면 [뉴스레터 구독하기](#)를 클릭하세요!'
    OUTPUT_DIR = os.getenv('OUTPUT_DIR', os.path.join(os.path.dirname(__file__), 'output'))
