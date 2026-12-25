# F1 race analytics

How much of an F1 race is already decided on Saturday? That's the question I started with, and I ended up with five SQL queries and a small model that tries to call the finishing order before lights out.

It covers every race from 2014, when the turbo-hybrid engines came in, through the end of 2026. That's 275 races and about 5,600 individual results. SQL (SQLite) does most of the work, and Python handles the charts and the model.

## What the data says

### Pole is worth a lot

The pole sitter won 55% of these races. Add second place on the grid and the front row won 78%. Third on the grid only won 10%, which is a bigger drop than I would have guessed.

![Win rate by grid position](charts/01_grid_vs_result.png)

### Suzuka is as stuck as Monaco

Everyone complains that nobody can pass at Monaco. Fair enough: drivers there finish 2.4 places from where they started on average. But Suzuka is at 2.3. Baku, at 3.4, is where things actually get shuffled.

![Average places moved by track](charts/02_track_shuffle.png)

### Alonso had the biggest gap to his teammate in 2026

Teammates have the same car, so qualifying against each other is about as fair a comparison as F1 gives you. Alonso beat Stroll 19 to 2, usually by around 0.36% of a lap. Leclerc and Hamilton were the closest pair at 0.05%.

![Qualifying gap to teammate](charts/03_teammate_qualifying.png)

### Verstappen and Hamilton finish ahead of where they should

You can't just count places gained, because someone starting 19th has nowhere to go but up. So I took the average finish for each grid spot and checked who beats it. Verstappen and Hamilton both come out about 1.5 places better per race.

![Finish compared to expected](charts/04_beating_the_grid.png)

### New rules haven't made F1 any less top heavy

This is the econ major in me. Regulators use the Herfindahl-Hirschman Index (HHI) to measure how concentrated a market is, so I ran it on each team's share of the points. It sat between roughly 1,900 and 2,300 every single season. 2025 was the most even year. When the rules changed in 2022 and 2026, points got more concentrated than the year before.

![Constructor points concentration](charts/05_competitive_balance.png)

## The race predictor

`predict.py` guesses the finishing order from four things you'd know before the start: grid position, qualifying gap to pole, and how the driver and the team did over their last five races. It's a plain linear regression. Each season gets predicted by a model that has only seen earlier seasons.

[Try it here](https://parajpatel.github.io/f1-race-analytics/). You can pick any race from 2022 to 2026 and compare the guess to what happened.

A model like this is only useful if it beats the lazy answer, which is that everyone finishes where they started:

| 2022 to 2026, 115 races | Model | Starting grid |
|---|---|---|
| Average miss per classified driver | 2.28 places | 2.51 places |
| Podium finishers picked (out of 345) | 232 | 228 |
| Winners picked | 65 | 66 |

So it's better at the full order, and that held up in all five seasons. It is not better at picking the winner. "Whoever is on pole" is annoyingly hard to beat.

## Running it

```
pip install -r requirements.txt
python build_db.py
python run_analysis.py
python predict.py
```

`build_db.py` loads the CSVs into SQLite. The other two run the queries and write to `results/`, `charts/`, and `index.html`.

## The queries

| File | What it uses |
|---|---|
| [01_grid_vs_result](sql/01_grid_vs_result.sql) | conditional aggregation |
| [02_track_shuffle](sql/02_track_shuffle.sql) | joins, `HAVING` |
| [03_teammate_qualifying](sql/03_teammate_qualifying.sql) | self join, CTEs, a median built from window functions |
| [04_beating_the_grid](sql/04_beating_the_grid.sql) | CTEs, comparing to a baseline |
| [05_competitive_balance](sql/05_competitive_balance.sql) | window functions, HHI |
| [06_model_features](sql/06_model_features.sql) | rolling averages that stop before the current race |

## Things to keep in mind

- The track and grid-spot numbers leave out drivers who didn't finish.
- Places moved isn't the same as overtakes. Pit stops, safety cars, and other people's retirements move you around too.
- "Better than your grid spot" is partly the car. A fast car that qualified badly will come through the field with almost anyone in it.
- Points are from Sunday races only, no sprints, so they won't match the official standings.
- The predictor knows nothing about rain, tires, or crashes.

## Data

Everything comes from [F1DB](https://github.com/f1db/f1db), which is shared under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). I kept 2014 onward and turned the lap times into seconds. `scripts/extract_f1db.py` rebuilds the CSVs from a fresh copy.

Not affiliated with Formula 1.
