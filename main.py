import os

from src.config import DATA_DIR
from src.load import collect_high_elo_matches, collect_multi_tier_group_matches
from src.process import save_processed_dataset
from src.analyze import main as analyze_main
from src.visualize import main as visualize_main
from src.extract_timeline_features import save_timeline_feature_dataset
from src.train_model import save_model_results
from src.visualize_model import main as visualize_model_main
from src.check_game_duration import main as check_duration_main


def main():
    print("start project")

    # collect match data
    collect_high_elo_matches(
        queue="RANKED_SOLO_5x5",
        challenger_limit=8,
        grandmaster_limit=8,
        match_count=10,
        output_dir=os.path.join(DATA_DIR, "high_elo")
    )

    collect_multi_tier_group_matches(
        queue="RANKED_SOLO_5x5",
        tier_list=["EMERALD", "PLATINUM"],
        division_list=["I", "II", "III", "IV"],
        player_limit_per_tier=8,
        match_count=10,
        output_dir=os.path.join(DATA_DIR, "mid_elo"),
        page=1
    )

    collect_multi_tier_group_matches(
        queue="RANKED_SOLO_5x5",
        tier_list=["SILVER", "BRONZE"],
        division_list=["I", "II", "III", "IV"],
        player_limit_per_tier=8,
        match_count=10,
        output_dir=os.path.join(DATA_DIR, "low_elo"),
        page=1
    )

    # build processed dataset
    save_processed_dataset()

    # analysis and plots
    analyze_main()
    visualize_main()

    # timeline features and models
    save_timeline_feature_dataset()
    save_model_results()
    visualize_model_main()

    # duration summary
    check_duration_main()

    print()
    print("main pipeline finished")


if __name__ == "__main__":
    main()