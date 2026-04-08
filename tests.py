from src.riot_api import (
    get_match_ids_by_puuid,
    get_match_detail,
    get_match_timeline
)


def test_riot_api():
    """
    Simple test for Riot API data collection.
    """
    puuid = "p4-hgMvAw182SM2W5QWiTQmS74PIzB7ssEKk3LkU9-oSwDcJ2T-xxcrsiEnNXG0KHOdtvu91gFGfQw"

    match_ids = get_match_ids_by_puuid(puuid, count=3)
    print("Match IDs loaded successfully.")
    print(match_ids)

    for match_id in match_ids:
        match_detail = get_match_detail(match_id)
        info = match_detail["info"]

        print("\n--------------------")
        print("Match ID:", match_detail["metadata"]["matchId"])
        print("Game version:", info["gameVersion"])
        print("Queue ID:", info["queueId"])
        print("Game mode:", info["gameMode"])
        print("Game type:", info["gameType"])
        print("Map ID:", info["mapId"])
        print("Game duration:", info["gameDuration"])

        first_player = info["participants"][0]
        print("Champion:", first_player["championName"])
        print("K/D/A:", first_player["kills"], first_player["deaths"], first_player["assists"])

    timeline = get_match_timeline(match_ids[0])
    print("\nTimeline loaded successfully.")
    print("Timeline keys:", timeline.keys())
    print("Number of frames:", len(timeline["info"]["frames"]))


if __name__ == "__main__":
    test_riot_api()