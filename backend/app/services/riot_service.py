"""
Riot API service for fetching League of Legends match data
"""

import os
from typing import List, Optional
from riotwatcher import LolWatcher
from tenacity import retry, stop_after_attempt, wait_exponential
import redis
import json
import httpx

# Initialize Riot API client
riot_api_key = os.getenv("RIOT_API_KEY")
lol_watcher = LolWatcher(riot_api_key)

# Redis client for caching
redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
redis_client = redis.from_url(redis_url, decode_responses=True)

# HTTP client for Account API (not yet in riotwatcher)
http_client = httpx.Client(headers={"X-Riot-Token": riot_api_key})


class RiotService:
    """Service for interacting with Riot API"""

    def __init__(self, region: str = "na1"):
        self.region = region
        self.watcher = lol_watcher

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
    def get_summoner_by_name(self, summoner_name: str):
        """
        Get summoner data by Riot ID (gameName#tagLine)
        If no tagLine provided, defaults to region-based tag
        """
        cache_key = f"summoner:{self.region}:{summoner_name.lower()}"

        # Check cache first
        cached = redis_client.get(cache_key)
        if cached:
            return json.loads(cached)

        # Parse Riot ID (gameName#tagLine)
        if "#" in summoner_name:
            game_name, tag_line = summoner_name.split("#", 1)
        else:
            # Default tagLine based on region (common convention)
            game_name = summoner_name
            tag_line = self._get_default_tagline()

        # Step 1: Get account info (PUUID) from Account-V1 API
        routing_region = self._convert_region_to_routing(self.region)
        account_url = f"https://{routing_region}.api.riotgames.com/riot/account/v1/accounts/by-riot-id/{game_name}/{tag_line}"

        response = http_client.get(account_url)
        response.raise_for_status()
        account_data = response.json()
        puuid = account_data["puuid"]

        # Step 2: Get summoner info using PUUID
        summoner = self.watcher.summoner.by_puuid(self.region, puuid)

        # Add Riot ID info for reference
        summoner["gameName"] = account_data["gameName"]
        summoner["tagLine"] = account_data["tagLine"]

        # Cache for 1 hour
        redis_client.setex(cache_key, 3600, json.dumps(summoner))

        return summoner

    def _get_default_tagline(self) -> str:
        """Get default tagline based on region"""
        # Common default taglines by region
        tagline_map = {
            "na1": "NA1",
            "euw1": "EUW",
            "eun1": "EUNE",
            "kr": "KR",
            "br1": "BR1",
            "jp1": "JP1",
            "la1": "LAN",
            "la2": "LAS",
            "oc1": "OCE",
            "tr1": "TR",
            "ru": "RU",
        }
        return tagline_map.get(self.region, "NA1")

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
