import json

from build_data import build
from test_build import match


def write(raw, player, matches):
    lists = raw / "season-11" / "match-lists"
    lists.mkdir(parents=True, exist_ok=True)
    (lists / f"{player}.json").write_text(json.dumps(matches))


LISTS = {
    "a": [match(1, "a"), match(2, "b", forfeited=True)],
    "b": [match(1, "a"), match(3, None, forfeited=True)],  # match 1 is in both lists
    "c": [match(4, "a"), match(5, "b")],
}


def test_resumed_build_matches_full_build(tmp_path):
    """A snapshot built in two parts, on machines holding different raw files, is identical
    to one built from everything at once."""
    full_raw, full_out = tmp_path / "full" / "raw", tmp_path / "full" / "data"
    for player, matches in LISTS.items():
        write(full_raw, player, matches)
    build(full_raw, full_out)

    # First machine has a and b; the second starts from that snapshot with only b and c.
    first_raw, second_raw, out = tmp_path / "1" / "raw", tmp_path / "2" / "raw", tmp_path / "data"
    write(first_raw, "a", LISTS["a"])
    write(first_raw, "b", LISTS["b"])
    build(first_raw, out)
    write(second_raw, "b", LISTS["b"])
    write(second_raw, "c", LISTS["c"])
    con, progress = build(second_raw, out)

    assert progress == {"season-11": ["a", "b", "c"]}
    assert con.sql("select count(*) from matches").fetchone() == (5,)
    for name in ["matches.parquet", "match_players.parquet", "progress.json"]:
        assert (out / name).read_bytes() == (full_out / name).read_bytes(), name


def test_snapshot_alone_rebuilds_unchanged(tmp_path):
    """With no raw files at all (a fresh clone), building leaves the snapshot as it was."""
    raw, out = tmp_path / "raw", tmp_path / "data"
    for player, matches in LISTS.items():
        write(raw, player, matches)
    build(raw, out)
    before = {p.name: p.read_bytes() for p in out.iterdir()}
    build(tmp_path / "empty", out)
    assert {p.name: p.read_bytes() for p in out.iterdir()} == before
