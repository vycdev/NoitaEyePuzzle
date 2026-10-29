import json,sys,os,hashlib,time,itertools,collections,subprocess
from pathlib import Path
from scipy.stats import beta
HERE=Path(__file__).resolve().parent; GEN=HERE/'generated'; HIST=Path('/Users/vycdev/code/NoitaEyePuzzle/results/marathon18_late_resync_20261029')
sys.path.insert(0,str(HIST)); from physical import verify
ARMS=['TB3','RP16','FA16','SR12']
def select(start,n):
 c={'en':0,'fi':0}; ids=[]
 while len(ids)<n:
  l='en' if start%9<3 else 'fi'
  if c[l]<n//2:ids.append(start);c[l]+=1
  start+=1
 return ids
def direct(a,b):
 d=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),None)
 if d is None or d==0:return None
 e=[a[i]==b[i] for i in range(d,min(len(a),len(b),d+65))]; runs=[]; i=1
 while i<len(e):
  if not e[i]: i+=1;continue
  j=i
  while j<len(e) and e[j]:j+=1
  runs.append([i,j-i]);i=j
 return d,e,runs
def stream(a,b):
 d=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),None)
 if d is None or d==0:return None
 out=[]; start=None
 for lag in range(1,65):
  hit=d+lag<min(len(a),len(b)) and a[d+lag]==b[d+lag]
  if hit and start is None:start=lag
  if not hit and start is not None:out.append([start,lag-start]);start=None
 if start is not None:out.append([start,65-start])
 return d,out
def row(q,i,j):
 a,b=q['S'][i],q['S'][j];z=direct(a,b)
 if z is None:return {'trial':q['trial'],'arm':q['id'],'language':q['language'],'i':i,'j':j,'eligible':False}
 d,e,r=z; assert (d,r)==stream(a,b)
 mask=len(e)>=25 and e[:25]==[False]*4+[True]*4+[False]*4+[True]*13
 return {'trial':q['trial'],'arm':q['id'],'language':q['language'],'i':i,'j':j,'eligible':True,'d':d,'opportunities':len(e)-1,'mask_eligible':len(e)>=25,'mask':mask,'strict24':mask and d==24,'extended':mask and len(e)>25 and e[25],'runs':r,'Lmax':max([x[1] for x in r],default=0),'N4':sum(n>=4 for _,n in r),'N8':sum(n>=8 for _,n in r),'returns':sum(e[1:]),'RF_numerator':sum(n for _,n in r if n>=2)}
def controls():
 for n in range(1,12):
  for bits in itertools.product([0,1],repeat=n):
   a=[0,0]+[0]*n;b=[0,1]+list(bits)
   z=direct(a,b);assert (z[0],z[2])==stream(a,b)
 assert direct([0,1],[1,1]) is None and direct([0,0],[0,0]) is None
 for length in [13,17]:
  a=[0]+[0]*80;b=[0]+[1]+[0]*length+[1]* (79-length)
  z=direct(a,b);assert [1,length] in z[2]
  b[8]=1;assert max(n for _,n in direct(a,b)[2])<length
 a=[0]*80;b=[0]+[1]*4+[0]*4+[1]*4+[0]*13+[1]*54
 z=direct(a,b);assert z[1][:25]==[False]*4+[True]*4+[False]*4+[True]*13
 a=[0]*66;b=[0]+[1]*64+[0];assert direct(a,b)[2]==[[64,1]]
 return {'binary_masks':sum(2**n for n in range(1,12)),'boundary_and_plants':'PASS'}
def produce(ids,name):
 job=GEN/(name+'_ids.json');job.write_text(json.dumps(ids));out=GEN/(name+'_packets.jsonl')
 env=dict(os.environ,EDIT_NAMESPACE='285000000',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
 subprocess.run(['node',str(HERE/'producer.cjs'),str(job),str(out)],env=env,check=True)
 return [json.loads(x) for x in out.read_text().splitlines()]
def validate(qs,ids,name):
 assert len(qs)==4*len(ids) and {(q['trial'],q['id']) for q in qs}==set(itertools.product(ids,ARMS))
 for t in ids:
  g=[q for q in qs if q['trial']==t];assert len({q['source_hash'] for q in g})==len({q['base_key_hash'] for q in g})==1
 for q in qs:
  assert verify(q)==1027
  assert all(all(x!=y for x,y in zip(s,s[1:])) for s in q['S'])
 rows=[row(q,i,j) for q in qs for i in range(9) for j in range(i+1,9)]
 p=GEN/(name+'_pairs.jsonl');p.write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in rows));return rows
