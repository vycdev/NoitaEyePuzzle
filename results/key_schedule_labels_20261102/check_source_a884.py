from source884 import *
from parta884 import *
def check():
 clock('source_replay_before');rows=[];counts=collections.Counter()
 for s in itertools.chain.from_iterable(lines(ROOT/f'results/k0_arc_bridge_20261102/generated/main/part{slot}/sources.jsonl')for slot in (0,1)):
  if s['w']!=0:continue
  text='FSL'if s['mode']=='F4'else'SB3L'
  key=text,s['language']
  if counts[key]>=4:continue
  z=source(s['trial'],s['index'],text);assert z['pt']==s['pt'];assert z['source_hash']==s['source_hash'];assert z['seed']==s['seed'];counts[key]+=1;rows.append(dict(trial=s['trial'],kind=text,index=s['index'],language=s['language'],exact=True))
  if all(counts[t,l]>=4 for t in TEXTS for l in ('en','fi')):break
 assert all(counts[t,l]==4 for t in TEXTS for l in ('en','fi'))
 # Check the public recurrence against a separately written JavaScript implementation.
 js='let s=123456789;let a=[];for(let i=0;i<16;i++){s=(s+0x6D2B79F5)>>>0;let t=Math.imul(s^(s>>>15),s|1);t^=t+Math.imul(t^(t>>>7),t|61);a.push((t^(t>>>14))>>>0);}process.stdout.write(JSON.stringify(a));'
 expected=json.loads(subprocess.check_output(['node','--single-threaded','--v8-pool-size=1','-e',js],text=True));r=Mulberry32(123456789);assert[r.next()for _ in range(16)]==expected
 write(D/'SOURCE_REPLAY.json',dict(passed=True,rows=rows,mulberry32_JS_values=expected));checkpoint('source_replay_complete',rows=len(rows),passed=True)
if __name__=='__main__':check()
