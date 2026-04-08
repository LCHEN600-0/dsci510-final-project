# Final Project

## Project Title
Champion Performance and Match Outcome Analysis in League of Legends Ranked Games

## Project Description
This project analyzes how champion performance and match-related features are associated with winning in League of Legends ranked games.

At the current stage, the project focuses on building and testing a Riot API data collection pipeline. The implemented code can retrieve match IDs, match details, and match timeline data from the Riot Match-V5 API. In addition, Riot Data Dragon is used as the main source of static champion data. Additional data cleaning, integration, and analysis will be completed in the next stage of the project.

## Data Sources
- Riot Games Match-V5 API (match IDs and match details)
- Riot Games Match-V5 Timeline API
- Riot Data Dragon champion data

## Project Structure
- `src/`: source code
- `data/`: local data files (ignored by git)
- `results/`: output files (ignored by git)
- `doc/`: project report PDF
- `tests.py`: test script for API data collection

## How to Run
1. Install dependencies:  
   `pip install -r requirements.txt`
2. Create a `.env` file in the project root and add your Riot API key:  
   `RIOT_API_KEY=your_api_key_here`
3. Run the test script:  
   `python tests.py`

## Notes
- The `.env` file is not included in the repository.
- The `data/` and `results/` folders are ignored by git.
- The current test script uses an existing PUUID to demonstrate successful Riot API data retrieval.
- Riot Data Dragon is planned as the main source of static champion information for later data integration.