def interval(k,n):return [0 if k==0 else beta.ppf(.025,k,n-k+1),1 if k==n else beta.ppf(.975,k+1,n-k)]
def aggregate(rows,ids):
 out={}
 for arm in ARMS:
  out[arm]={}
  for lang in ['all','en','fi']:
   x=[r for r in rows if r['arm']==arm and (lang=='all' or r['language']==lang)];ts=sorted(set(r['trial'] for r in x));gs=[[r for r in x if r['trial']==t] for t in ts];n=len(ts)
   ev=sum(any(r.get('Lmax',0)>=13 for r in g) for g in gs);mh=sum(any(r.get('mask',False) for r in g) for g in gs)
   hist=collections.Counter(n for r in x for _,n in r.get('runs',[]))
   out[arm][lang]={'groups':n,'run_groups':ev,'run_ci':interval(ev,n),'mask_groups':mh,'mask_ci':interval(mh,n),'eligible_pairs':sum(r['eligible'] for r in x),'mask_eligible_pairs':sum(r.get('mask_eligible',False) for r in x),'mask_pairs':sum(r.get('mask',False) for r in x),'strict24_pairs':sum(r.get('strict24',False) for r in x),'extended_pairs':sum(r.get('extended',False) for r in x),'max':max((r.get('Lmax',0) for r in x),default=0),'hist':dict(sorted(hist.items())),'N4':sum(r.get('N4',0) for r in x),'N8':sum(r.get('N8',0) for r in x),'returns':sum(r.get('returns',0) for r in x),'RF_numerator':sum(r.get('RF_numerator',0) for r in x),'RF':(sum(r.get('RF_numerator',0) for r in x)/sum(r.get('returns',0) for r in x) if sum(r.get('returns',0) for r in x) else None)}
 return out
def pin(p):
 b=Path(p).read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(n,x): (HERE/n).write_text(json.dumps(x,indent=2)+'\n')
