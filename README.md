# Final Project

## Project Title
Champion Performance and Match Outcome Analysis in League of Legends Ranked Games

## Project Description
This project analyzes how champion performance and match-related features are associated with winning in League of Legends ranked games.

At the current stage, the project focuses on building and testing a Riot API data collection pipeline. The implemented code can retrieve match IDs, match details, and match timeline data from the Riot Match-V5 API. In addition, Riot Data Dragon is used as the main source of static champion data. Additional data cleaning, integration, and analysis will be completed in the next stage of the project.

## Data Sources

| # | Data source | Name / short description | Source URL | Type | List of fields | Format | Access tested with Python? | Estimated size |
|---|---|---|---|---|---|---|---|---|
| 1 | Riot Match-V5 API | Ranked match IDs and match details | Riot Developer API | API | match_id, gameVersion, queueId, championName, kills, deaths, assists, win, gameDuration | JSON | Yes | multiple matches |
| 2 | Riot Match-V5 Timeline API | Timeline data for individual matches | Riot Developer API | API | match_id, frames, timestamps, events, gold, xp, level | JSON | Yes | multiple match timelines |
| 3 | Riot Data Dragon | Static champion data | Data Dragon | Web JSON | champion name, title, tags, difficulty, stats | JSON | Yes | all champions |

## Results
So far, the Riot API pipeline has been successfully tested. The current code can retrieve match IDs by PUUID, match details, and match timeline data. The test script can return ranked match information such as match ID, game version, queue type, champion name, K/D/A, and timeline frames. Riot Data Dragon has also been identified as the main source of static champion information for the next stage of the project.

## Installation
1. Install dependencies:  
   `pip install -r requirements.txt`

2. Create a `.env` file in the project root and add your Riot API key:  
   `RIOT_API_KEY=your_api_key_here`

## Running analysis
Run the test script from the project root:

`python tests.py`

The current script tests Riot API access and retrieves match IDs, match details, and timeline data.

## Notes
- The `.env` file is not included in the repository.
- The `data/` and `results/` folders are ignored by git.
- The current test script uses an existing PUUID to demonstrate successful Riot API data retrieval.
- Riot Data Dragon is planned as the main source of static champion information for later data integration.