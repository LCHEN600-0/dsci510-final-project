import os
import pandas as pd

from src.config import PROCESSED_DATA_PATH, RESULTS_DIR
from src.riot_api import get_ranked_entries_by_puuid


KEY_METRICS = [
    "kda",
    "deaths",
    "assists",
    "kills",
    "gold_earned",
    "total_damage_dealt_to_champions",
    "vision_score"
]

METRIC_DIRECTION = {
    "kda": True,
    "deaths": False,
    "assists": True,
    "kills": True,
    "gold_earned": True,
    "total_damage_dealt_to_champions": True,
    "vision_score": True
}

POSITION_LABELS = {
    "TOP": "Top",
    "JUNGLE": "Jungle",
    "MIDDLE": "Mid",
    "BOTTOM": "ADC",
    "UTILITY": "Support"
}


def load_processed_data() -> pd.DataFrame:
    return pd.read_csv(PROCESSED_DATA_PATH)


def get_target_player_data(df: pd.DataFrame, puuid: str) -> pd.DataFrame:
    return df[df["puuid"] == puuid].copy()


def get_player_exact_tier(puuid: str) -> str:
    ranked_entries = get_ranked_entries_by_puuid(puuid, region="na1")

    for entry in ranked_entries:
        if entry.get("queueType") == "RANKED_SOLO_5x5":
            return entry.get("tier", "")

    return ""


def get_exact_tier_lookup(puuids: list) -> dict:
    tier_lookup = {}

    for i, puuid in enumerate(puuids, start=1):
        print(f"loading tier {i}/{len(puuids)}")

        try:
            tier_lookup[puuid] = get_player_exact_tier(puuid)
        except Exception:
            print("failed to load tier")
            tier_lookup[puuid] = ""

    return tier_lookup


def get_default_target_puuid(df: pd.DataFrame, sample_group: str) -> str:
    group_df = df[df["sample_group"] == sample_group].copy()
    player_match_counts = group_df.groupby("puuid")["match_id"].count().sort_values(ascending=False)
    return player_match_counts.index[0]


def get_player_main_group_and_position(player_df: pd.DataFrame) -> tuple[str, str]:
    main_group = player_df["sample_group"].mode()[0]
    main_position = player_df["team_position"].mode()[0]
    return main_group, main_position


def summarize_player_performance(player_df: pd.DataFrame) -> pd.DataFrame:
    summary = player_df[KEY_METRICS].mean().round(2).to_frame(name="player_average")
    return summary


def summarize_peer_group(
    df: pd.DataFrame,
    sample_group: str,
    team_position: str,
    exact_tier: str,
    target_puuid: str
) -> pd.DataFrame:
    peer_candidates = df[
        (df["sample_group"] == sample_group) &
        (df["team_position"] == team_position) &
        (df["puuid"] != target_puuid)
    ].copy()

    if peer_candidates.empty:
        return pd.DataFrame()

    peer_puuids = peer_candidates["puuid"].dropna().unique().tolist()
    tier_lookup = get_exact_tier_lookup(peer_puuids)

    peer_candidates["exact_tier"] = peer_candidates["puuid"].map(tier_lookup)
    peer_df = peer_candidates[peer_candidates["exact_tier"] == exact_tier].copy()

    if peer_df.empty:
        return pd.DataFrame()

    summary = peer_df[KEY_METRICS].mean().round(2).to_frame(name="peer_average")
    return summary


def compare_player_to_peers(player_df: pd.DataFrame, peer_summary_df: pd.DataFrame) -> pd.DataFrame:
    if peer_summary_df.empty:
        return pd.DataFrame()

    player_summary_df = summarize_player_performance(player_df)

    comparison_df = player_summary_df.join(peer_summary_df, how="inner")
    comparison_df["difference"] = comparison_df["player_average"] - comparison_df["peer_average"]
    comparison_df = comparison_df.round(2)

    return comparison_df


