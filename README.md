# Final Project

## Project Title
Match Outcome Analysis and Prediction in League of Legends Ranked Games

## Introduction
This project studies match outcome patterns in League of Legends ranked games using Riot official data.

This project includes three main parts. First, it compares performance patterns across high-, mid-, and low-elo groups. Second, it builds a player recommendation module based on exact tier and role benchmarks. Third, it trains timeline-based machine learning models to predict final win/loss outcomes at different game checkpoints.

The final pipeline uses Riot League APIs to build player pools by rank, Riot Match-V5 APIs to collect match details and timeline data, and Riot Data Dragon to add champion static information.

## Data Sources

| # | Data source | Name / short description | Type | Main use in project | Format | Estimated size      |
|---|---|---|---|---|---|---------------------|
| 1 | Riot League API | Ranked player pools by tier | API | Build high-, mid-, and low-elo player groups | JSON | multiple players    |
| 2 | Riot Match-V5 API | Ranked match IDs and match details | API | Collect match IDs, match details, and game-level features | JSON | 455 matches         |
| 3 | Riot Match-V5 Timeline API | Timeline data for individual matches | API | Extract team-level timeline features at 10, 15, 20, 25, and 30 minutes | JSON | 455 match timelines |
| 4 | Riot Data Dragon | Static champion data | Web JSON | Add champion static data and support data integration | JSON | 172 champions       |

## Analysis
This project includes three kinds of analysis.

1. Overall analysis across high-, mid-, and low-elo groups using processed match-level statistics.
2. Role-based comparison and player recommendation using exact tier and main role as the benchmark.
3. Timeline-based win/loss prediction using team-level features at 10, 15, 20, 25, and 30 minutes, with Random Forest and XGBoost.

## Summary of the results

### Final dataset
- 455 ranked matches
- 4550 player-level rows in the processed dataset

### Overall analysis
- High elo showed the highest average KDA
- Mid and Low elo showed higher raw damage and gold
- Higher raw post-game stats did not always mean higher skill

### Role-based analysis
- ADC and Mid generally showed the highest damage
- Some role patterns varied across elo groups
- The recommendation module used exact tier plus role as the benchmark

### Modeling results
- Timeline-based prediction performance improved from 10 to 30 minutes
- Random Forest performed slightly better than XGBoost overall
- The largest F1 increase happened between 20 and 25 minutes
- Gold and XP differences were strong early predictive signals

## Installation
1. Install dependencies:  
   `pip install -r requirements.txt`

2. Create a `.env` file in the project root and add your Riot API key:  
   `RIOT_API_KEY=your_api_key_here`

   Riot API key can be requested from the Riot Developer Portal.

## How to run

### Run the core pipeline
Run the full core pipeline from the project root:

`python main.py`

This script runs the following steps:
- collect match data
- build the processed dataset
- generate summary tables and plots
- build timeline features
- train models and generate model plots
- check match duration distribution

### Run recommendation reports separately
`python -m src.recommend_high`  
`python -m src.recommend_mid`  
`python -m src.recommend_low`

### Run tests
`python tests.py`

### Run the notebook
Open `results.ipynb` to run the pipeline and view key outputs by importing functions from the `src/` folder.

## Notes
- Recommendation reports are run separately from the core pipeline.
- Possible future work includes testing more models such as LightGBM and adding richer timeline features related to objectives and events.