import json
import os
import pandas as pd

from src.config import (
    DATA_DIR,
    CHAMPION_DATA_PATH,
    PROCESSED_DATA_PATH,
    HIGH_ELO_MATCH_DETAILS_PATH,
    MID_ELO_MATCH_DETAILS_PATH,
    LOW_ELO_MATCH_DETAILS_PATH
)


def load_json(filepath: str):
    with open(filepath, "r", encoding="utf-8") as file:
        return json.load(file)


def calculate_kda(kills: int, deaths: int, assists: int) -> float:
    if deaths == 0:
        return float(kills + assists)
    return (kills + assists) / deaths


def process_match_details(match_details: list, sample_group: str) -> pd.DataFrame:
    rows = []

    for match in match_details:
        info = match["info"]
        match_id = match["metadata"]["matchId"]

        for player in info["participants"]:
            row = {
                "sample_group": sample_group,
                "match_id": match_id,
                "game_version": info.get("gameVersion"),
                "queue_id": info.get("queueId"),
                "game_duration": info.get("gameDuration"),
                "puuid": player.get("puuid"),
                "champion_name": player.get("championName"),
                "team_position": player.get("teamPosition"),
                "win": player.get("win"),
                "kills": player.get("kills"),
                "deaths": player.get("deaths"),
                "assists": player.get("assists"),
                "gold_earned": player.get("goldEarned"),
                "gold_spent": player.get("goldSpent"),
                "vision_score": player.get("visionScore"),
                "wards_placed": player.get("wardsPlaced"),
                "wards_killed": player.get("wardsKilled"),
                "total_minions_killed": player.get("totalMinionsKilled"),
                "neutral_minions_killed": player.get("neutralMinionsKilled"),
                "total_damage_dealt_to_champions": player.get("totalDamageDealtToChampions"),
                "total_damage_taken": player.get("totalDamageTaken"),
                "time_played": player.get("timePlayed"),
                "champ_level": player.get("champLevel")
            }
            rows.append(row)

    df = pd.DataFrame(rows)

    df["kda"] = [
        calculate_kda(kills, deaths, assists)
        for kills, deaths, assists in zip(df["kills"], df["deaths"], df["assists"])
    ]

    return df


def build_base_match_dataset() -> pd.DataFrame:
    high_match_details = load_json(HIGH_ELO_MATCH_DETAILS_PATH)
    mid_match_details = load_json(MID_ELO_MATCH_DETAILS_PATH)
    low_match_details = load_json(LOW_ELO_MATCH_DETAILS_PATH)

    high_df = process_match_details(high_match_details, "high_elo")
    mid_df = process_match_details(mid_match_details, "mid_elo")
    low_df = process_match_details(low_match_details, "low_elo")

    return pd.concat([high_df, mid_df, low_df], ignore_index=True)


def process_champion_data() -> pd.DataFrame:
    champion_json = load_json(CHAMPION_DATA_PATH)
    champion_dict = champion_json["data"]

    rows = []

    for champion_name, champion_info in champion_dict.items():
        tags = champion_info.get("tags", [])
        info = champion_info.get("info", {})
        stats = champion_info.get("stats", {})

        row = {
            "champion_name": champion_name,
            "champion_title": champion_info.get("title"),
            "champion_tags": ",".join(tags),
            "champion_difficulty": info.get("difficulty"),
            "champion_attack": info.get("attack"),
            "champion_defense": info.get("defense"),
            "champion_magic": info.get("magic"),
            "champion_hp": stats.get("hp"),
            "champion_movespeed": stats.get("movespeed"),
            "champion_armor": stats.get("armor"),
            "champion_attackdamage": stats.get("attackdamage"),
            "champion_attackrange": stats.get("attackrange")
        }
        rows.append(row)

    return pd.DataFrame(rows)


def build_processed_dataset() -> pd.DataFrame:
    match_df = build_base_match_dataset()
    champion_df = process_champion_data()
    return match_df.merge(champion_df, on="champion_name", how="left")


def save_processed_dataset() -> pd.DataFrame:
    os.makedirs(DATA_DIR, exist_ok=True)

    df = build_processed_dataset()
    df.to_csv(PROCESSED_DATA_PATH, index=False)

    print("data saved")
    print("shape:", df.shape)
    print("matches:", df["match_id"].nunique())

    return df


if __name__ == "__main__":
    save_processed_dataset()