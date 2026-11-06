"""Read-only progress for this task's one numerical worker."""
from pathlib import Path
import datetime as dt
import json
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/namefree2_1138_20261106'
G=ROOT/'generated/nf1138'
now=dt.datetime.now(dt.timezone.utc)
clocks=[json.loads(x)for x in (R/'CLOCK1138.jsonl').read_text().splitlines()]
last=clocks[-1];out=dict(utc=now.isoformat(),awake_seconds=round((now-dt.datetime.fromisoformat(clocks[0]['utc'])).total_seconds()+clocks[0]['awake_seconds'],3),last_clock=last)
p=R/'LADDER1138.json'
if p.exists():
    try:
        o=json.loads(p.read_text());out.update(ladder_status=o['status'],completed_rows=len(o['rows']))
        if last['stage']=='ladder_call_before':
            out['call_elapsed_seconds']=round((now-dt.datetime.fromisoformat(last['utc'])).total_seconds(),3)
            stem=f"ladder_{last['label']}_{last['bodies']}_{last['horizon']}"
            settings=[]
            for k in range(4):
                q=G/f'outputs/{stem}_k{k}.json'
                if q.exists():
                    try:
                        a=json.loads(q.read_text());settings.append(dict(mechanical=k,status=a['status'],families=len(a['keys']),seconds=round(a['seconds'],3)))
                    except ValueError:pass
            out['finished_settings']=settings
    except ValueError:pass
print(json.dumps(out,sort_keys=True))
