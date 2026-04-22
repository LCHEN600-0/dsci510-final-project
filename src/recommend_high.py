import os
from src.config import RESULTS_DIR
from src.recommend import load_processed_data, get_default_target_puuid, save_player_recommendation_report

if __name__ == "__main__":
    df = load_processed_data()
    target_group = "high_elo"
    target_puuid = get_default_target_puuid(df, target_group)

    print("group:", target_group)
    print("target:", target_puuid)

    save_player_recommendation_report(
        target_puuid,
        output_dir=os.path.join(RESULTS_DIR, "recommend_high")
    )