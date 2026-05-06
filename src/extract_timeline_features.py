import json
import os

import pandas as pd

from src.config import DATA_DIR


HIGH_DIR = os.path.join(DATA_DIR, "high_elo")
MID_DIR = os.path.join(DATA_DIR, "mid_elo")
LOW_DIR = os.path.join(DATA_DIR, "low_elo")

TIME_POINTS = [10, 15, 20, 25, 30]


def load_json(filepath: str):
    with open(filepath, "r", encoding="utf-8") as file:
        return json.load(file)


def get_team_id_from_participant_id(participant_id: int) -> int:
    if 1 <= participant_id <= 5:
        return 100
    return 200


def get_final_win_map(match_detail: dict) -> dict[int, int]:
    win_map = {}
    for player in match_detail["info"]["participants"]:
        team_id = player["teamId"]
        win_map[team_id] = 1 if player["win"] else 0
    return win_map


def get_frame_at_or_before(frames: list[dict], target_ms: int) -> dict:
    selected_frame = frames[0]
    for frame in frames:
        if frame.get("timestamp", 0) <= target_ms:
            selected_frame = frame
        else:
            break
    return selected_frame


def init_team_feature_row(match_id: str, sample_group: str, time_point: int, team_id: int, win: int) -> dict:
    return {
        "match_id": match_id,
        "sample_group": sample_group,
        "time_point_min": time_point,
        "team_id": team_id,
        "win": win,
        "team_total_gold": 0,
        "team_total_xp": 0,
        "team_total_cs": 0,
        "team_jungle_cs": 0,
        "team_total_damage_to_champions": 0,
        "team_avg_level": 0,
        "team_kills_before_t": 0,
        "team_towers_before_t": 0,
        "team_dragons_before_t": 0,
        "team_heralds_before_t": 0,
        "team_barons_before_t": 0,
    }


def extract_frame_features(frame: dict, base_rows: dict[int, dict]) -> None:
    team_levels = {100: [], 200: []}

    participant_frames = frame.get("participantFrames", {})
    for participant_key, pdata in participant_frames.items():
        participant_id = int(participant_key)
        team_id = get_team_id_from_participant_id(participant_id)

        base_rows[team_id]["team_total_gold"] += pdata.get("totalGold", 0)
        base_rows[team_id]["team_total_xp"] += pdata.get("xp", 0)
        base_rows[team_id]["team_total_cs"] += pdata.get("minionsKilled", 0)
        base_rows[team_id]["team_jungle_cs"] += pdata.get("jungleMinionsKilled", 0)
        base_rows[team_id]["team_total_damage_to_champions"] += pdata.get(
            "damageStats", {}
        ).get("totalDamageDoneToChampions", 0)

        level = pdata.get("level", 0)
        team_levels[team_id].append(level)

    for team_id in [100, 200]:
        levels = team_levels[team_id]
        if levels:
            base_rows[team_id]["team_avg_level"] = sum(levels) / len(levels)


def extract_event_features(frames: list[dict], target_ms: int, base_rows: dict[int, dict]) -> None:
    for frame in frames:
        if frame.get("timestamp", 0) > target_ms:
            break

        for event in frame.get("events", []):
            event_type = event.get("type")
            timestamp = event.get("timestamp", 0)

            if timestamp > target_ms:
                continue

            if event_type == "CHAMPION_KILL":
                killer_id = event.get("killerId", 0)
                if killer_id and killer_id in range(1, 11):
                    team_id = get_team_id_from_participant_id(killer_id)
                    base_rows[team_id]["team_kills_before_t"] += 1

            elif event_type == "BUILDING_KILL":
                building_type = event.get("buildingType")
                team_id = event.get("teamId")

                # teamId is the team that lost the tower, so count it for the opposite team
                if building_type == "TOWER_BUILDING" and team_id in [100, 200]:
                    killer_team_id = 200 if team_id == 100 else 100
                    base_rows[killer_team_id]["team_towers_before_t"] += 1

            elif event_type == "ELITE_MONSTER_KILL":
                killer_team_id = event.get("killerTeamId")
                monster_type = event.get("monsterType")

                if killer_team_id not in [100, 200]:
                    continue

                if monster_type == "DRAGON":
                    base_rows[killer_team_id]["team_dragons_before_t"] += 1
                elif monster_type == "RIFTHERALD":
                    base_rows[killer_team_id]["team_heralds_before_t"] += 1
                elif monster_type == "BARON_NASHOR":
                    base_rows[killer_team_id]["team_barons_before_t"] += 1


