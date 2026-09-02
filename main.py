import sys
import os
import argparse
from pipeline import SolarContentOrchestrator

# Force stdout to UTF-8
if sys.stdout.encoding != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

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
        print("\n🌐 실시간 트렌드 급상승 키워드를 탐색합니다...")
        topics = orchestrator.trend_agent.fetch_trending_topics(limit=args.limit)

    for i, topic in enumerate(topics, 1):
        print(f"\n==================== [작업 {i}/{len(topics)}] '{topic['keyword']}' ====================")
        result = orchestrator.run_pipeline_for_topic(topic)
        
        print("\n✨ [성공] 파이프라인 처리가 완료되었습니다!")
        print(f"📄 블로그 포스팅 파일: {result['saved_files']['blog_file']}")
        print(f"📱 SNS/영상 대본 파일: {result['saved_files']['sns_file']}")
        print(f"📊 메타데이터 파일:    {result['saved_files']['meta_file']}")

    print("\n🎉 모든 작업이 성공적으로 종료되었습니다.")

if __name__ == "__main__":
    main()