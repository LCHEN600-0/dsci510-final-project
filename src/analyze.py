import os
import pandas as pd

from src.config import RESULTS_DIR, PROCESSED_DATA_PATH


def load_processed_data() -> pd.DataFrame:
    return pd.read_csv(PROCESSED_DATA_PATH)


def overall_summary(df: pd.DataFrame) -> None:
    print("overall")
    print("rows:", len(df))
    print("unique matches:", df["match_id"].nunique())
    print("unique champions:", df["champion_name"].nunique())
    print()

    print("matches by group")
    print(df.groupby("sample_group")["match_id"].nunique())
    print()


def sample_group_summary(df: pd.DataFrame) -> pd.DataFrame:
    summary = df.groupby("sample_group").agg(
        games=("match_id", "nunique"),
        rows=("match_id", "size"),
        avg_kda=("kda", "mean"),
        avg_gold=("gold_earned", "mean"),
        avg_damage=("total_damage_dealt_to_champions", "mean"),
        avg_vision=("vision_score", "mean")
    ).reset_index()

    summary = summary.round(2)

    print("group summary")
    print(summary)
    print()

    return summary


def win_loss_summary_by_group(df: pd.DataFrame) -> pd.DataFrame:
    summary = df.groupby(["sample_group", "win"]).agg(
        kills=("kills", "mean"),
        deaths=("deaths", "mean"),
        assists=("assists", "mean"),
        kda=("kda", "mean"),
        gold_earned=("gold_earned", "mean"),
        vision_score=("vision_score", "mean"),
        total_minions_killed=("total_minions_killed", "mean"),
        total_damage_dealt_to_champions=("total_damage_dealt_to_champions", "mean")
    ).reset_index()

    summary = summary.round(2)

    print("win loss summary")
    print(summary)
    print()

    return summary


def position_summary_by_group(df: pd.DataFrame) -> pd.DataFrame:
    summary = df.groupby(["sample_group", "team_position"]).agg(
        games=("match_id", "size"),
        win_rate=("win", "mean"),
        avg_kda=("kda", "mean"),
        avg_gold=("gold_earned", "mean"),
        avg_damage=("total_damage_dealt_to_champions", "mean"),
        avg_vision=("vision_score", "mean")
    ).reset_index()

    summary["win_rate"] = summary["win_rate"] * 100
    summary = summary.round(2)

    print("position summary")
    print(summary)
    print()

    return summary

def save_analysis_results(
    group_summary: pd.DataFrame,
    win_loss_summary: pd.DataFrame,
    position_summary: pd.DataFrame
) -> None:
    os.makedirs(RESULTS_DIR, exist_ok=True)

    group_summary.to_csv(os.path.join(RESULTS_DIR, "sample_group_summary.csv"), index=False)
    win_loss_summary.to_csv(os.path.join(RESULTS_DIR, "win_loss_summary_by_group.csv"), index=False)
    position_summary.to_csv(os.path.join(RESULTS_DIR, "position_summary_by_group.csv"), index=False)

    print("results saved")


def main() -> None:
    df = load_processed_data()

    overall_summary(df)
    group_summary = sample_group_summary(df)
    win_loss_summary = win_loss_summary_by_group(df)
    position_summary = position_summary_by_group(df)

    save_analysis_results(group_summary, win_loss_summary, position_summary)


if __name__ == "__main__":
    main()