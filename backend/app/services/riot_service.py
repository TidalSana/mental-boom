"""
Riot API service for fetching League of Legends match data
"""

import os
from typing import List, Optional
from riotwatcher import LolWatcher
from tenacity import retry, stop_after_attempt, wait_exponential
import redis
import json

# Initialize Riot API client
riot_api_key = os.getenv("RIOT_API_KEY")
lol_watcher = LolWatcher(riot_api_key)

# Redis client for caching
redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
redis_client = redis.from_url(redis_url, decode_responses=True)


class RiotService:
    """Service for interacting with Riot API"""

    def __init__(self, region: str = "na1"):
        self.region = region
        self.watcher = lol_watcher

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
    def get_summoner_by_name(self, summoner_name: str):
        """Get summoner data by name with caching"""
        cache_key = f"summoner:{self.region}:{summoner_name.lower()}"

        # Check cache first
        cached = redis_client.get(cache_key)
        if cached:
            return json.loads(cached)

        # Fetch from API
        summoner = self.watcher.summoner.by_name(self.region, summoner_name)

        # Cache for 1 hour
        redis_client.setex(cache_key, 3600, json.dumps(summoner))

        return summoner

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
    def get_match_history(self, puuid: str, count: int = 5) -> List[str]:
        """Get recent ranked match IDs"""
        cache_key = f"matches:{self.region}:{puuid}:{count}"

        # Check cache
        cached = redis_client.get(cache_key)
        if cached:
            return json.loads(cached)

        # Fetch from API (ranked solo queue only)
        match_ids = self.watcher.match.matchlist_by_puuid(
            region=self._convert_region_to_routing(self.region),
            puuid=puuid,
            count=count,
            queue=420  # Ranked Solo/Duo
        )

        # Cache for 10 minutes
        redis_client.setex(cache_key, 600, json.dumps(match_ids))

        return match_ids

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
    def get_match(self, match_id: str):
        """Get match details with caching"""
        cache_key = f"match:{match_id}"

        # Check cache
        cached = redis_client.get(cache_key)
        if cached:
            return json.loads(cached)

        # Fetch from API
        match = self.watcher.match.by_id(
            region=self._convert_region_to_routing(self.region),
            match_id=match_id
        )

        # Cache for 24 hours (matches don't change)
        redis_client.setex(cache_key, 86400, json.dumps(match))

        return match

    def _convert_region_to_routing(self, region: str) -> str:
        """Convert platform region to routing value"""
        routing_map = {
            "na1": "americas",
            "br1": "americas",
            "la1": "americas",
            "la2": "americas",
            "euw1": "europe",
            "eun1": "europe",
            "tr1": "europe",
            "ru": "europe",
            "kr": "asia",
            "jp1": "asia",
            "oc1": "sea",
        }
        return routing_map.get(region, "americas")
