"""Low-cost own-sweep progress receipt; never reads protected long-job data."""
from m69r1064_audit import *
import time

def main():
    rows=[]
    for name in IDS:
        out=G/name
        p=out/'eye.json'
        if not p.exists():
            continue
        for attempt in range(3):
            try:
                z=read(p)
                break
            except json.JSONDecodeError:
                if attempt==2:
                    raise
                time.sleep(.05)
        native=sum(r['seconds'] for r in z['rows'])
        covered=sum(r['seed_count'] for r in z['rows'])
        rows.append(dict(id=name,end=z['rows'][-1]['end'] if z['rows'] else z['ranges'][0][0],
            seeds=covered,legal_keys=z['hits'],complete=z['complete'],
            native_minutes=round(native/60,4),finished=(out/'FINISH.json').exists()))
    assert elapsed()<14400
    print(json.dumps(dict(stage='own_sweep_progress',utc=utc().isoformat(),
                          awake_seconds=elapsed(),rows=rows)),flush=True)

if __name__=='__main__':
    main()
