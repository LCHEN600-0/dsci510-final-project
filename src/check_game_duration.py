import os
import pandas as pd
import matplotlib.pyplot as plt

from src.config import PROCESSED_DATA_PATH, RESULTS_DIR


def load_data() -> pd.DataFrame:
    return pd.read_csv(PROCESSED_DATA_PATH)


def build_match_duration_df(df: pd.DataFrame) -> pd.DataFrame:
    match_df = df[["match_id", "sample_group", "game_duration"]].drop_duplicates(subset="match_id").copy()
    match_df["game_duration_min"] = match_df["game_duration"] / 60
    return match_df


def print_duration_summary(match_df: pd.DataFrame) -> None:
    duration = match_df["game_duration_min"]

    print("overall duration summary")
    print("matches:", len(match_df))
    print("min:", round(duration.min(), 2))
    print("25%:", round(duration.quantile(0.25), 2))
    print("median:", round(duration.median(), 2))
    print("75%:", round(duration.quantile(0.75), 2))
    print("max:", round(duration.max(), 2))

    print("\nby group")
    group_summary = match_df.groupby("sample_group")["game_duration_min"].agg(
        ["count", "min", "median", "max"]
    ).round(2)
    print(group_summary)


def plot_duration_histogram(match_df: pd.DataFrame) -> None:
    os.makedirs(RESULTS_DIR, exist_ok=True)

    plt.figure(figsize=(8, 5))
    plt.hist(match_df["game_duration_min"], bins=15)
    plt.title("match duration distribution")
    plt.xlabel("game duration (min)")
    plt.ylabel("match count")
    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, "match_duration_distribution.png"))
    plt.close()


def main() -> None:
    df = load_data()
    match_df = build_match_duration_df(df)

    print_duration_summary(match_df)
    plot_duration_histogram(match_df)

    print("\nduration plot saved")


if __name__ == "__main__":
    main()