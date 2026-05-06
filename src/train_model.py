import os
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier

from src.config import DATA_DIR, RESULTS_DIR


FEATURE_DATA_PATH = os.path.join(DATA_DIR, "timeline_features_team.csv")
TIME_POINTS = [10, 15, 20, 25, 30]


def load_feature_data() -> pd.DataFrame:
    return pd.read_csv(FEATURE_DATA_PATH)


def prepare_features_for_time_point(df: pd.DataFrame, time_point: int):
    time_df = df[df["time_point_min"] == time_point].copy()

    y = time_df["win"]

    x = time_df.drop(columns=["match_id", "team_id", "win", "time_point_min"])
    x = pd.get_dummies(x, columns=["sample_group"], drop_first=False)

    return x, y


def get_scores(y_test, y_pred) -> dict:
    return {
        "accuracy": round(accuracy_score(y_test, y_pred), 4),
        "precision": round(precision_score(y_test, y_pred), 4),
        "recall": round(recall_score(y_test, y_pred), 4),
        "f1_score": round(f1_score(y_test, y_pred), 4)
    }


def train_random_forest(x_train, x_test, y_train, y_test):
    model = RandomForestClassifier(
        n_estimators=100,
        random_state=42
    )

    model.fit(x_train, y_train)
    y_pred = model.predict(x_test)

    scores = get_scores(y_test, y_pred)

    importance_df = pd.DataFrame({
        "feature": x_train.columns,
        "importance": model.feature_importances_
    }).sort_values(by="importance", ascending=False)

    return scores, importance_df


def train_xgboost(x_train, x_test, y_train, y_test):
    model = XGBClassifier(
        n_estimators=100,
        max_depth=4,
        learning_rate=0.1,
        random_state=42,
        eval_metric="logloss"
    )

    model.fit(x_train, y_train)
    y_pred = model.predict(x_test)

    scores = get_scores(y_test, y_pred)

    importance_df = pd.DataFrame({
        "feature": x_train.columns,
        "importance": model.feature_importances_
    }).sort_values(by="importance", ascending=False)

    return scores, importance_df


def save_model_results() -> None:
    os.makedirs(RESULTS_DIR, exist_ok=True)

    df = load_feature_data()
    performance_rows = []

    for time_point in TIME_POINTS:
        print("\ntime point:", time_point)

        x, y = prepare_features_for_time_point(df, time_point)

        x_train, x_test, y_train, y_test = train_test_split(
            x, y, test_size=0.2, random_state=666, stratify=y
        )

        rf_scores, rf_importance = train_random_forest(x_train, x_test, y_train, y_test)
        xgb_scores, xgb_importance = train_xgboost(x_train, x_test, y_train, y_test)

        rf_row = {
            "model": "random_forest",
            "time_point_min": time_point,
            **rf_scores
        }

        xgb_row = {
            "model": "xgboost",
            "time_point_min": time_point,
            **xgb_scores
        }

        performance_rows.append(rf_row)
        performance_rows.append(xgb_row)

        rf_importance_path = os.path.join(RESULTS_DIR, f"rf_feature_importance_{time_point}.csv")
        xgb_importance_path = os.path.join(RESULTS_DIR, f"xgb_feature_importance_{time_point}.csv")

        rf_importance.to_csv(rf_importance_path, index=False)
        xgb_importance.to_csv(xgb_importance_path, index=False)

        print("random forest")
        print(rf_row)
        print("xgboost")
        print(xgb_row)

    performance_df = pd.DataFrame(performance_rows)
    performance_path = os.path.join(RESULTS_DIR, "model_performance_comparison.csv")
    performance_df.to_csv(performance_path, index=False)

    print("\nmodel results saved")
    print(performance_df)


if __name__ == "__main__":
    save_model_results()