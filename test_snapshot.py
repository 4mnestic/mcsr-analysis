"""The committed snapshot reproduces the README's headline numbers."""
import duckdb
import pytest


@pytest.fixture(scope="module")
def con():
    con = duckdb.connect()
    for name in ["macros", "load", "elo_calibration", "seed_balance"]:
        con.execute(open(f"sql/{name}.sql").read())
    return con


def test_match_counts(con):
    assert con.sql("select season, count(*) from matches group by 1 order by 1").fetchall() == [
        (7, 68_642), (11, 80_161)]


def test_predictions_miss_by_under_a_point(con):
    """Season 11: 0.6 points on average; Season 7: 0.4."""
    rows = con.sql("""select season, round(100 * sum(abs(actual - predicted) * matches) / sum(matches), 1)
                      from calibration group by 1 order by 1""").fetchall()
    assert rows == [(7, 0.4), (11, 0.6)]


def test_seed_types_are_balanced(con):
    """Season 11: average rating differs by under 5 points across seed types, and favorites
    win as often as predicted on every type (within 1 point)."""
    spread, worst_edge = con.sql("""select max(avg_match_elo) - min(avg_match_elo), max(abs(favorite_edge))
                                    from seed_balance where season = 11""").fetchone()
    assert spread < 5 and worst_edge < 0.01
