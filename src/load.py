import json
import os

import requests

from src.riot_api import (
    get_match_ids_by_puuid,
    get_match_detail,
    get_match_timeline,
    get_league_entries_by_tier_division,
    get_challenger_league,
    get_grandmaster_league
)
from src.config import DATA_DIR, CHAMPION_DATA_PATH


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def save_json(data, filepath: str) -> None:
    with open(filepath, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def load_json(filepath: str):
    with open(filepath, "r", encoding="utf-8") as file:
        return json.load(file)


def load_champion_data(version: str = "16.8.1") -> dict:
    url = f"https://ddragon.leagueoflegends.com/cdn/{version}/data/en_US/champion.json"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.json()


def collect_data_for_multiple_puuids(
    puuids: list,
    match_count: int = 10,
    output_dir: str = DATA_DIR
) -> None:
    ensure_dir(output_dir)

    match_ids_path = os.path.join(output_dir, "match_ids.json")
    match_details_path = os.path.join(output_dir, "match_details.json")
    match_timelines_path = os.path.join(output_dir, "match_timelines.json")

    if os.path.exists(match_ids_path):
        existing_match_ids = set(load_json(match_ids_path))
    else:
        existing_match_ids = set()

    if os.path.exists(match_details_path):
        existing_match_details = load_json(match_details_path)
    else:
        existing_match_details = []

    if os.path.exists(match_timelines_path):
        existing_match_timelines = load_json(match_timelines_path)
    else:
        existing_match_timelines = []

    all_match_ids = set(existing_match_ids)
    all_match_details = list(existing_match_details)
    all_match_timelines = list(existing_match_timelines)

    for puuid in puuids:
        print(f"collecting matches for player: {puuid[:12]}...")

        try:
            match_ids = get_match_ids_by_puuid(puuid, count=match_count)
        except Exception:
            print("failed to get match ids")
            continue

        for match_id in match_ids:
            if match_id in all_match_ids:
                continue

            try:
                detail = get_match_detail(match_id)
                if not detail:
                    continue

                queue_id = detail["info"].get("queueId")

                if queue_id == 420: #from Riot guides queue IDs https://static.developer.riotgames.com/docs/lol/queues.json
                    timeline = get_match_timeline(match_id)
                    if not timeline:
                        continue

                    all_match_ids.add(match_id)
                    all_match_details.append(detail)
                    all_match_timelines.append(timeline)
            except Exception:
                print(f"failed to load match {match_id}")
                continue

    save_json(sorted(list(all_match_ids)), match_ids_path)
    save_json(all_match_details, match_details_path)
    save_json(all_match_timelines, match_timelines_path)

    champion_data = load_champion_data(version="16.8.1")
    save_json(champion_data, CHAMPION_DATA_PATH)

    print("data saved")
    print("number of matches:", len(all_match_ids))


def get_player_pool_from_tier_list(
    queue: str,
    tier_list: list,
    division_list: list,
    player_limit_per_tier: int = 8,
    page: int = 1
) -> list:
    puuids = []
    seen = set()

    for tier in tier_list:
        tier_count = 0

        for division in division_list:
            entries = get_league_entries_by_tier_division(
                queue=queue,
                tier=tier,
                division=division,
                region="na1",
                page=page
            )

            for entry in entries:
                puuid = entry.get("puuid")
                if puuid and puuid not in seen:
                    seen.add(puuid)
                    puuids.append(puuid)
                    tier_count += 1

                if tier_count >= player_limit_per_tier:
                    break

            if tier_count >= player_limit_per_tier:
                break

        print(f"collected {tier_count} players from {tier}")

    print(f"total players collected: {len(puuids)}")
    return puuids


def get_player_pool_from_high_elo(
    queue: str = "RANKED_SOLO_5x5",
    challenger_limit: int = 8,
    grandmaster_limit: int = 8
) -> list:
    puuids = []
    seen = set()

    challenger_entries = get_challenger_league(queue=queue, region="na1")
    grandmaster_entries = get_grandmaster_league(queue=queue, region="na1")

    challenger_count = 0
    for entry in challenger_entries:
        puuid = entry.get("puuid")
        if puuid and puuid not in seen:
            seen.add(puuid)
            puuids.append(puuid)
            challenger_count += 1

        if challenger_count >= challenger_limit:
            break

    grandmaster_count = 0
    for entry in grandmaster_entries:
        puuid = entry.get("puuid")
        if puuid and puuid not in seen:
            seen.add(puuid)
            puuids.append(puuid)
            grandmaster_count += 1

        if grandmaster_count >= grandmaster_limit:
            break

    print(f"Collected {challenger_count} Challenger players.")
    print(f"Collected {grandmaster_count} Grandmaster players.")
    print(f"total high elo players collected: {len(puuids)}")

    return puuids


def collect_multi_tier_group_matches(
    queue: str,
    tier_list: list,
    division_list: list,
    player_limit_per_tier: int = 8,
    match_count: int = 10,
    output_dir: str = DATA_DIR,
    page: int = 1
) -> None:
    puuids = get_player_pool_from_tier_list(
        queue=queue,
        tier_list=tier_list,
        division_list=division_list,
        player_limit_per_tier=player_limit_per_tier,
        page=page
    )

    if not puuids:
        print("nothing collected")
        return

    collect_data_for_multiple_puuids(
        puuids,
        match_count=match_count,
        output_dir=output_dir
    )


def collect_high_elo_matches(
    queue: str = "RANKED_SOLO_5x5",
    challenger_limit: int = 8,
    grandmaster_limit: int = 8,
    match_count: int = 10,
    output_dir: str = DATA_DIR
) -> None:
    puuids = get_player_pool_from_high_elo(
        queue=queue,
        challenger_limit=challenger_limit,
        grandmaster_limit=grandmaster_limit
    )

    if not puuids:
        print("nothing collected")
        return

    collect_data_for_multiple_puuids(
        puuids,
        match_count=match_count,
        output_dir=output_dir
    )