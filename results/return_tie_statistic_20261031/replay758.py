"""Future read-only replay in fresh output children, preserving frozen receipts."""
import sys,pathlib,datetime,json
D=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(D))
import common758 as C
kind=sys.argv[1];child=sys.argv[2];assert kind in('seeds','tables');assert pathlib.Path(child).name==child and child not in('.','..')
dest=C.G/(child+'_receipts');dest.mkdir(exist_ok=False);rawsave=C.save
C.START=datetime.datetime.now(datetime.timezone.utc);C.END=C.START.timestamp()+900;C.RESEARCH_END=C.END

def saved(n,x,base=None):return rawsave(n,x,dest if base is None else base)
def clock(stage,delivery=False):
 now=datetime.datetime.now(datetime.timezone.utc);z=dict(stage=stage,utc=now.isoformat(),replay_seconds=(now-C.START).total_seconds(),frozen_science_unchanged=True)
 with(dest/'CLOCK.jsonl').open('a')as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True);assert now.timestamp()<C.END;return z
C.save=saved;C.clock=clock
sys.argv=[str(D/('validate758.py'if kind=='seeds'else'rebuild758.py')),child]
import runpy
runpy.run_path(sys.argv[0],run_name='__main__')
