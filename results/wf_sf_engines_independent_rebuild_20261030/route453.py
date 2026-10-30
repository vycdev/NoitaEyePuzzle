"""Serialized independent replay, shared detector/counter, consumer audit and report."""
import copy, hashlib, importlib.util, itertools, json, os, pathlib, statistics, subprocess, sys
from engine453 import actions, check, deck_encode, location_decode, lags
HERE=pathlib.Path(__file__).resolve().parent
GEN=HERE/'generated'
OLD=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon26_return_timing_20261030')
def load(path):
 spec=importlib.util.spec_from_file_location(path.stem,path); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
C=load(OLD/'counters426.py'); TRI=load(OLD/'triangle419.py')
FLOORS={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
def dump(path,obj): path.write_text(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def pin(path):
 b=path.read_bytes(); return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def score(q,h):
 z=C.packet_score({'S':q['ct']},h)
 t=TRI.triangle_audit({'S':q['ct'],'H':h})
 assert t['best']==z['triangle_agreements'] and t['bad']*6==z['triangle_failures']
 v={k:z[k] for k in ['S2','E8','lag_counts','opportunities','counts','passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','hits','joint']}
 return v
def build(selectors,path):
 rows=[]
 for s in selectors:
  family=s['id'][:2]; A=int(s['id'][2]); B=int(s['id'][3]); act=actions(family,A,B,s['choices']);check(act)
  ct=deck_encode(s['pt'],act,s['alpha'],s['beta'])
  assert location_decode(ct,act,s['alpha'],s['beta'])==s['pt']
  assert all(all(x!=y for x,y in zip(row,row[1:])) for row in ct)
  # Fixed global face relabeling must commute with every update.
  sigma=lambda x:(17*x+9)%83
  assert deck_encode(s['pt'],act,(17*s['alpha'])%83,(17*s['beta']+9)%83)==[[sigma(x) for x in row] for row in ct]
  rows.append(dict(id=s['id'],trial=s['trial'],language=s['language'],pt=s['pt'],alpha=s['alpha'],beta=s['beta'],choices=s['choices'],actions=act,ct=ct,lags=lags(ct)))
 dump(path,rows)
 return rows
def detect(rows,prefix):
 inp=GEN/(prefix+'_detector_input.json');out=GEN/(prefix+'_H.json');dump(inp,rows)
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(HERE/'detect453.cjs'),str(inp),str(out)],check=True,env={**os.environ,'UV_THREADPOOL_SIZE':'1'})
 return json.loads(out.read_text())
def attach(rows,H):
 for q,h in zip(rows,H):
  q['H']=h; q['score']=score(q,h)
  assert q['lags']==q['score']['lag_counts']
 return rows
def audit(rows,selectors,expected):
 assert len(rows)==len(selectors)==len(expected)
 seen=set()
 for q,s,(arm,trial) in zip(rows,selectors,expected):
  assert (q['id'],q['trial'])==(s['id'],s['trial'])==(arm,trial)
  assert (arm,trial) not in seen;seen.add((arm,trial))
  assert all(q[k]==s[k] for k in ('language','pt','alpha','beta','choices'))
  act=actions(arm[:2],int(arm[2]),int(arm[3]),s['choices']);check(act)
  assert q['actions']==act
  assert q['ct']==deck_encode(s['pt'],act,s['alpha'],s['beta'])
  assert location_decode(q['ct'],act,s['alpha'],s['beta'])==s['pt']
  assert q['lags']==lags(q['ct'])
  calc=score(q,q['H']);assert q['score']==calc
  z=q['score']; hits={k:z[k]>=v and not(k=='closures' and z['closure_status']=='UNKNOWN') and not(k=='triangle_agreements' and z['triangle_failures']) for k,v in FLOORS.items()}
  assert z['hits']==hits and z['joint']==all(hits.values())
 return True
