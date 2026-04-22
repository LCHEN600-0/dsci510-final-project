import os
import time

import requests
from dotenv import load_dotenv

from src.config import ENV_PATH


def load_api_key() -> str:
    load_dotenv(dotenv_path=ENV_PATH)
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
    api_key = load_api_key()
    url = f"https://{region}.api.riotgames.com/lol/match/v5/matches/by-puuid/{puuid}/ids"

    headers = {"X-Riot-Token": api_key}
    params = {
        "start": start,
        "count": count
    }

    response = requests.get(url, headers=headers, params=params, timeout=10)

    if response.status_code == 429:
        wait_time = int(response.headers.get("Retry-After", "5"))
        time.sleep(wait_time)
        response = requests.get(url, headers=headers, params=params, timeout=10)

    if response.status_code == 404:
        return []

    if response.status_code != 200:
        print("failed to get match ids")
        return []

    return response.json()


def get_match_detail(match_id: str, region: str = "americas") -> dict:
    api_key = load_api_key()
    url = f"https://{region}.api.riotgames.com/lol/match/v5/matches/{match_id}"

    headers = {"X-Riot-Token": api_key}

    response = requests.get(url, headers=headers, timeout=10)

    if response.status_code == 429:
        wait_time = int(response.headers.get("Retry-After", "5"))
        time.sleep(wait_time)
        response = requests.get(url, headers=headers, timeout=10)

    if response.status_code == 404:
        return {}

    if response.status_code != 200:
        print("failed to get match detail")
        return {}

    return response.json()


def get_match_timeline(match_id: str, region: str = "americas") -> dict:
    api_key = load_api_key()
    url = f"https://{region}.api.riotgames.com/lol/match/v5/matches/{match_id}/timeline"

    headers = {"X-Riot-Token": api_key}

    response = requests.get(url, headers=headers, timeout=10)

    if response.status_code == 429:
        wait_time = int(response.headers.get("Retry-After", "5"))
        time.sleep(wait_time)
        response = requests.get(url, headers=headers, timeout=10)

    if response.status_code == 404:
        return {}

    if response.status_code != 200:
        print("failed to get timeline")
        return {}

    return response.json()


def get_ranked_entries_by_puuid(puuid: str, region: str = "na1") -> list:
    api_key = load_api_key()
    url = f"https://{region}.api.riotgames.com/lol/league/v4/entries/by-puuid/{puuid}"

    headers = {"X-Riot-Token": api_key}

    response = requests.get(url, headers=headers, timeout=10)

    if response.status_code == 429:
        wait_time = int(response.headers.get("Retry-After", "5"))
        time.sleep(wait_time)
        response = requests.get(url, headers=headers, timeout=10)

    if response.status_code == 404:
        return []

    if response.status_code != 200:
        print("failed to get ranked entries")
        return []

    return response.json()


def get_league_entries_by_tier_division(
    queue: str,
    tier: str,
    division: str,
    region: str = "na1",
    page: int = 1
) -> list:
    api_key = load_api_key()
    url = f"https://{region}.api.riotgames.com/lol/league-exp/v4/entries/{queue}/{tier}/{division}"

    headers = {"X-Riot-Token": api_key}
    params = {"page": page}

    response = requests.get(url, headers=headers, params=params, timeout=10)

    if response.status_code == 429:
        wait_time = int(response.headers.get("Retry-After", "5"))
        time.sleep(wait_time)
        response = requests.get(url, headers=headers, params=params, timeout=10)

    if response.status_code == 404:
        return []

    if response.status_code != 200:
        print("failed to get league entries")
        return []

    return response.json()


def get_challenger_league(queue: str = "RANKED_SOLO_5x5", region: str = "na1") -> list:
    api_key = load_api_key()
    url = f"https://{region}.api.riotgames.com/lol/league/v4/challengerleagues/by-queue/{queue}"

    headers = {"X-Riot-Token": api_key}

    response = requests.get(url, headers=headers, timeout=10)

    if response.status_code == 429:
        wait_time = int(response.headers.get("Retry-After", "5"))
        time.sleep(wait_time)
        response = requests.get(url, headers=headers, timeout=10)

    if response.status_code == 404:
        return []

    if response.status_code != 200:
        print("failed to get challenger data")
        return []

    return response.json().get("entries", [])


def get_grandmaster_league(queue: str = "RANKED_SOLO_5x5", region: str = "na1") -> list:
    api_key = load_api_key()
    url = f"https://{region}.api.riotgames.com/lol/league/v4/grandmasterleagues/by-queue/{queue}"

    headers = {"X-Riot-Token": api_key}

    response = requests.get(url, headers=headers, timeout=10)

    if response.status_code == 429:
        wait_time = int(response.headers.get("Retry-After", "5"))
        time.sleep(wait_time)
        response = requests.get(url, headers=headers, timeout=10)

    if response.status_code == 404:
        return []

    if response.status_code != 200:
        print("failed to get grandmaster data")
        return []

    return response.json().get("entries", [])