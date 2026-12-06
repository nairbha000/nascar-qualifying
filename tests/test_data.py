from pathlib import Path
import os
import duckdb

ROOT = Path(__file__).resolve().parents[1]


def con():
    os.chdir(ROOT)
    c = duckdb.connect()
    c.execute((ROOT / "sql" / "track_types.sql").read_text())
    c.execute((ROOT / "sql" / "analysis.sql").read_text())
    return c


def test_three_full_seasons():
    assert con().execute("SELECT count(DISTINCT (Season, Race)) FROM results").fetchone()[0] == 108


def test_one_winner_per_race():
    bad = con().execute("SELECT count(*) FROM (SELECT Season, Race, sum(Win) w FROM results GROUP BY ALL) WHERE w <> 1").fetchone()[0]
    assert bad == 0


def test_every_race_has_a_track_type():
    assert con().execute("SELECT count(*) FROM results WHERE track_type IS NULL").fetchone()[0] == 0


def test_known_tracks_classified():
    c = con()
    t = dict(c.execute("SELECT DISTINCT Track, track_type FROM results").fetchall())
    assert t["Talladega Superspeedway"] == "Superspeedway (drafting)"
    assert t["Martinsville Speedway"] == "Short track (<1 mi)"
    assert t["Watkins Glen International"] == "Road course"
    assert t["Kansas Speedway"] == "Intermediate oval (1-2.5 mi)"
