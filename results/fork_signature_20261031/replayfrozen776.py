print('776_FROZEN_REPLAY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import argparse,pathlib,sys,time,os,json
P=pathlib.Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description='Regenerate frozen776 cohort into a new ignored generated directory; never overwrite sealed receipts.')
parser.add_argument('--out',required=True);parser.add_argument('--primary-only',action='store_true');args=parser.parse_args()
sys.path.insert(0,str(P))
import common776 as B
import native776 as N
import low776 as L
import fastlow776 as F
import campaign776 as C
out=pathlib.Path(args.out).resolve();allowed=(P/'generated').resolve();assert out.is_relative_to(allowed)and out!=allowed;assert not out.exists(),'use a fresh output directory';out.mkdir(parents=True);(out/'tmp').mkdir();(out/'cache').mkdir();artifact=out/'receipts';artifact.mkdir()
for module in [B,N,L,F,C]:module.G=out
os.environ.update(TMPDIR=str(out/'tmp'),XDG_CACHE_HOME=str(out/'cache'),EDIT_NAMESPACE='776000000')
started=time.monotonic()
def clock(stage,**kw):
 assert time.monotonic()-started<14400
 if os.getenv('CPU776_PATH'):pathlib.Path(os.environ['CPU776_PATH']).write_text(str(time.process_time()))
 z=dict(stage=stage,replay_seconds=time.monotonic()-started,**kw)
 with(out/'CLOCK.jsonl').open('a')as f:f.write(B.canon(z)+'\n')
 print(B.canon(z),flush=True);return z

def save(name,value,base=None):
 p=(base or artifact)/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def compact(name,value,base=None):
 p=(base or artifact)/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(B.canon(value)+'\n')
C.clock=clock;C.save=save;C.compact=compact
B.child(['node','--single-threaded','--v8-pool-size=1',str(P/'keys776.cjs'),'books','-',str(out/'books.json')],'replay_books')
bb=N.books();alloc=B.load(P/'MAIN_ALLOCATION.json');result={}
for j,m in enumerate(B.PRIMARY):
 result[m]=C.run_cell(m,4096,alloc['primary_draws_per_key'][m],776100000+j*10000000,bb,776200000+j*10000000)
if not args.primary_only:
 for j,m in enumerate(B.REPORT):
  original=P/'generated/main'/m/'metadata.json'
  # Frozen report draw count is committed in the per-arm timing receipt, independent of old bulk.
  t=B.load(P/('TIMING_'+m+'.json'));result[m]=C.run_cell(m,t['keys'],t['draws_per_key'],806100000+j*10000000,bb,806200000+j*10000000)
save('REPLAY_RESULTS.json',{m:{i:{k:v for k,v in q.items()if k not in ['bootstrap','key_hits','heldout_indices']}for i,q in x.items()}for m,x in result.items()});clock('frozen_replay_complete')
