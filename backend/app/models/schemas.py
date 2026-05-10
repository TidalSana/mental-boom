"""
Pydantic models for request/response validation
"""

from pydantic import BaseModel, Field
from typing import List, Optional


class AnalyzeRequest(BaseModel):
    """Request to analyze summoner's tilt"""
    summoner_name: str = Field(..., min_length=1, max_length=50)
    region: str = Field(default="na1", pattern="^(na1|euw1|eun1|kr|br1|jp1|la1|la2|oc1|tr1|ru)$")
    game_count: int = Field(default=5, ge=1, le=10)


class GameMetrics(BaseModel):
    """Metrics for a single game"""
    match_id: str
    champion: str
    kills: int
    deaths: int
    assists: int
    gold_at_15: int
    enemy_gold_at_15: int
    gold_diff_15: int
    deaths_before_15: int
    game_duration: int
    win: bool


class TiltAnalysis(BaseModel):
    """LLM-generated tilt analysis"""
    roast: str = Field(..., description="Funny/sarcastic roast of performance")
    analysis: str = Field(..., description="Detailed analysis of what went wrong")
    advice: List[str] = Field(..., description="Actionable tips to improve")
    boom_score: float = Field(..., ge=0, le=10, description="Mental boom score (0-10)")
    boom_moment: Optional[str] = Field(None, description="When the mental boom happened")


class AnalyzeResponse(BaseModel):
    """Complete analysis response"""
    summoner_name: str
    region: str
    games: List[GameMetrics]
    analysis: TiltAnalysis
    aggregate_stats: dict
