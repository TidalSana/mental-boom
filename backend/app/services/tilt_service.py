"""
Tilt analysis service - calculates metrics from match data
"""

from typing import List, Dict
from app.models.schemas import GameMetrics


class TiltService:
    """Service for calculating tilt metrics"""

    @staticmethod
    def calculate_game_metrics(match_data: dict, puuid: str) -> GameMetrics:
        """Extract metrics from a single match"""

        # Find participant data for this player
        participant = None
        for p in match_data["info"]["participants"]:
            if p["puuid"] == puuid:
                participant = p
                break

        if not participant:
            raise ValueError("Player not found in match")

        # Extract timeline data for gold at 15min
        gold_at_15 = participant.get("challenges", {}).get("goldPerMinute", 0) * 15

        # Calculate deaths before 15min (approximate based on death rate)
        game_duration_min = match_data["info"]["gameDuration"] / 60
        deaths_before_15 = int(participant["deaths"] * (15 / game_duration_min)) if game_duration_min > 15 else participant["deaths"]

        # Get opponent laner gold (rough estimate - same position)
        enemy_gold_at_15 = 7500  # Average gold at 15min, will improve with timeline API

        return GameMetrics(
            match_id=match_data["metadata"]["matchId"],
            champion=participant["championName"],
            kills=participant["kills"],
            deaths=participant["deaths"],
            assists=participant["assists"],
            gold_at_15=int(gold_at_15),
            enemy_gold_at_15=enemy_gold_at_15,
            gold_diff_15=int(gold_at_15 - enemy_gold_at_15),
            deaths_before_15=deaths_before_15,
            game_duration=match_data["info"]["gameDuration"],
            win=participant["win"]
        )

    @staticmethod
    def calculate_aggregate_stats(games: List[GameMetrics]) -> Dict:
        """Calculate aggregate statistics across games"""
        if not games:
            return {}

        total_deaths = sum(g.deaths for g in games)
        total_games = len(games)
        wins = sum(1 for g in games if g.win)

        # Detect performance degradation (tilt indicator)
        performance_trend = []
        for i, game in enumerate(games):
            kda = (game.kills + game.assists) / max(game.deaths, 1)
            performance_trend.append(kda)

        # Check if performance drops significantly
        if len(performance_trend) >= 3:
            early_avg = sum(performance_trend[:2]) / 2
            late_avg = sum(performance_trend[2:]) / len(performance_trend[2:])
            performance_drop_pct = ((early_avg - late_avg) / early_avg * 100) if early_avg > 0 else 0
        else:
            performance_drop_pct = 0

        return {
            "total_games": total_games,
            "total_deaths": total_deaths,
            "avg_deaths_per_game": round(total_deaths / total_games, 1),
            "win_rate": round(wins / total_games * 100, 1),
            "avg_gold_diff_15": round(sum(g.gold_diff_15 for g in games) / total_games, 0),
            "avg_deaths_before_15": round(sum(g.deaths_before_15 for g in games) / total_games, 1),
            "performance_drop_pct": round(performance_drop_pct, 1),
            "worst_game_index": min(range(len(games)), key=lambda i: (games[i].kills + games[i].assists) / max(games[i].deaths, 1)),
        }