def convert_to_diff_rows(team_rows: dict[int, dict]) -> list[dict]:
    blue = team_rows[100]
    red = team_rows[200]

    blue_row = {
        "match_id": blue["match_id"],
        "sample_group": blue["sample_group"],
        "time_point_min": blue["time_point_min"],
        "team_id": 100,
        "win": blue["win"],
        "gold_diff": blue["team_total_gold"] - red["team_total_gold"],
        "xp_diff": blue["team_total_xp"] - red["team_total_xp"],
        "cs_diff": blue["team_total_cs"] - red["team_total_cs"],
        "jungle_cs_diff": blue["team_jungle_cs"] - red["team_jungle_cs"],
        "damage_diff": blue["team_total_damage_to_champions"] - red["team_total_damage_to_champions"],
        "avg_level_diff": blue["team_avg_level"] - red["team_avg_level"],
        "kills_diff": blue["team_kills_before_t"] - red["team_kills_before_t"],
        "tower_diff": blue["team_towers_before_t"] - red["team_towers_before_t"],
        "dragon_diff": blue["team_dragons_before_t"] - red["team_dragons_before_t"],
        "herald_diff": blue["team_heralds_before_t"] - red["team_heralds_before_t"],
        "baron_diff": blue["team_barons_before_t"] - red["team_barons_before_t"],
    }

    red_row = {
        "match_id": red["match_id"],
        "sample_group": red["sample_group"],
        "time_point_min": red["time_point_min"],
        "team_id": 200,
        "win": red["win"],
        "gold_diff": red["team_total_gold"] - blue["team_total_gold"],
        "xp_diff": red["team_total_xp"] - blue["team_total_xp"],
        "cs_diff": red["team_total_cs"] - blue["team_total_cs"],
        "jungle_cs_diff": red["team_jungle_cs"] - blue["team_jungle_cs"],
        "damage_diff": red["team_total_damage_to_champions"] - blue["team_total_damage_to_champions"],
        "avg_level_diff": red["team_avg_level"] - blue["team_avg_level"],
        "kills_diff": red["team_kills_before_t"] - blue["team_kills_before_t"],
        "tower_diff": red["team_towers_before_t"] - blue["team_towers_before_t"],
        "dragon_diff": red["team_dragons_before_t"] - blue["team_dragons_before_t"],
        "herald_diff": red["team_heralds_before_t"] - blue["team_heralds_before_t"],
        "baron_diff": red["team_barons_before_t"] - blue["team_barons_before_t"],
    }

    return [blue_row, red_row]


def extract_features_from_one_group(sample_group: str, group_dir: str) -> pd.DataFrame:
    details_path = os.path.join(group_dir, "match_details.json")
    timelines_path = os.path.join(group_dir, "match_timelines.json")

    match_details = load_json(details_path)
    match_timelines = load_json(timelines_path)

    detail_map = {match["metadata"]["matchId"]: match for match in match_details}
    rows = []

    for timeline in match_timelines:
        match_id = timeline["metadata"]["matchId"]

        if match_id not in detail_map:
            continue

        match_detail = detail_map[match_id]
        win_map = get_final_win_map(match_detail)
        frames = timeline["info"]["frames"]

        for time_point in TIME_POINTS:
            target_ms = time_point * 60 * 1000
            selected_frame = get_frame_at_or_before(frames, target_ms)

            team_rows = {
                100: init_team_feature_row(match_id, sample_group, time_point, 100, win_map[100]),
                200: init_team_feature_row(match_id, sample_group, time_point, 200, win_map[200]),
            }

            extract_frame_features(selected_frame, team_rows)
            extract_event_features(frames, target_ms, team_rows)

            diff_rows = convert_to_diff_rows(team_rows)
            rows.extend(diff_rows)

    return pd.DataFrame(rows)


def build_timeline_feature_dataset() -> pd.DataFrame:
    high_df = extract_features_from_one_group("high_elo", HIGH_DIR)
    mid_df = extract_features_from_one_group("mid_elo", MID_DIR)
    low_df = extract_features_from_one_group("low_elo", LOW_DIR)

    combined_df = pd.concat([high_df, mid_df, low_df], ignore_index=True)
    return combined_df


def save_timeline_feature_dataset() -> pd.DataFrame:
    os.makedirs(DATA_DIR, exist_ok=True)

    df = build_timeline_feature_dataset()
    output_path = os.path.join(DATA_DIR, "timeline_features_team.csv")
    df.to_csv(output_path, index=False)

    print("timeline data saved")
    print("shape:", df.shape)
    print(df.head())

    return df


if __name__ == "__main__":
    save_timeline_feature_dataset()