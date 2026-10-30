#!/Users/vycdev/eyeloop/venv/bin/python
"""Independent, bounded pre-main authentication and physical pilot for step 677."""
import collections, datetime, hashlib, itertools, json, pathlib, time
ROOT=pathlib.Path(__file__).resolve().parent
OLD=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/r6_fixed_strength_delay_sweep_20261030')
OUT=ROOT/'generated'
ARMS=['K0']+[f'R_6_{i}' for i in range(1,6)]
def utc(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def dump(name,v): (ROOT/name).write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
def loadlines(p):
 with p.open() as f:return [json.loads(s) for s in f if s.strip()]
def lag(bodies):
 n=[0]*64; d=[0]*64
 for left,right in itertools.combinations(bodies,2):
  limit=min(len(left),len(right)); split=next((i for i in range(limit) if left[i]!=right[i]),None)
  if split is None or split==0:continue
  for offset in range(1,min(64,limit-split-1)+1):
   d[offset-1]+=1;n[offset-1]+=left[split+offset]==right[split+offset]
 return n,d
def corner(x):
 return (x['passages']>=18 and x['extras']>=13 and x['closures']>=69 and x['closure_status']!='UNKNOWN' and x['noncommuting']>=119 and x['triangle_agreements']>=25 and x['triangle_failures']==0 and x['doubles']==0 and 45<=x['S2']<=95 and x['early'] is not None and x['late'] is not None and x['early']<=6/144 and x['late']>=8/144)
def transducer(key, seq, inverse=False, decode=False, mutation=None):
 deck=key['deck'][:]; positions=[0]*83
 for i,v in enumerate(deck):positions[v]=i
 queue=[None]*key['d']; last=None; result=[]; g=s=0
 for item in seq:
  shift=0 if key['kind']=='K0' or mutation=='omit_history' else sum(a+1 for a in queue if a is not None)
  sites=[2*((a+shift)%41) if key['kind']=='RAIL' else key['read'][(a+shift)%len(key['read'])] for a in range(len(key['read']))]
  if key['guard'] and last is not None:
   place=positions[last] if inverse else deck.index(last)
   if place in sites: sites[sites.index(place)]=key['spare'];g+=1
  # Premature commit is evaluated with the oldest queued input, before emission.
  if mutation=='premature' and queue:
   old=queue[0]; update=key['S'] if old is None else key['actions'][old]
   if inverse: positions=[{v:i for i,v in enumerate(update)}[v] for v in positions]
   else: deck=[deck[i] for i in update]
  if inverse:
   if decode: token=sites.index(positions[item]); card=item
   else: token=item;card=positions.index(sites[token])
  else:
   if decode:card=item;token=sites.index(deck.index(card))
   else:token=item;card=deck[sites[token]]
  result.append(token if decode else card);s+=int(key['guard'] and sites[token]==key['spare'])
  if mutation!='premature':
   old=(queue.pop(0) if queue else token)
   if mutation=='queue_off_one' and queue: old=queue[0]
   update=key['S'] if old is None else key['actions'][old]
   if inverse:
    inv=[0]*83
    for i,v in enumerate(update):inv[v]=i
    positions=[inv[v] for v in positions]
   else:deck=[deck[i] for i in update]
  elif queue:queue.pop(0)
  if key['d']:queue.append(token)
  last=card
 return result,g,s

def preflight():
 h,o=lag([[0,1,2,3,4,5],[0,1,9,3,4]]);assert h[:4]==[1,1,0,0] and o[:4]==[1,1,0,0]
 assert lag([[1,2],[1,2]])==([0]*64,[0]*64)
 a=list(range(68));b=a[:];b[1]=-1;h,o=lag([a,b]);assert all(o[k-1]==h[k-1]==1 for k in (1,4,5,8,16,64))
 x=dict(passages=18,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,doubles=0,S2=45,early=6/144,late=8/144)
 assert corner(x) and corner(dict(x,S2=95))
 for changes in [dict(S2=44),dict(S2=96),dict(early=7/144),dict(late=7/144),dict(triangle_agreements=24),dict(triangle_failures=1),dict(closure_status='UNKNOWN')]:assert not corner(dict(x,**changes))
 return {'lag_expected':'PASS','corner_boundaries':'PASS','utc':utc()}

def main():
 start=time.monotonic();rec={'start_utc':utc(),'stage':'authentication'}
 manifest=json.loads((OLD/'GENERATED_MANIFEST.json').read_text())['files'];bad=[];checked=0
 for e in manifest:
  rel=e['path'].split('r6_fixed_strength_delay_sweep_20261030/',1)[1];p=OLD/rel
  if not p.is_file() or p.stat().st_size!=e['bytes'] or digest(p)!=e['sha256']:bad.append(rel)
  checked+=1
 rec.update(manifest_files=checked,manifest_failures=bad,seconds=time.monotonic()-start);dump('AUTH_CHECKPOINT.json',rec)
 if bad: return
 t=time.monotonic(); control=preflight();dump('PRECHECK_CHECKPOINT.json',control)
 packets=loadlines(OLD/'generated/main/packets.jsonl');scores=loadlines(OLD/'generated/main/scores.jsonl');jobs=json.loads((OLD/'generated/main/jobs.json').read_text())
 assert len(packets)==len(scores)==len(jobs)==384
 ps={(p['trial'],p['id']):p for p in packets};rs={(p['trial'],p['id']):p for p in scores};assert len(ps)==len(rs)==384
 trials=sorted(set(t for t,_ in ps));assert len(trials)==64 and all((t,a) in ps for t in trials for a in ARMS)
 errors=[]
 for trial in trials:
  pp=[ps[trial,a] for a in ARMS];base=pp[0]
  for p in pp:
   if p['pt']!=base['pt'] or p['book']!=base['book'] or p['key']['deck']!=base['key']['deck']:errors.append([trial,p['id'],'source/deck'])
  rails=pp[1:]
  for p in rails:
   k=p['key'];r=rails[0]['key'];
   if k['tapes']!=r['tapes'] or k['actions']!=r['actions'] or k['d']!=int(p['id'][-1]):errors.append([trial,p['id'],'action/delay'])
   for tape in k['tapes']:
    flat=[v for pair in tape for v in pair]
    if len(tape)!=6 or len(set(flat))!=12 or any((a in range(0,82,2)) != (b in range(0,82,2)) for a,b in tape):errors.append([trial,p['id'],'tape'])
 rec={'utc':utc(),'blocks':len(trials),'packets':len(packets),'sharing_errors':errors,'languages':dict(collections.Counter(ps[t,'K0']['language'] for t in trials)),'books':sorted({ps[t,'K0']['book']['id'] for t in trials}),'seconds':time.monotonic()-t}
 dump('CENSUS_CHECKPOINT.json',rec)
 if errors:return
 # Select the earliest four per language, without looking at results.
 selected=[]
 for lang in ('en','fi'):selected.extend([t for t in trials if ps[t,'K0']['language']==lang][:4])
 t=time.monotonic();fails=[];mut={k:0 for k in ('queue_off_one','premature','omit_history')}; chars=0
 for trial in selected:
  for arm in ARMS:
   p=ps[trial,arm];k=p['key'];h,o=lag(p['S']);r=rs[trial,arm]
   if h!=r['lag_counts'] or o!=r['opportunities']:fails.append([trial,arm,'lag'])
   for plain,cipher in zip(p['pt'],p['S']):
    chars+=len(plain)
    if transducer(k,plain)[0]!=cipher or transducer(k,plain,True)[0]!=cipher or transducer(k,cipher,False,True)[0]!=plain or transducer(k,cipher,True,True)[0]!=plain:fails.append([trial,arm,'physical'])
    if arm!='K0':
     for m in mut:mut[m]+=transducer(k,plain,mutation=m)[0]!=cipher
 rec={'utc':utc(),'trials':selected,'packets':48,'characters':chars,'failures':fails,'mutations_detected_message_counts':mut,'seconds':time.monotonic()-t,'scope':'physical and lag pilot only; graph, instruments, exporters and runtime gate not completed'}
 dump('PILOT_CHECKPOINT.json',rec)
if __name__=='__main__':main()
