import os
from src.load import collect_high_elo_matches
from src.config import DATA_DIR

if __name__ == "__main__":
    collect_high_elo_matches(
        queue="RANKED_SOLO_5x5",
        challenger_limit=8,
        grandmaster_limit=8,
        match_count=10,
        output_dir=os.path.join(DATA_DIR, "high_elo")
    )