def clock(s):
 with (HERE/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':s,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'elapsed':time.monotonic()-START})+'\n')
def witnesses(qs,rows):
 lookup={(q['trial'],q['id']):q for q in qs}; out=[]
 for r in rows:
  if r.get('Lmax',0)<13 and not r.get('mask'):continue
  q=lookup[r['trial'],r['arm']];i,j=r['i'],r['j'];d=r['d'];k=q['key'];H=k['H'];A=len(k['read'])
  starts=[(d+lag,n) for lag,n in r['runs'] if n>=13]
  for pos,n in starts:
   def state(body,t):
    h=([] if q['id'] in ['TB3','RP16','FA16'] else [A]*H)
    for a in q['pt'][body][:t]:
     if H:h=(h+[a])[-H:]
    return h, q['S'][body][t-1] if t else None
   align=next((t for t in range(d+1,min(len(q['S'][i]),len(q['S'][j]))+1) if state(i,t)[0]==state(j,t)[0]),None) if H else None
   prev=next((t for t in range(d+1,min(len(q['S'][i]),len(q['S'][j]))+1) if state(i,t)[1]==state(j,t)[1]),None)
   x,y=state(i,pos),state(j,pos)
   assert q['S'][i][pos:pos+n]==q['S'][j][pos:pos+n]
   out.append({'trial':q['trial'],'arm':q['id'],'pair':[i,j],'start':pos,'length':n,'plaintext_agreement':[q['pt'][i][t]==q['pt'][j][t] for t in range(pos,pos+n)],'histories':[x[0],y[0]],'history_first_alignment':align,'previous_outputs':[x[1],y[1]],'previous_first_alignment':prev,'guard_compatible_previous':x[1]==y[1], 'note':'Previous-output equality is sufficient for matching guard input when provisional charts agree; full state equality is not inferred.'})
 return out
def main():
 clock('preparation before pins and controls'); ids=select(285100000,64);pilot=select(285010000,8);fixtures=select(285000000,8); replay=ids[:8]
 seal=json.loads((HIST/'STUDY_SEAL.json').read_text());bad=[]
 for p in seal['pins']:
  actual=pin(p['path']);
  if actual!=p:bad.append(actual)
 assert not bad
 save('SELECTORS.json',{'rule':'iterate from starts, trial%9<3 EN else FI, skip excess until balanced','main':ids,'pilot':pilot,'fixtures':fixtures,'replay_main':replay,'arms':ARMS,'edit_namespace':285000000})
 save('PINS.json',{'historical_seal':pin(HIST/'STUDY_SEAL.json'),'mechanisms':pin(HIST/'MECHANISMS.json'),'access':pin(HIST/'ACCESS.json'),'manifest':pin(HIST/'GENERATED_MANIFEST.json'),'historical_pins':seal['pins'],'adapter':pin(HERE/'producer.cjs'),'counters':pin(HERE/'census.py'),'adapter_diff':'New owned I/O driver calls frozen source.packet and encoders.key/engine; no generator edits; omits historical structure/statistic calculations. Chart salt 271000000 retained; BE3 namespace 285000000.'})
 c=controls();save('CONTROLS.json',c);clock('controls checkpoint; before pilot')
 start=time.monotonic();q=produce(pilot,'pilot');rows=validate(q,pilot,'pilot');seconds=time.monotonic()-start
 save('PILOT.json',{'status':'PASS','packets':len(q),'characters':len(q)*1027,'counter_rows':len(rows),'runtime_seconds':seconds,'twice_pilot_forecast_seconds':2*seconds*(64/8+1+8/8),'natural_events':aggregate(rows,pilot)})
 clock('pilot checkpoint')
 # Forecast includes main, comparable independent validation, and eight-group replay.
 forecast=2*seconds*10
 if time.monotonic()-START+forecast+1500>10800:save('STOP.json',{'reason':'twice-pilot forecast exceeds awake cap including delivery reserve','forecast_seconds':forecast});return
 save('PREMAIN_SEAL.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'files':[pin(HERE/x) for x in ['SELECTORS.json','PINS.json','CONTROLS.json','PILOT.json','producer.cjs','census.py']],'forecast_seconds':forecast})
 clock('before main');q=produce(ids,'main');rows=validate(q,ids,'main')
 save('CLOSED_SEAL.json',{'identity_count':len(q),'packets':pin(GEN/'main_packets.jsonl'),'pairs':pin(GEN/'main_pairs.jsonl'),'premain':pin(HERE/'PREMAIN_SEAL.json')});clock('main sealed before aggregation')
 a=aggregate(rows,ids);save('AGGREGATE.json',a)
 disc={}
 for arm in ARMS[1:]:
  disc[arm]={}
  for event in ['run','mask']:
   f=lambda r:r.get('Lmax',0)>=13 if event=='run' else r.get('mask',False)
   tab=collections.Counter((any(f(r) for r in rows if r['trial']==t and r['arm']==arm),any(f(r) for r in rows if r['trial']==t and r['arm']=='TB3')) for t in ids)
   disc[arm][event]={str(k):v for k,v in sorted(tab.items())}
 save('DISCORDANCE.json',disc)
 save('WITNESSES.json',witnesses(q,rows));clock('aggregation checkpoint; before replay')
 independent=[json.loads(x) for x in (GEN/'main_pairs.jsonl').read_text().splitlines()];assert aggregate(independent,ids)==a
 q2=produce(replay,'replay');validate(q2,replay,'replay');orig={(v['trial'],v['id']):v for v in q};assert all(v==orig[v['trial'],v['id']] for v in q2)
 save('VALIDATION.json',{'status':'PASS','physical_packets':len(q),'physical_characters':len(q)*1027,'both_counters_pairs':len(rows),'pair_regeneration':'exact','seed_replay_groups':replay,'seed_replay_packets':len(q2),'witnesses':len(witnesses(q,rows))})
 clock('validation checkpoint')
if __name__=='__main__':
 START=time.monotonic();main()
