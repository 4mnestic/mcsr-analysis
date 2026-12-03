"""Build the committed data snapshot from the raw API files in ~/mcsr-data (see fetch_data.py).

Run:    python3 build_data.py

New downloads are added to the existing snapshot, so a download can resume in a fresh
checkout: fetch_data.py skips players already listed in data/progress.json.

Output: data/matches.parquet, data/match_players.parquet (the tables sql/build.sql creates)
        data/progress.json (per season, the players whose full match lists are included)
"""
import json
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent
TABLES = {"matches": ["match_id"], "match_players": ["match_id", "uuid"]}  # table: key


def build(raw=Path.home() / "mcsr-data", out=ROOT / "data"):
    """Add the raw match lists in `raw` to the snapshot in `out`; return the connection."""
    # List finished downloads *before* reading them: a file finishing mid-build is then in the
    # tables but not yet listed, so at worst it gets downloaded again, never skipped unsaved.
    progress_file = out / "progress.json"
    progress = json.loads(progress_file.read_text()) if progress_file.exists() else {}
    for folder in raw.glob("season-*"):
        done = {p.stem for p in (folder / "match-lists").glob("*.json")}
        progress[folder.name] = sorted(done | set(progress.get(folder.name, [])))

    con = duckdb.connect()
    saved = {t: out / f"{t}.parquet" for t in TABLES}
    if any(raw.glob("season-*/match-lists/*.json")):
        sql = (ROOT / "sql" / "build.sql").read_text()
        con.execute(sql.replace("~/mcsr-data", raw.as_posix()))
        for table, key in TABLES.items():
            if saved[table].exists():
                on = " and ".join(f"s.{k} = t.{k}" for k in key)
                con.execute(f"""insert into {table} select * from read_parquet('{saved[table]}') s
                                where not exists (select 1 from {table} t where {on})""")
    else:
        for table in TABLES:
            con.execute(f"create table {table} as from read_parquet('{saved[table]}')")

    out.mkdir(exist_ok=True)
    for table in TABLES:
        # Sorted, so the same data always gives the same file.
        tmp = out / f"{table}.tmp.parquet"
        con.execute(f"copy (from {table} order by all) to '{tmp}' (format parquet, compression zstd)")
        tmp.replace(saved[table])
    progress_file.write_text(json.dumps(dict(sorted(progress.items())), indent=1) + "\n")
    return con, progress


if __name__ == "__main__":
    con, progress = build()
    for season, players in sorted(progress.items()):
        print(f"{season}: {len(players)} players")
    print(con.sql("select season, count(*) matches from matches group by 1 order by 1"))
