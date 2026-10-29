"""Replay sealed trial IDs in a clean checkout, without original historical deadline."""
import datetime,sys
import study
if any((study.G/n).exists() for n in ('pilot.jsonl','rest.jsonl','score_rows.jsonl')):
    raise SystemExit('refusing to overwrite generated study outputs')
study.G.mkdir(parents=True,exist_ok=True)
study.START=datetime.datetime.now(datetime.timezone.utc)
study.DEADLINE=study.START.timestamp()+10800
for stage in ('pilot','rest','score','final'):
    sys.argv=['study.py',stage];study.main()