def report(rows):
 lines=['| Arm | E8 | S2 | Triangle | Joint |','|---|---:|---:|---:|---:|']
 for arm in sorted({r['id'] for r in rows}):
  group=[r['score'] for r in rows if r['id']==arm]
  med=lambda k:statistics.median(q[k] for q in group)
  lines.append(f"| {arm} | {med('E8'):.9f} | {med('S2'):g} | {med('triangle_agreements'):g} | {sum(q['joint'] for q in group)}/{len(group)} |")
 return '\n'.join(lines)+'\n'
def artificial():
 lengths=C.LENGTHS; prefix=C.PREFIX; pair={};j=0
 for a in range(9):
  for b in range(a+1,9):pair[a,b]=prefix[j];j+=1
 pt=[[] for _ in lengths]
 for t in range(max(lengths)):
  groups=[]
  for a in range(9):
   if t>=lengths[a]: continue
   for group in groups:
    b=group[0]; d=pair[min(a,b),max(a,b)]
    if t<d:group.append(a);break
   else:groups.append([a])
  for k,g in enumerate(groups):
   for a in g:pt[a].append((t*11+k*3)%27)
 return pt
def rehearsal():
 p=artificial(); sels=[]
 for i,arm in enumerate(['WF00','WF11','SF11']):
  sels.append(dict(id=arm,trial=453000000+i,language='artificial',pt=p,alpha=7+i,beta=11,choices=[0,1,2]+[1+(j%2) for j in range(24)]))
 rows=build(sels,GEN/'rehearsal_physical.json'); rows=attach(rows,detect(rows,'rehearsal'));dump(GEN/'rehearsal_scored.json',rows)
 expected=[(s['id'],s['trial']) for s in sels];audit(rows,sels,expected)
 text=report(rows);(GEN/'rehearsal_report.md').write_text(text)
 # Faults pass through the same consumers, after reserialization/rehashing.
 failures={}
 for label in ['geometry','deck','S','triangle_support','UNKNOWN','floor_conflict','missing','duplicate','wrong_arm','report']:
  z=copy.deepcopy(rows); ss=copy.deepcopy(sels); output=text
  if label=='geometry':z[0]['actions'][1][0]=(z[0]['actions'][1][0]+1)%83
  if label=='deck':z[0]['alpha']=1
  if label=='S':z[0]['ct'][0][30]=(z[0]['ct'][0][30]+1)%83
  if label=='triangle_support':z[0]['score']['triangle_agreements']+=1
  if label=='UNKNOWN':z[0]['score']['closure_status']='UNKNOWN';z[0]['score']['hits']['closures']=True
  if label=='floor_conflict':z[0]['score']['triangle_failures']+=1
  if label=='missing':z.pop()
  if label=='duplicate':z[-1]=copy.deepcopy(z[0])
  if label=='wrong_arm':z[0]['id']='WF11'
  if label=='report':output+='wrong\n'
  tmp=GEN/('fault_'+label+'.json');dump(tmp,z);pin(tmp);z=json.loads(tmp.read_text())
  try:
   audit(z,ss,expected);assert output==report(z)
  except (AssertionError,ValueError,KeyError,IndexError):failures[label]=True
  else:raise AssertionError('fault accepted '+label)
 assert len(failures)==10
 # Full empty-storage rebuild exercises serialization, independent construction, scoring and prose.
 rebuild=GEN/'empty_rebuild';rebuild.mkdir(exist_ok=True)
 rr=build(json.loads(json.dumps(sels)),rebuild/'physical.json');rr=attach(rr,detect(rr,'rebuild'));audit(rr,sels,expected)
 assert rr==rows and report(rr)==text
 dump(HERE/'REHEARSAL.json',dict(status='PASS',artificial_records=3,namespace=453000000,faults_rejected=failures,empty_rebuild=True,shared='historical detector and scalar/graph counter; separate triangle support and floor audit'))
if __name__=='__main__':
 if sys.argv[1]=='rehearsal':rehearsal()
