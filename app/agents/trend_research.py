

import os
import re
import requests
from collections import Counter
from datetime import datetime, timezone


class TrendResearchAgent:
    """TubePilot real YouTube trend research agent."""

    def __init__(self):
        self.api_key = os.getenv("YOUTUBE_API_KEY")
        self.api_url = "https://www.googleapis.com/youtube/v3/videos"

    def research_trends(
        self,
        region_code="IN",
        max_results=25,
        category_id=None
    ):
        if not self.api_key:
            raise ValueError(
                "YOUTUBE_API_KEY environment variable is missing."
            )

        if not 1 <= max_results <= 50:
            raise ValueError("max_results must be between 1 and 50.")

        if not re.fullmatch(r"[A-Z]{2}", region_code.upper()):
            raise ValueError("Invalid region code. Example: IN")

        params = {
            "part": "snippet,statistics,contentDetails",
            "chart": "mostPopular",
            "regionCode": region_code.upper(),
            "maxResults": max_results,
            "key": self.api_key
        }

        if category_id:
            params["videoCategoryId"] = str(category_id)

        try:
            response = requests.get(
                self.api_url,
                params=params,
                timeout=30
            )
            response.raise_for_status()
            data = response.json()

        except requests.RequestException as exc:
            raise RuntimeError(
                f"YouTube API request failed: {exc}"
            ) from exc

        videos = []
        keywords = Counter()

        stopwords = {
            "the", "and", "for", "with", "this", "that",
            "you", "your", "how", "are", "was", "from",
            "hai", "ka", "ki", "ke", "mein", "aur",
            "to", "of", "in", "on", "is", "a", "an",
            "official", "video", "trailer", "shorts"
        }

        for item in data.get("items", []):
            snippet = item.get("snippet", {})
            stats = item.get("statistics", {})

            views = int(stats.get("viewCount", 0))
            likes = int(stats.get("likeCount", 0))
            comments = int(stats.get("commentCount", 0))

            engagement = (
                round((likes + comments) / views * 100, 2)
                if views else 0
            )

            title = snippet.get("title", "")

            words = re.findall(
                r"[a-zA-Z]{3,}",
                title.lower()
            )

            keywords.update(
                word for word in words
                if word not in stopwords
            )

            videos.append({
                "video_id": item.get("id"),
                "title": title,
                "channel": snippet.get("channelTitle"),
                "category_id": snippet.get("categoryId"),
                "published_at": snippet.get("publishedAt"),
                "views": views,
                "likes": likes,
                "comments": comments,
                "engagement_rate": engagement
            })

        videos.sort(
            key=lambda video: video["views"],
            reverse=True
        )

        return {
            "status": "completed",
            "source": "YouTube Data API v3",
            "region": region_code.upper(),
            "total_videos": len(videos),
            "researched_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "trending_keywords": [
                {
                    "keyword": word,
                    "count": count
                }
                for word, count in keywords.most_common(15)
            ],
            "trending_videos": videos
        }

