# Is MCSR Ranked's matchmaking working?

[![tests](https://github.com/4mnestic/mcsr-analysis/actions/workflows/ci.yml/badge.svg)](https://github.com/4mnestic/mcsr-analysis/actions/workflows/ci.yml)

**Yes.** The rating system predicts who will win accurately, and the seed a match is played on doesn't change who wins.

[MCSR Ranked](https://mcsrranked.com) is a 1v1 ladder for Minecraft speedrunning: two players race to beat the game on the same seed. This is an independent matchmaking and player-experience analysis of 80,161 ranked matches from Season 11 (Apr – Aug 2026) involving the top 150 players, with each finding checked against Season 7 (68,642 matches, Dec 2024 – Apr 2025).

## Findings

### 1. The rating system's win predictions are accurate

![Predicted vs. actual favorite win rate](figures/calibration.png)

Like chess, MCSR Ranked uses Elo ratings. Before each match the system predicts each player's chance of winning from their rating gap, and sizes the rating change by it: beating the odds earns more points than winning as expected. The API doesn't publish these predictions, but the points reveal them. Each match moves 40 points (measured from the data, not documented; see [`sql/elo_calibration.sql`](sql/elo_calibration.sql)), so a favorite given a 70% chance gains 12 points for a win (40 × 30%) and loses 28 for a loss (40 × 70%).

Comparing those predictions with actual results, they differ by 0.6 percentage points on average (0.4 in Season 7). The misses are at the high end: favorites given a 70–75% chance win 67% of the time.

**Implication:** predictions are reliable enough to show players or to use in matchmaking as they are.

### 2. The seed pool is balanced

![Median completion time by seed type](figures/seed_completion_time.png)

Seed assignment looks random: favorites are equally strong on every seed type, and average player rating differs by under 5 points (under 20 in Season 7). So differences between seed types are effects of the seed. Seed type shifts median completion time by under a minute (ruined portal 9.7, village 10.5) and completion rate by at most 4 points (76–80%). On every seed type, favorites win as often as predicted (within 1 point). Season 7 shows the same ordering and the same result.

**Implication:** no seed type needs removing.

## Data and limitations

- Every match involves at least one top-150 player, so results describe high-level play, not the whole ladder.
- Players are included because they finished the season in the top 150, so the sample is selected on success. Players who struggled or quit early are underrepresented, except as opponents.
- Win-rate comparisons use only matches with a rated favorite and a winner (rating ties, unrated matches and agreed draws excluded).
- Completion times only count matches that finished, and finish rates differ slightly by seed type.
- Data from the [MCSR Ranked API](https://docs.mcsrranked.com), downloaded December 3, 2026. A snapshot is committed in [`data/`](data/).

## Reproduce

Every number and chart comes from the committed snapshot, so no download is needed:

```sh
pip install -r requirements.txt
python3 analysis.py                   # print results, save figures/
pytest                                # checks the table build and the headline numbers
```

To rebuild the snapshot from the API instead:

```sh
rm data/*                             # start fresh; otherwise only missing players are downloaded
python3 fetch_data.py                 # raw match lists to ~/mcsr-data (~1 hour per season; resumable)
python3 build_data.py                 # raw files -> data/*.parquet
```

`sql/build.sql` turns the raw files into tables, `sql/load.sql` loads the snapshot, and the other files in `sql/` hold each analysis. Tests run on every push via GitHub Actions.

## Background

I built the original data pipeline in 2025, and Claude helped extend it.