def build_improvement_recommendations(comparison_df: pd.DataFrame) -> pd.DataFrame:
    if comparison_df.empty:
        return pd.DataFrame({
            "priority": [1],
            "metric": ["insufficient_data"],
            "recommendation": ["Not enough peer data for comparison."]
        })

    recommendation_rows = []

    for metric in KEY_METRICS:
        if metric not in comparison_df.index:
            continue

        player_avg = comparison_df.loc[metric, "player_average"]
        peer_avg = comparison_df.loc[metric, "peer_average"]
        diff = comparison_df.loc[metric, "difference"]
        higher_is_better = METRIC_DIRECTION[metric]

        if higher_is_better:
            gap_score = peer_avg - player_avg
            if gap_score > 0:
                recommendation = (
                    f"Improve {metric}: the player average is lower than the peer average "
                    f"({player_avg:.2f} vs {peer_avg:.2f})."
                )
                recommendation_rows.append({
                    "metric": metric,
                    "player_average": round(player_avg, 2),
                    "peer_average": round(peer_avg, 2),
                    "difference": round(diff, 2),
                    "priority_score": round(gap_score, 2),
                    "recommendation": recommendation
                })
        else:
            gap_score = player_avg - peer_avg
            if gap_score > 0:
                recommendation = (
                    f"Reduce {metric}: the player average is higher than the peer average "
                    f"({player_avg:.2f} vs {peer_avg:.2f})."
                )
                recommendation_rows.append({
                    "metric": metric,
                    "player_average": round(player_avg, 2),
                    "peer_average": round(peer_avg, 2),
                    "difference": round(diff, 2),
                    "priority_score": round(gap_score, 2),
                    "recommendation": recommendation
                })

    if not recommendation_rows:
        return pd.DataFrame({
            "priority": [1],
            "metric": ["overall_good_performance"],
            "recommendation": ["The player is at or above the peer average on all metrics."]
        })

    rec_df = pd.DataFrame(recommendation_rows)
    rec_df = rec_df.sort_values(by="priority_score", ascending=False).reset_index(drop=True)
    rec_df.insert(0, "priority", range(1, len(rec_df) + 1))

    return rec_df


def save_player_recommendation_report(puuid: str, output_dir: str = RESULTS_DIR) -> None:
    os.makedirs(output_dir, exist_ok=True)

    df = load_processed_data()
    player_df = get_target_player_data(df, puuid)

    if player_df.empty:
        print("no player data")
        return

    sample_group, team_position = get_player_main_group_and_position(player_df)
    exact_tier = get_player_exact_tier(puuid)

    player_summary_df = summarize_player_performance(player_df)
    peer_summary_df = summarize_peer_group(
        df,
        sample_group=sample_group,
        team_position=team_position,
        exact_tier=exact_tier,
        target_puuid=puuid
    )
    comparison_df = compare_player_to_peers(player_df, peer_summary_df)
    rec_df = build_improvement_recommendations(comparison_df)

    summary_path = os.path.join(output_dir, "player_summary.csv")
    peer_path = os.path.join(output_dir, "peer_group_summary.csv")
    comparison_path = os.path.join(output_dir, "player_peer_comparison.csv")
    rec_path = os.path.join(output_dir, "player_improvement_recommendations.csv")

    player_summary_df.to_csv(summary_path)

    if not peer_summary_df.empty:
        peer_summary_df.to_csv(peer_path)

    if not comparison_df.empty:
        comparison_df.to_csv(comparison_path)

    rec_df.to_csv(rec_path, index=False)

    display_position = POSITION_LABELS.get(team_position, team_position)

    print()
    print("player group")
    print("sample group:", sample_group)
    print("exact tier:", exact_tier)
    print("position:", display_position)
    print("matches:", len(player_df))

    print()
    print("player summary")
    print(player_summary_df)

    print()
    print("peer summary")
    print(peer_summary_df)

    print()
    print("comparison")
    print(comparison_df)

    print()
    print("top recommendations")
    print(rec_df.head(3))

    print()
    print("files saved")