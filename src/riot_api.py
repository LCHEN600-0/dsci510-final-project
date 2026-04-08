import os
import requests
from dotenv import load_dotenv


def load_api_key() -> str:
    """
    Load Riot API key from the .env file.
    """
    load_dotenv(dotenv_path=".env")
    api_key = os.getenv("RIOT_API_KEY")

    if not api_key:
        raise ValueError("RIOT_API_KEY was not found in the .env file.")

    return api_key


def get_match_ids_by_puuid(
    puuid: str,
    region: str = "americas",
    start: int = 0,
    count: int = 5
) -> list:
    """
    Get match IDs by a player's PUUID.
    """
    api_key = load_api_key()
    url = f"https://{region}.api.riotgames.com/lol/match/v5/matches/by-puuid/{puuid}/ids"

    headers = {
        "X-Riot-Token": api_key
    }

    params = {
        "start": start,
        "count": count
    }

    response = requests.get(url, headers=headers, params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def get_match_detail(match_id: str, region: str = "americas") -> dict:
    """
    Get match detail by match ID.
    """
    api_key = load_api_key()
    url = f"https://{region}.api.riotgames.com/lol/match/v5/matches/{match_id}"

    headers = {
        "X-Riot-Token": api_key
    }

    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()
    return response.json()


def get_match_timeline(match_id: str, region: str = "americas") -> dict:
    """
    Get match timeline by match ID.
    """
    api_key = load_api_key()
    url = f"https://{region}.api.riotgames.com/lol/match/v5/matches/{match_id}/timeline"

    headers = {
        "X-Riot-Token": api_key
    }

    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()
    return response.json()