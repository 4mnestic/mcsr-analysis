-- Load the committed data snapshot (built from the raw API files by build_data.py).
create table matches as from 'data/matches.parquet';
create table match_players as from 'data/match_players.parquet';
