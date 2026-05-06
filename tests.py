import json
import os
import tempfile

from src.extract_timeline_features import load_json


def test_load_json():
    sample_data = {
        "match_id": "test_match",
        "players": [1, 2, 3]
    }

    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(sample_data, f)
        temp_path = f.name

    loaded = load_json(temp_path)

    assert loaded == sample_data

    os.remove(temp_path)
    print("test_load_json passed")


if __name__ == "__main__":
    test_load_json()
    print("test passed")