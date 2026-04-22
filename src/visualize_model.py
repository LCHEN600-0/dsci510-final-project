import os
import pandas as pd
import matplotlib.pyplot as plt

from src.config import RESULTS_DIR

MODEL_PERFORMANCE_PATH = os.path.join(RESULTS_DIR, "model_performance.csv")


def load_csv(filepath: str) -> pd.DataFrame:
    return pd.read_csv(filepath)


def plot_f1_by_time_point() -> None:
    df = load_csv(MODEL_PERFORMANCE_PATH)

    plt.figure(figsize=(8, 5))
    plt.bar(df["time_point_min"].astype(str), df["f1_score"])
    plt.title("f1 score by time point")
    plt.xlabel("time point")
    plt.ylabel("f1 score")
    plt.tight_layout()

    output_path = os.path.join(RESULTS_DIR, "f1_by_time_point.png")
    plt.savefig(output_path)
    plt.close()


def plot_feature_importance(time_point: int, top_n: int = 10) -> None:
    filepath = os.path.join(RESULTS_DIR, f"feature_importance_{time_point}.csv")
    df = load_csv(filepath).head(top_n)

    plt.figure(figsize=(10, 6))
    plt.barh(df["feature"][::-1], df["importance"][::-1])
    plt.title(f"top {top_n} features at {time_point} min")
    plt.xlabel("importance")
    plt.ylabel("feature")
    plt.tight_layout()

    output_path = os.path.join(RESULTS_DIR, f"feature_importance_{time_point}.png")
    plt.savefig(output_path)
    plt.close()


def save_model_visualizations() -> None:
    plot_f1_by_time_point()

    for time_point in [15, 20, 25]:
        plot_feature_importance(time_point, top_n=10)

    print("model plots saved")


if __name__ == "__main__":
    save_model_visualizations()