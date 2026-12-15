


import requests
import json
from typing import List


class NicheDiscoveryAgent:
    """AI-powered YouTube niche discovery agent."""

    def __init__(self):
        self.model = "qwen2.5:7b"
        self.ollama_url = "http://localhost:11434/api/generate"

    def discover_niches(self, language="Hinglish", count=10):
        prompt = f"""
You are TubePilot AI, an expert YouTube market research agent.

Find {count} promising YouTube niches for a new creator.

Target languages: Hindi and English.
Video formats: YouTube Shorts and Long Videos.

Evaluate each niche using:
1. Audience demand
2. Competition
3. Monetization potential
4. Content opportunities
5. Long-term growth potential

Return ONLY valid JSON in this format:
{{
  "niches": [
    {{
      "name": "Niche name",
      "audience": "Target audience",
      "demand": 85,
      "competition": 50,
      "monetization": 90,
      "content_potential": 95,
      "reason": "Why this niche is promising",
      "video_ideas": ["Idea 1", "Idea 2"]
    }}
  ]
}}

Use scores from 0 to 100.
Be realistic. Do not invent live statistics.
Language: {language}
"""

        response = requests.post(
            self.ollama_url,
            json={
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "format": "json"
            },
            timeout=300
        )

        response.raise_for_status()
        result = json.loads(response.json()["response"])

        return {
            "status": "completed",
            "model": self.model,
            "niches": result.get("niches", [])
        }

    def analyze_niche(self, niche, demand, competition,
                      monetization, content_potential):

        scores = {
            "demand": demand,
            "competition": 100 - competition,
            "monetization": monetization,
            "content_potential": content_potential,
        }

        for key, value in scores.items():
            if not isinstance(value, int) or not 0 <= value <= 100:
                raise ValueError(f"{key} must be between 0 and 100")

        weights = {
            "demand": 0.30,
            "competition": 0.20,
            "monetization": 0.25,
            "content_potential": 0.25,
        }

        score = sum(scores[k] * weights[k] for k in weights)

        return {
            "niche": niche,
            "score": round(score, 2),
            "rating": (
                "Excellent" if score >= 80
                else "Good" if score >= 65
                else "Average" if score >= 50
                else "Low Potential"
            ),
            "breakdown": scores,
            "note": "Heuristic score, not live market research."
        }

    def compare_niches(self, niches: List[dict]):
        results = [
            self.analyze_niche(**niche)
            for niche in niches
        ]
        return sorted(
            results,
            key=lambda item: item["score"],
            reverse=True
        )

    def rank_discovered_niches(self, count=10, language="Hinglish"):
        result = self.discover_niches(language, count)
        niches = result["niches"]

        for niche in niches:
            demand = niche["demand"]
            competition = niche["competition"]
            monetization = niche["monetization"]
            content = niche["content_potential"]

            for key, value in {
                "demand": demand,
                "competition": competition,
                "monetization": monetization,
                "content_potential": content
            }.items():
                if not isinstance(value, int) or not 0 <= value <= 100:
                    raise ValueError(f"Invalid {key} score for {niche.get('name')}")

            niche["score"] = round(
                demand * 0.30
                + (100 - competition) * 0.20
                + monetization * 0.25
                + content * 0.25,
                2
            )

        niches.sort(key=lambda x: x["score"], reverse=True)

        return {
            "status": "completed",
            "model": self.model,
            "best_niche": niches[0] if niches else None,
            "ranked_niches": niches,
            "note": "AI-generated estimates, not verified live market data."
        }
