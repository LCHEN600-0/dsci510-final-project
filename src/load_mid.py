import os
from src.load import collect_multi_tier_group_matches
from src.config import DATA_DIR

if __name__ == "__main__":
    collect_multi_tier_group_matches(
        queue="RANKED_SOLO_5x5",
        tier_list=["EMERALD", "PLATINUM"],
        division_list=["I", "II", "III", "IV"],
        player_limit_per_tier=8,
        match_count=10,
        output_dir=os.path.join(DATA_DIR, "mid_elo"),
        page=1
    )