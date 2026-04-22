import os
import matplotlib.pyplot as plt
import pandas as pd

from src.config import RESULTS_DIR


PLOT_SIZE = (10, 6)

GROUP_ORDER = ["low_elo", "mid_elo", "high_elo"]
GROUP_LABELS = {
    "low_elo": "Low Elo",
    "mid_elo": "Mid Elo",
    "high_elo": "High Elo"
}

POSITION_ORDER = ["TOP", "JUNGLE", "MIDDLE", "BOTTOM", "UTILITY"]
POSITION_LABELS = {
    "TOP": "Top",
    "JUNGLE": "Jungle",
    "MIDDLE": "Mid",
    "BOTTOM": "ADC",
    "UTILITY": "Support"
}


def load_results() -> tuple[pd.DataFrame, pd.DataFrame]:
    group_df = pd.read_csv(os.path.join(RESULTS_DIR, "sample_group_summary.csv"))
    position_df = pd.read_csv(os.path.join(RESULTS_DIR, "position_summary_by_group.csv"))
    return group_df, position_df


def plot_avg_kda_by_group(group_df: pd.DataFrame) -> None:
    plot_df = group_df.set_index("sample_group").reindex(GROUP_ORDER).reset_index()
    x_labels = [GROUP_LABELS[group] for group in plot_df["sample_group"]]

    plt.figure(figsize=PLOT_SIZE)
    plt.bar(x_labels, plot_df["avg_kda"])
    plt.title("Average KDA by Elo Group")
    plt.xlabel("Elo Group")
    plt.ylabel("Average KDA")
    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, "avg_kda_by_group.png"))
    plt.close()


def plot_avg_gold_by_group(group_df: pd.DataFrame) -> None:
    plot_df = group_df.set_index("sample_group").reindex(GROUP_ORDER).reset_index()
    x_labels = [GROUP_LABELS[group] for group in plot_df["sample_group"]]

    plt.figure(figsize=PLOT_SIZE)
    plt.bar(x_labels, plot_df["avg_gold"])
    plt.title("Average Gold by Elo Group")
    plt.xlabel("Elo Group")
    plt.ylabel("Average Gold Earned")
    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, "avg_gold_by_group.png"))
    plt.close()


def plot_avg_damage_by_group(group_df: pd.DataFrame) -> None:
    plot_df = group_df.set_index("sample_group").reindex(GROUP_ORDER).reset_index()
    x_labels = [GROUP_LABELS[group] for group in plot_df["sample_group"]]

    plt.figure(figsize=PLOT_SIZE)
    plt.bar(x_labels, plot_df["avg_damage"])
    plt.title("Average Damage by Elo Group")
    plt.xlabel("Elo Group")
    plt.ylabel("Average Damage to Champions")
    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, "avg_damage_by_group.png"))
    plt.close()


def plot_position_damage_grouped(position_df: pd.DataFrame) -> None:
    plot_df = position_df.copy()

    plot_df["team_position"] = pd.Categorical(
        plot_df["team_position"],
        categories=POSITION_ORDER,
        ordered=True
    )

    plot_df["sample_group"] = pd.Categorical(
        plot_df["sample_group"],
        categories=GROUP_ORDER,
        ordered=True
    )

    plot_df = plot_df.sort_values(["team_position", "sample_group"])

    pivot_df = plot_df.pivot(
        index="team_position",
        columns="sample_group",
        values="avg_damage"
    ).reindex(POSITION_ORDER)

    x_labels = [POSITION_LABELS[pos] for pos in pivot_df.index]

    x = range(len(x_labels))
    width = 0.25

    plt.figure(figsize=(12, 6))

    plt.bar(
        [i - width for i in x],
        pivot_df["low_elo"],
        width=width,
        label="Low Elo"
    )
    plt.bar(
        x,
        pivot_df["mid_elo"],
        width=width,
        label="Mid Elo"
    )
    plt.bar(
        [i + width for i in x],
        pivot_df["high_elo"],
        width=width,
        label="High Elo"
    )

    plt.title("Average Damage by Position and Elo Group")
    plt.xlabel("Team Position")
    plt.ylabel("Average Damage to Champions")
    plt.xticks(list(x), x_labels)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, "position_damage_grouped.png"))
    plt.close()


def main() -> None:
    os.makedirs(RESULTS_DIR, exist_ok=True)

    group_df, position_df = load_results()

    plot_avg_kda_by_group(group_df)
    plot_avg_gold_by_group(group_df)
    plot_avg_damage_by_group(group_df)
    plot_position_damage_grouped(position_df)

    print("plots saved")


if __name__ == "__main__":
    main()