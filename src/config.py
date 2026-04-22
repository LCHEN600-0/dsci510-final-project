import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
RESULTS_DIR = os.path.join(BASE_DIR, "results")
ENV_PATH = os.path.join(BASE_DIR, ".env")

CHAMPION_DATA_PATH = os.path.join(DATA_DIR, "champion_data.json")

HIGH_ELO_DIR = os.path.join(DATA_DIR, "high_elo")
MID_ELO_DIR = os.path.join(DATA_DIR, "mid_elo")
LOW_ELO_DIR = os.path.join(DATA_DIR, "low_elo")

HIGH_ELO_MATCH_DETAILS_PATH = os.path.join(HIGH_ELO_DIR, "match_details.json")
MID_ELO_MATCH_DETAILS_PATH = os.path.join(MID_ELO_DIR, "match_details.json")
LOW_ELO_MATCH_DETAILS_PATH = os.path.join(LOW_ELO_DIR, "match_details.json")

PROCESSED_DATA_PATH = os.path.join(DATA_DIR, "processed_match_data.csv")