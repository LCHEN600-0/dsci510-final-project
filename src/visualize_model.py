import os
import pandas as pd
import matplotlib.pyplot as plt

from src.config import RESULTS_DIR


PERFORMANCE_PATH = os.path.join(RESULTS_DIR, "model_performance_comparison.csv")


def load_csv(filepath: str) -> pd.DataFrame:
    return pd.read_csv(filepath)


def plot_f1_model_comparison() -> None:
    df = load_csv(PERFORMANCE_PATH)

    rf_df = df[df["model"] == "random_forest"].sort_values("time_point_min")
    xgb_df = df[df["model"] == "xgboost"].sort_values("time_point_min")

    plt.figure(figsize=(8, 5))
    plt.plot(rf_df["time_point_min"], rf_df["f1_score"], marker="o", label="Random Forest")
    plt.plot(xgb_df["time_point_min"], xgb_df["f1_score"], marker="o", label="XGBoost")
    plt.title("f1 score by time point")
    plt.xlabel("time point")
    plt.ylabel("f1 score")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, "f1_model_comparison.png"))
    plt.close()


def build_gain_df(df: pd.DataFrame) -> pd.DataFrame:
    rows = []

    for model_name in df["model"].unique():
        model_df = df[df["model"] == model_name].sort_values("time_point_min").reset_index(drop=True)

        for i in range(1, len(model_df)):
            prev_time = model_df.loc[i - 1, "time_point_min"]
            curr_time = model_df.loc[i, "time_point_min"]
            gain = model_df.loc[i, "f1_score"] - model_df.loc[i - 1, "f1_score"]

            rows.append({
                "model": model_name,
                "interval": f"{prev_time}-{curr_time}",
                "f1_gain": round(gain, 4)
            })

    return pd.DataFrame(rows)


def plot_f1_gain_by_interval() -> None:
    df = load_csv(PERFORMANCE_PATH)
    gain_df = build_gain_df(df)

    rf_df = gain_df[gain_df["model"] == "random_forest"]
    xgb_df = gain_df[gain_df["model"] == "xgboost"]

    x = range(len(rf_df))
    width = 0.35

    plt.figure(figsize=(9, 5))
    plt.bar([i - width / 2 for i in x], rf_df["f1_gain"], width=width, label="Random Forest")
    plt.bar([i + width / 2 for i in x], xgb_df["f1_gain"], width=width, label="XGBoost")
    plt.title("f1 gain by interval")
    plt.xlabel("interval")
    plt.ylabel("f1 gain")
    plt.xticks(list(x), rf_df["interval"])
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, "f1_gain_by_interval.png"))
    plt.close()

    gain_df.to_csv(os.path.join(RESULTS_DIR, "f1_gain_by_interval.csv"), index=False)


def main() -> None:
    plot_f1_model_comparison()
    plot_f1_gain_by_interval()
    print("model plots saved")


if __name__ == "__main__":
    main()