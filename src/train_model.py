import os
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.model_selection import train_test_split

from src.config import DATA_DIR, RESULTS_DIR


FEATURE_DATA_PATH = os.path.join(DATA_DIR, "timeline_features_team.csv")


def load_feature_data() -> pd.DataFrame:
    return pd.read_csv(FEATURE_DATA_PATH)


def prepare_features_for_time_point(df: pd.DataFrame, time_point: int):
    time_df = df[df["time_point_min"] == time_point].copy()

    y = time_df["win"]

    x = time_df.drop(columns=["match_id", "team_id", "win", "time_point_min"])
    x = pd.get_dummies(x, columns=["sample_group"], drop_first=False)

    return x, y


def train_random_forest_for_time_point(df: pd.DataFrame, time_point: int):
    x, y = prepare_features_for_time_point(df, time_point)

    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.2, random_state=666, stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=100,
        random_state=666
    )

    model.fit(x_train, y_train)
    y_pred = model.predict(x_test)

    performance_row = {
        "time_point_min": time_point,
        "accuracy": round(accuracy_score(y_test, y_pred), 4),
        "precision": round(precision_score(y_test, y_pred), 4),
        "recall": round(recall_score(y_test, y_pred), 4),
        "f1_score": round(f1_score(y_test, y_pred), 4)
    }

    importance_df = pd.DataFrame({
        "feature": x.columns,
        "importance": model.feature_importances_
    }).sort_values(by="importance", ascending=False)

    return performance_row, importance_df


def save_model_results() -> None:
    os.makedirs(RESULTS_DIR, exist_ok=True)

    df = load_feature_data()

    performance_rows = []

    for time_point in [15, 20, 25]:
        print()
        print(f"time point: {time_point}")

        performance_row, importance_df = train_random_forest_for_time_point(df, time_point)
        performance_rows.append(performance_row)

        importance_path = os.path.join(RESULTS_DIR, f"feature_importance_{time_point}.csv")
        importance_df.to_csv(importance_path, index=False)

        print("performance")
        print(performance_row)
        print("top 10 features")
        print(importance_df.head(10))

    performance_df = pd.DataFrame(performance_rows)
    performance_path = os.path.join(RESULTS_DIR, "model_performance.csv")
    performance_df.to_csv(performance_path, index=False)

    print()
    print("model results saved")
    print(performance_df)


if __name__ == "__main__":
    save_model_results()