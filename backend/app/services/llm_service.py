"""
LLM service for generating tilt analysis with Claude
"""

import os
from anthropic import Anthropic
from app.models.schemas import TiltAnalysis, GameMetrics
from typing import List, Dict
import json


class LLMService:
    """Service for AI-powered tilt analysis"""

    def __init__(self):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        self.client = Anthropic(api_key=api_key)

    def analyze_tilt(self, games: List[GameMetrics], aggregate: Dict) -> TiltAnalysis:
        """Generate tilt analysis using Claude with structured output"""

        # Build context for LLM
        games_summary = "\n".join(
            [
                f"Game {i+1}: {g.champion} - {g.kills}/{g.deaths}/{g.assists} "
                f"({'WIN' if g.win else 'LOSS'}), Gold diff @15: {g.gold_diff_15:+.0f}, "
                f"Deaths before 15min: {g.deaths_before_15}"
                for i, g in enumerate(games)
            ]
        )

        prompt = f"""You are analyzing a League of Legends player's recent ranked games to determine if they're tilting (mental boom).

            GAME HISTORY (most recent {len(games)} games):
            {games_summary}

            AGGREGATE STATS:
            - Total deaths: {aggregate['total_deaths']}
            - Avg deaths/game: {aggregate['avg_deaths_per_game']}
            - Win rate: {aggregate['win_rate']}%
            - Avg gold diff @15min: {aggregate['avg_gold_diff_15']:+.0f}
            - Avg early deaths: {aggregate['avg_deaths_before_15']}
            - Performance drop: {aggregate['performance_drop_pct']}%

            Analyze this player's mental boom level. Your response MUST be valid JSON matching this exact structure:
            {{
            "roast": "A funny, sarcastic roast of their performance (1-2 sentences, League player humor)",
            "analysis": "Detailed breakdown of tilt indicators and performance issues (2-3 sentences)",
            "advice": ["Actionable tip 1", "Actionable tip 2", "Actionable tip 3"],
            "boom_score": 7.5,
            "boom_moment": "Game 3 - when they went 2/11/3 on Yasuo"
            }}

            BOOM SCORE GUIDE:
            - 0-3: Playing normally, no tilt detected
            - 4-6: Minor tilt, performance slightly affected
            - 7-8: Significant tilt, clear performance degradation
            - 9-10: Full mental boom, completely tilted

            Be brutally honest but funny. Use League culture/memes. Return ONLY valid JSON, no other text."""

        # Call Claude with structured output
        response = self.client.messages.create(
            model="claude-haiku-4-5-20251001",  # Haiku 4.5 for speed + cost
            max_tokens=1000,
            messages=[{"role": "user", "content": prompt}],
        )

        # Parse JSON response
        content = response.content[0].text

        # Strip markdown code blocks if present (Claude sometimes adds ```json...```)
        if content.startswith("```"):
            # Remove opening ```json and closing ```
            content = content.strip()
            if content.startswith("```json"):
                content = content[7:]  # Remove ```json
            elif content.startswith("```"):
                content = content[3:]  # Remove ```
            if content.endswith("```"):
                content = content[:-3]  # Remove closing ```
            content = content.strip()

        analysis_data = json.loads(content)

        return TiltAnalysis(**analysis_data)
