"""Read-only call progress; no answers, Eye values or search-state inspection."""
import sys
sys.dont_write_bytecode = True
from tq1011_common import *

def main():
    calls=[json.loads(s) for s in (G/'calls1011.jsonl').read_text().splitlines()]
    arms=[]
    for A in [27,30]:
        rr=[s for s in calls if s['name'].startswith(f'EYE_A{A}_')]
        arms.append(dict(A=A,**{k:sum('_'+k in s['name'] for s in rr) for k in ['null','real','decoy']},
            keys=sum(s['hits'] for s in rr),caps=sum(not s['exhaustive'] for s in rr),
            last=rr[-1]['name'] if rr else None))
    text=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=elapsed(),
              active_numerical_workers=0 if '--idle' in sys.argv else 1,arms=arms)
    write(R/'STATE1011.json',text);print(canon(text))

if __name__=='__main__':main()
