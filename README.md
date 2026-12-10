# Does Qualifying Matter in NASCAR? Start vs. Finish by Track Type

[![tests](https://github.com/nairbha000/nascar-qualifying/actions/workflows/tests.yml/badge.svg)](https://github.com/nairbha000/nascar-qualifying/actions/workflows/tests.yml) ![Python](https://img.shields.io/badge/python-3.12-blue) ![License: MIT](https://img.shields.io/badge/license-MIT-green)

**Question:** How much does a Cup Series driver's starting position predict where they finish, and does the answer change by track type?

**Data:** Every NASCAR Cup Series points race from 2023 to 2025 (108 races, 4,045 driver results), from the open [nascaR.data](https://github.com/kyleGrealis/nascaR.data) package (results sourced from DriverAverages.com).

**Tools:** DuckDB SQL for the analysis, Python (pandas, NumPy, matplotlib) for the regression and charts, pytest for data checks.

## Findings

| Track type | Races | Start-finish correlation | Wins from a top-10 start | DNF rate | Avg finish, top-5 starters | Avg finish, 21st+ starters |
|---|---|---|---|---|---|---|
| Road course | 16 | **0.46** | **88%** | 9.1% | 12.2 | 24.2 |
| Short track (<1 mi) | 19 | 0.44 | 63% | 6.3% | 12.7 | 23.7 |
| Intermediate oval (1-2.5 mi) | 56 | 0.37 | 71% | 13.6% | 13.1 | 22.6 |
| Superspeedway (drafting) | 17 | **0.06** | **41%** | **23.2%** | 19.6 | 20.8 |

1. **Starting spot matters most on road courses.** 14 of 16 road course winners started in the top 10, and each spot further back costs about 0.46 finishing spots on average.
2. **At superspeedways (Daytona, Talladega, Atlanta), starting spot predicts almost nothing.** The correlation is 0.06, top-5 starters average a 19.6 finish (barely better than cars starting 21st or worse), and 59% of winners started outside the top 10.
3. **Crashes are the reason.** 23% of superspeedway entries fail to finish, about 2.5x the road course rate, and cars move an average of 12.6 positions from start to finish versus 8.5 at short tracks.

**What it means for a team:** Spending effort on qualifying setup pays off on road courses and short tracks. At drafting tracks, race strategy and staying out of wrecks matter far more than where you start.

![Correlation by track type](charts/corr_by_track_type.png)
![Average finish by starting spot](charts/finish_by_start_bucket.png)

## Method

- `sql/track_types.sql` tags each race as a road course (surface = road), superspeedway (the three drafting tracks), short track (under 1 mile) or intermediate oval (everything else), and flags DNFs (any status other than "running").
- `sql/analysis.sql` ranks each car's start and finish within its race, computes the rank (Spearman) correlation per race, and averages by track type, along with win, finish and DNF rates.
- `src/analyze.py` runs the SQL, fits a linear regression of finish on start for each track type, and draws the charts.

## Run it

```bash
pip install -r requirements.txt
python src/analyze.py
pytest
```

## Limitations

- Starting position isn't always qualifying: some races are set by NASCAR's performance formula when qualifying is rained out.
- Three seasons is a modest sample for road courses (16 races) and superspeedways (17).
- Correlation is not causation: fast cars both qualify well and race well, so the road course result partly reflects car speed, not just track position.
