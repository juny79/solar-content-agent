import os
import re
import json
from datetime import datetime
from typing import Dict, Any

class MarkdownPublisher:
    def __init__(self, output_dir: str = "output"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def _sanitize_filename(self, title: str) -> str:
        clean = re.sub(r'[\\/*?:"<>|]', '', title)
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
generation_status: "{'template' if blog_post.get('is_fallback') else 'ai'}"
---

"""
        with open(blog_filepath, "w", encoding="utf-8") as f:
            f.write(frontmatter + blog_post.get("content_markdown", ""))

        sns_filename = f"sns_video_{timestamp}_{slug}.md"
        sns_filepath = os.path.join(self.output_dir, sns_filename)
        
        sns_md = f"""# 📱 멀티채널(SNS / 숏폼 영상) 배포 패키지
**원문 포스팅**: {blog_post.get('title', '')}
**생성 방식**: {'템플릿 (발행 금지)' if multi_channel.get('is_fallback') else 'AI 생성'}

---

## 1. 🧵 Threads & X (Twitter) 스레드 포스팅
"""
        for idx, tweet in enumerate(multi_channel.get("threads_x_thread", []), 1):
            sns_md += f"\n**[Tweet/Post {idx}]**\n{tweet}\n"

        sns_md += "\n---\n\n## 2. 🖼️ Instagram 카드뉴스 기획 (5~6장)\n"
        for card in multi_channel.get("instagram_card_news", []):
            sns_md += f"\n### 📌 Slide {card.get('slide', '')}: {card.get('headline', '')}\n"
            sns_md += f"- **본문 문구**: {card.get('body', '')}\n"
            sns_md += f"- **비주얼 연출 프롬프트**: `{card.get('visual_prompt', '')}`\n"

        sns_md += "\n---\n\n## 3. 🎬 YouTube Shorts / TikTok 영상 스크립트 (30~45초)\n"
        for scene in multi_channel.get("shortform_video_script", []):
            sns_md += f"\n### ⏱️ {scene.get('time_sec', '')}\n"
            sns_md += f"- **화면 연출 (Visual)**: {scene.get('visual', '')}\n"
            sns_md += f"- **나레이션 (Audio)**: {scene.get('narration', '')}\n"
            sns_md += f"- **자막 강조 (Subtitle)**: **{scene.get('subtitle', '')}**\n"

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
