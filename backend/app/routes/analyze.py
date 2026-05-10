"""
API routes for tilt analysis
"""

from fastapi import APIRouter, HTTPException
from app.models.schemas import AnalyzeRequest, AnalyzeResponse
from app.services.riot_service import RiotService
from app.services.tilt_service import TiltService
from app.services.llm_service import LLMService

router = APIRouter()


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_tilt(request: AnalyzeRequest):
    """
    Analyze a summoner's recent games for tilt/mental boom

    Returns:
    - Game-by-game metrics
    - AI-generated roast and analysis
    - Boom score (0-10)
    - Actionable advice
    """
    try:
        # Initialize services
        riot_service = RiotService(region=request.region)
        tilt_service = TiltService()
        llm_service = LLMService()

        # 1. Get summoner data
        summoner = riot_service.get_summoner_by_name(request.summoner_name)
        puuid = summoner["puuid"]

        # 2. Get match history
        match_ids = riot_service.get_match_history(puuid, count=request.game_count)

        if not match_ids:
            raise HTTPException(status_code=404, detail="No ranked games found")

        # 3. Fetch match details and calculate metrics
        games = []
        for match_id in match_ids:
            match_data = riot_service.get_match(match_id)
            game_metrics = tilt_service.calculate_game_metrics(match_data, puuid)
            games.append(game_metrics)

        # 4. Calculate aggregate stats
        aggregate_stats = tilt_service.calculate_aggregate_stats(games)

        # 5. Generate AI analysis
        analysis = llm_service.analyze_tilt(games, aggregate_stats)

        return AnalyzeResponse(
            summoner_name=f"{summoner['gameName']}#{summoner['tagLine']}",
            region=request.region,
            games=games,
            analysis=analysis,
            aggregate_stats=aggregate_stats
        )

    except Exception as e:
        # Log error (would use proper logging in production)
        import traceback
        print(f"Error analyzing tilt: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
