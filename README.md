# YouTube Trending Videos: US vs GB

An exploratory analysis comparing trending YouTube videos in the United States and Great Britain. The project examines which channels and categories trend most often, how quickly videos reach the trending page, how engagement metrics relate to one another, and which words appear frequently in video titles.

The analysis uses the [Trending YouTube Video Statistics](https://www.kaggle.com/datasets/datasnaek/youtube-new) dataset by `datasnaek` on Kaggle. KaggleHub downloads the required US and GB files automatically when the program runs.

## Questions explored

- Which channels appear on trending most often?
- Which categories make up the largest share of trending videos?
- How many days pass between publishing and trending?
- How are views, likes, dislikes, and comments related?
- Which words occur most often in trending video titles?
- How do US and GB trending videos differ?

## Output

Summary tables are printed in the terminal. A regional summary is saved as `region_summary.csv`, and the following charts are written to the `figures/` directory:

- Top trending channels for each region
- Category share by region
- Days required to reach trending
- Views versus likes
- Most common title words

Generated results are excluded from version control so the repository contains the reproducible analysis rather than a single run's output.

## Requirements

- Python 3.9 or newer
- Internet access for the initial KaggleHub download

## Setup

```bash
git clone https://github.com/alperarisoy/youtube-trending-us-vs-gb.git
cd youtube-trending-us-vs-gb
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows, activate the environment with `.venv\Scripts\activate`.

## Run

```bash
python youtube_trending_analysis.py
```

## Method notes

- Only US and GB records are loaded.
- When a video trends on multiple days, its latest appearance is retained.
- Records with negative or unusually long time-to-trend values are removed.
- The fixed source dataset makes the analysis repeatable, while output charts can be regenerated at any time.

## Data source

The dataset is maintained separately on Kaggle and is not redistributed in this repository. See [Trending YouTube Video Statistics](https://www.kaggle.com/datasets/datasnaek/youtube-new) for its files and usage terms.
