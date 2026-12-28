import os
import requests
from typing import Dict, Any, Optional

class WordPressPublisher:
    """워드프레스 REST API를 통한 자동 발행 Publisher"""
    
    def __init__(self, wp_url: Optional[str] = None, wp_user: Optional[str] = None, wp_app_pass: Optional[str] = None):
        self.wp_url = wp_url or os.getenv("WP_URL")
        self.wp_user = wp_user or os.getenv("WP_USER")
        self.wp_app_pass = wp_app_pass or os.getenv("WP_APP_PASS")

    def publish_post(self, blog_post: Dict[str, Any], status: str = "draft") -> Dict[str, Any]:
        """워드프레스에 포스팅 생성 (기본값: draft 임시저장)"""
        if blog_post.get("is_fallback"):
            return {"status": "skipped", "message": "Solar API로 생성한 글이 아니라 템플릿 글이므로 발행하지 않습니다."}

        if not (self.wp_url and self.wp_user and self.wp_app_pass):
            return {"status": "skipped", "message": "워드프레스 설정 정보(WP_URL, WP_USER, WP_APP_PASS)가 없습니다."}

        endpoint = f"{self.wp_url.rstrip('/')}/wp-json/wp/v2/posts"
        headers = {
            "Content-Type": "application/json"
        }
        
        data = {
            "title": blog_post.get("title", ""),
            "content": blog_post.get("content_markdown", ""),
            "status": status
        }
        
        try:
            res = requests.post(
                endpoint,
                json=data,
                auth=(self.wp_user, self.wp_app_pass),
                headers=headers,
                timeout=15
            )
            if res.status_code in [200, 201]:
                res_data = res.json()
                return {"status": "success", "post_id": res_data.get("id"), "link": res_data.get("link")}
            else:
                return {"status": "error", "code": res.status_code, "detail": res.text}
        except Exception as e:
            return {"status": "error", "message": str(e)}