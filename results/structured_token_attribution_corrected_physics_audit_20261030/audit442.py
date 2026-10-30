#!/usr/bin/env python3
import json, hashlib, pathlib, itertools, sys, time, math, copy
ROOT=pathlib.Path(__file__).resolve().parent
SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon24_structured_key_late_returns_20261030/generated/pilot_packets.jsonl')
PROD=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/structured_key_dose_frontier_20261030/generated/anatomy_groups.jsonl')
ANA=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane13/results/structured_key_dose_frontier_20261030/ANATOMY.json')
IDS=[406100000,406100001,406100007,406100002,406100008,406100003,406100009,406100004]; ARMS=['K0','OR10','AP10']; FAM=[0,0,0,1,2,1,3,3,3]
FIELDS=['opportunities','returns','same_text_opportunities','same_text_returns','different_text_returns','within_opening_family_returns','cross_opening_family_returns','readbank_agreements','full_deck_disagreements','common_run2_returns']
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def inverse(p):
 q=[0]*len(p)
 for i,v in enumerate(p): q[v]=i
 return q
def check(k,legal=True):
 D=k['deck']; R=k['read']; N=len(D); A=len(R); S=k.get('S',k.get('Q')); tapes=k.get('tapes',k.get('core_pairs'))
 assert sorted(D)==list(range(N)) and sorted(S)==list(range(N)) and len(set(R))==A and all(0<=r<N for r in R) and A<N
 assert len(k['actions'])==len(tapes)==A
 cross=0
 for a,(u,t) in enumerate(zip(k['actions'],tapes)):
  assert len(t)==8 and sorted(u)==list(range(N))
  p=list(range(N))
  for x,y in t:
   assert 0<=x<N and 0<=y<N
   p[x],p[y]=p[y],p[x]
  assert u==[S[x] for x in p]
  if legal: assert all(u[r]!=R[a] for r in R)
  cross+=u[R[a]] in R and u[R[a]]!=R[a]
 return cross
def replay(k,seq,decode=False,face=False,guard=True):
 n=len(k['deck']); R=k['read']; acts=k['actions']; inv=[inverse(u) for u in acts]; D=k['deck'][:]; pos=inverse(D); last=None; out=[]; banks=[]; decks=[]; guards=0
 for v in seq:
  raw=[(pos.index(r) if face else D[r]) for r in R]; decks.append([pos.index(i) for i in range(n)] if face else D[:]); banks.append(raw[:]); bank=raw[:]
  if last in bank:
   assert guard
   spare=next(i for i in range(n) if i not in R); bank[bank.index(last)]=pos.index(spare) if face else D[spare]; guards+=1
  assert len(set(bank))==len(R) and last not in bank
  a=bank.index(v) if decode else v; assert 0<=a<len(R)
  c=bank[a]; out.append(a if decode else c)
  if face: pos=[inv[a][x] for x in pos]
  else: D=[D[x] for x in acts[a]]
  last=c
 return out,banks,decks,guards
def blank(): return dict.fromkeys(FIELDS,0)
def binid(k): return 0 if k<=4 else 1 if k<=8 else 2 if k<=16 else 3 if k<=32 else 4
def reduce_pair(pt,ct,banks,decks,alternate=False):
 bins=[blank() for _ in range(5)]; pairs=[]; wret=[0]*5; wopp=[0]*5
 for i,j in itertools.combinations(range(len(ct)),2):
  n=min(len(ct[i]),len(ct[j])); d=next((t for t in range(n) if ct[i][t]!=ct[j][t]),n); lags=[0]*5
  if 0<d<n:
   eq=[pt[i][t]==pt[j][t] for t in range(d+1,n)]; runs=set(); t=0
   while t<len(eq):
    e=t+1
    while e<len(eq) and eq[e]==eq[t]: e+=1
    if eq[t] and e-t>=2: runs.update(range(d+1+t,d+1+e))
    t=e
   if not alternate:
    positions=range(d+1,min(n,d+65))
   else:
    positions=(d+k for k in range(1,65) if d+k<n)
   for t in positions:
    b=binid(t-d); x=bins[b]; same=pt[i][t]==pt[j][t]; hit=ct[i][t]==ct[j][t]; x['opportunities']+=1; x['same_text_opportunities']+=same
    x['readbank_agreements']+=sum(a==b for a,b in zip(banks[i][t],banks[j][t])); x['full_deck_disagreements']+=sum(a!=b for a,b in zip(decks[i][t],decks[j][t]))
    if hit:
     x['returns']+=1; lags[b]+=1; x['same_text_returns']+=same; x['different_text_returns']+=not same; x['within_opening_family_returns']+=FAM[i]==FAM[j]; x['cross_opening_family_returns']+=FAM[i]!=FAM[j]; x['common_run2_returns']+=t in runs
  pairs.append(dict(i=i,j=j,divergence=d,lag_bins=lags))
 for c in ct:
  for lag in range(1,65):
   b=binid(lag)
   for t in range(lag,len(c)):
    wopp[b]+=1; wret[b]+=c[t]==c[t-lag]
 for x in bins:
  assert x['returns']==x['same_text_returns']+x['different_text_returns']==x['within_opening_family_returns']+x['cross_opening_family_returns']
 return dict(bins=bins,by_pair=pairs,within_body_returns=wret,within_body_opportunities=wopp)
def process(q):
 k=q['key']; A=27 if q['language']=='en' else 30; assert len(k['read'])==A and len(q['pt'])==len(q['S'])==9
 cross=check(k); bs=[]; ds=[]; guards=0
 for p,c in zip(q['pt'],q['S']):
  x,b,d,g=replay(k,p); y,b2,d2,g2=replay(k,p,face=True)
  assert x==y==c and b==b2 and d==d2 and g==g2==0
  assert replay(k,c,True)[0]==p and replay(k,c,True,True)[0]==p
  bs.append(b); ds.append(d); guards+=g
 a=reduce_pair(q['pt'],q['S'],bs,ds); b=reduce_pair(q['pt'],q['S'],bs,ds,True); assert a==b
 return dict(id=q['id'],trial=q['trial'],A=A,**a),dict(id=q['id'],trial=q['trial'],cross_reader_actions=cross,guards=guards,banks=bs,decks=ds)
def validate(rows,ids=IDS):
 assert len(rows)==len(ids)*3
 assert {(q['id'],q['trial']) for q in rows}==set(itertools.product(ARMS,ids))
 for q in rows:
  assert set(q)=={'id','trial','language','pt','key','S'} and q['language']==('en' if q['trial'] in [406100000,406100007,406100008,406100009,442000000] else 'fi')
def export():
 assert SRC.stat().st_size==2666414 and sha(SRC)=='bb52df0d9ee882f59389e52fa8f90c04cb87e387ed64913a061bc9e0d070bf12'
 rows=[]
 with SRC.open() as f:
  for line in f:
   q=json.loads(line)
   if q['id'] in ARMS and q['trial'] in IDS: rows.append({k:q[k] for k in ['id','trial','language','pt','key','S']})
 validate(rows); return rows
def compare(own,prod):
 errors=[]; unavailable=[]
 def walk(a,b,path):
  if isinstance(a,dict):
   for k,v in a.items():
    if k not in b: unavailable.append(path+'/'+k)
    else: walk(v,b[k],path+'/'+k)
  elif isinstance(a,list):
   if len(a)!=len(b): errors.append([path,'length',len(a),len(b)])
   else:
    for i,(x,y) in enumerate(zip(a,b)): walk(x,y,path+'/'+str(i))
  elif isinstance(a,(int,float)) and isinstance(b,(int,float)):
   if abs(a-b)>1e-9: errors.append([path,a,b])
  elif a!=b: errors.append([path,a,b])
 walk(own,prod,''); return dict(errors=errors,unavailable=unavailable)
def pool(rows):
 out={}
 for arm in ARMS:
  rs=[r for r in rows if r['id']==arm]; bins=[]
  for j in range(5):
   z={f:sum(r['bins'][j][f] for r in rs) for f in FIELDS}; z['mean_readbank_agreement_fraction']=sum(r['bins'][j]['readbank_agreements']/r['A'] for r in rs)/z['opportunities']; z['mean_deck_disagreement']=z['full_deck_disagreements']/z['opportunities']; bins.append(z)
  out[arm]=dict(groups=len(rs),S2_total=sum(x['returns'] for x in bins[:4]),bins=bins,within_body_returns=[sum(r['within_body_returns'][j] for r in rs) for j in range(5)])
 return out
def render(cells,status):
 lines=['Status: '+status]
 for arm in ARMS:
  c=cells[arm]; lines.append(f"{arm}: S2 {c['S2_total']}, bins {[b['returns'] for b in c['bins']]}, run2 {sum(b['common_run2_returns'] for b in c['bins'][:4])}, bank {[round(b['mean_readbank_agreement_fraction'],6) for b in c['bins']]}")
  if arm!='K0':
   a=c['bins'][:4]; k=cells['K0']['bins'][:4]; dif=lambda f:sum(x[f]-y[f] for x,y in zip(a,k))
   lines.append(f"{arm} excess {dif('returns')} = {dif('same_text_returns')} + {dif('different_text_returns')}; family {dif('within_opening_family_returns')} + {dif('cross_opening_family_returns')}")
 return '\n'.join(lines)+'\n'
def reduce_indicators(pt,ct,banks,decks):
 result=dict(bins=[blank() for _ in range(5)],by_pair=[],within_body_returns=[0]*5,within_body_opportunities=[0]*5)
 for i in range(len(ct)):
  for j in range(i+1,len(ct)):
   n=min(len(ct[i]),len(ct[j])); d=0
   while d<n and ct[i][d]==ct[j][d]: d+=1
   lagbins=[0]*5
   if d and d<n:
    for k in range(1,65):
     t=d+k
     if t>=n: continue
     b=binid(k); z=result['bins'][b]; eq=int(pt[i][t]==pt[j][t]); hit=int(ct[i][t]==ct[j][t]); f=int(FAM[i]==FAM[j]);
     prev=int(t>d+1 and pt[i][t-1]==pt[j][t-1]); nxt=int(t+1<n and pt[i][t+1]==pt[j][t+1]); run=eq*int(bool(prev or nxt))
     indicators=[1,hit,eq,eq*hit,(1-eq)*hit,f*hit,(1-f)*hit,sum(banks[i][t][a]==banks[j][t][a] for a in range(len(banks[i][t]))),sum(decks[i][t][a]!=decks[j][t][a] for a in range(len(decks[i][t]))),hit*run]
     for name,value in zip(FIELDS,indicators): z[name]+=value
     lagbins[b]+=hit
   result['by_pair'].append(dict(i=i,j=j,divergence=d,lag_bins=lagbins))
 for lag in range(1,65):
  b=binid(lag)
  for c in ct:
   result['within_body_opportunities'][b]+=max(0,len(c)-lag)
   result['within_body_returns'][b]+=sum(c[t]==c[t-lag] for t in range(lag,len(c)))
 return result
# Replace the second route with the independent indicator implementation.
def process(q):
 k=q['key']; A=27 if q['language']=='en' else 30; assert len(k['read'])==A and len(q['pt'])==len(q['S'])==9
 cross=check(k); bs=[]; ds=[]; guards=0
 for p,c in zip(q['pt'],q['S']):
  x,b,d,g=replay(k,p); y,b2,d2,g2=replay(k,p,face=True)
  assert x==y==c and b==b2 and d==d2 and g==g2==0
  assert replay(k,c,True)[0]==p and replay(k,c,True,True)[0]==p
  bs.append(b); ds.append(d); guards+=g
 a=reduce_pair(q['pt'],q['S'],bs,ds); b=reduce_indicators(q['pt'],q['S'],bs,ds); assert a==b
 return dict(id=q['id'],trial=q['trial'],A=A,**a),dict(id=q['id'],trial=q['trial'],cross_reader_actions=cross,guards=guards,banks=bs,decks=ds)
def route(rows,dir):
 dir.mkdir(parents=True,exist_ok=False); dump(dir/'export.json',rows)
 inp=json.loads((dir/'export.json').read_text()); results=[process(q) for q in inp]; tables=[x[0] for x in results]; states=[x[1] for x in results]
 dump(dir/'tables.json',tables); dump(dir/'states.json',states); return tables,states
def fakekey(A,invalid=False):
 n=83; S=list(range(1,n))+[0]; R=list(range(0,2*A,2)); tape=[(0,1),(5,7),(5,7),(6,9),(6,9),(10,11),(10,11),(12,13)]
 # Last pair is cancelled by duplicate swap already? 8 entries: preserve nontrivial tape.
 tapes=[[(5,7),(5,7),(6,9),(6,9),(10,11),(10,11),(12,13),(12,13)] for _ in R]; tapes[0]=tape[:]
 if invalid: tapes[0]=[(2,82)]+[(3,4)]*7
 actions=[]
 for t in tapes:
  p=list(range(n))
  for x,y in t:p[x],p[y]=p[y],p[x]
  actions.append([S[x] for x in p])
 return dict(deck=list(range(n)),read=R,S=S,tapes=tapes,actions=actions)
def dev():
 k=fakekey(27); assert check(k)>0 and k['actions'][0][k['read'][0]]==k['read'][1]
 bad=fakekey(27,True); assert all(bad['actions'][a][r]!=r for a,r in enumerate(bad['read'])); assert any(bad['actions'][0][r]==bad['read'][0] for r in bad['read'])
 try: check(bad); assert False
 except AssertionError: pass
 # Deliberately illegal machine triggers canonical previous-face substitution, both engines agree.
 enc=replay(bad,[0,0,1],guard=True); alt=replay(bad,[0,0,1],face=True,guard=True); assert enc==alt
 # Force guard by emitting action 0 then reader whose raw face becomes previous face.
 action=bad['actions'][0]; reader=bad['read'].index(action.index(bad['read'][0])); enc=replay(bad,[0,reader]); assert enc[3]==1 and replay(bad,[0,reader],face=True)==enc
 # Independent handwritten pair table: fork at 1; returns at lags 1, 8, 9, 32, 33; run at 2/3, clipped at d.
 n=70; p=[[0]*n,[0]*n]; c=[[0]*n,[0]*n]; c[1]=[1]*n; c[1][0]=0
 for lag in [1,8,9,32,33]: c[1][1+lag]=0
 p[1]=[1]*n
 for t in [1,2,3,9,10,33,34]:p[1][t]=0
 banks=[[[0]*27 for _ in range(n)] for _ in range(2)]; decks=[[[0]*83 for _ in range(n)] for _ in range(2)]
 h=reduce_pair(p,c,banks,decks); h2=reduce_indicators(p,c,banks,decks); assert h==h2
 assert [x['returns'] for x in h['bins']]==[1,1,1,1,1] and [x['common_run2_returns'] for x in h['bins']]==[1,1,1,1,1]
 # Noneligible no-prefix, identical, and truncation pairs.
 for left,right in [([0,0],[1,0]),([0,0],[0,0]),([0],[0,1])]:
  B=[[[0]*27 for _ in s] for s in [left,right]]; D=[[[0]*83 for _ in s] for s in [left,right]]
  z=reduce_pair([left,right],[left,right],B,D); assert sum(x['opportunities'] for x in z['bins'])==0 and z==reduce_indicators([left,right],[left,right],B,D)
 rows=[]
 for arm in ARMS:
  for trial,lang,A in [(442000000,'en',27),(442000001,'fi',30)]:
   key=fakekey(A); pt=[[0,1]+[(i+j*3)%A for i in range(72)] for j in range(9)]; ct=[replay(key,p)[0] for p in pt]
   rows.append(dict(id=arm,trial=trial,language=lang,pt=pt,key=key,S=ct))
 validate(rows,[442000000,442000001]); import tempfile
 with tempfile.TemporaryDirectory(dir=ROOT/'generated') as td:
  td=pathlib.Path(td); tables,states=route(rows,td/'one'); again,states2=route(json.loads((td/'one/export.json').read_text()),td/'empty'); assert tables==again and states==states2
  producer=copy.deepcopy(tables); dump(td/'producer_schema.json',producer); producer=json.loads((td/'producer_schema.json').read_text()); assert not any(compare(a,b)['errors'] for a,b in zip(tables,producer)); cells=pool(tables); dump(td/'producer_pooled.json',copy.deepcopy(cells)); assert all(not compare(cells[a],json.loads((td/'producer_pooled.json').read_text())[a])['errors'] for a in ARMS); text=render(cells,'PASS'); assert text==render(pool(again),'PASS'); changed=copy.deepcopy(producer[0]); changed['bins'][0]['returns']+=1; mismatch=compare(tables[0],changed); assert mismatch['errors'] and render(cells,'DISCREPANCY').startswith('Status: DISCREPANCY')
  faults={}
  for name in ['missing','duplicate','trial','language','pt','key','state','count','report','normalization']:
   try:
    rr=copy.deepcopy(rows); tt=copy.deepcopy(tables); ss=copy.deepcopy(states)
    if name=='missing': rr.pop()
    if name=='duplicate': rr[1]=rr[0]
    if name=='trial': rr[0]['trial']+=1
    if name=='language': rr[0]['language']='fi'
    if name=='pt': rr[0]['pt'][0][3]=(rr[0]['pt'][0][3]+1)%27
    if name=='key': rr[0]['key']['actions'][0][0]=rr[0]['key']['actions'][0][1]
    if name in ['missing','duplicate','trial','language','pt','key']:
     dump(td/'fault.json',rr); reread=json.loads((td/'fault.json').read_text()); validate(reread,[442000000,442000001]); [process(q) for q in reread]
    elif name=='state':
     ss[0]['banks'][0][0][0]+=1; dump(td/'fault.json',ss); assert json.loads((td/'fault.json').read_text())==states
    elif name=='count':
     tt[0]['bins'][0]['returns']+=1; dump(td/'fault.json',tt); assert not compare(json.loads((td/'fault.json').read_text())[0],producer[0])['errors']
    elif name=='report':
     (td/'report.txt').write_text(text+'fault\n'); assert (td/'report.txt').read_text()==render(cells,'PASS')
    else:
     wrong=sum(r['bins'][0]['readbank_agreements'] for r in tables if r['id']=='K0')/(27*sum(r['bins'][0]['opportunities'] for r in tables if r['id']=='K0')); assert abs(wrong-cells['K0']['bins'][0]['mean_readbank_agreement_fraction'])<1e-12
    faults[name]='NOT_REJECTED'
   except (AssertionError,ValueError,IndexError): faults[name]='REJECTED'
  assert all(v=='REJECTED' for v in faults.values()),faults
  branches={s:render(cells,s).startswith('Status: '+s) for s in ['PASS','PILOT_STOP','DISCREPANCY','INCOMPLETE']}; assert all(branches.values())
  dump(ROOT/'DEVELOPMENT.json',dict(status='PASS',seed_namespace='442000000+',cross_reader_legal=True,illegal_no_fixed_own=True,guard=enc[3],hand_bins=[1,1,1,1,1],noneligible=True,mixed_A=True,faults=faults,branches=branches,full_disk_rebuild=True))
if __name__=='__main__':
 if sys.argv[1]=='dev': dev()
def producer_rows(ids):
 out=[]
 assert PROD.stat().st_size==81314 and sha(PROD)=='311d3d58def84fe0bd199b07e15a5744de9d0a85e0774102146e4e5dc7fec24e'
 with PROD.open() as f:
  for line in f:
   x=json.loads(line)
   if x['id'] in ARMS and x['trial'] in ids: out.append(x)
 assert len(out)==3*len(ids) and {(x['id'],x['trial']) for x in out}==set(itertools.product(ARMS,ids))
 return {(x['id'],x['trial']):x for x in out}
def comparisons(tables,ids,pooled=False):
 prod=producer_rows(ids); group={f"{r['id']}/{r['trial']}":compare(r,prod[r['id'],r['trial']]) for r in tables}; result={'groups':group}
 if pooled:
  ana=json.loads(ANA.read_text()); result['pooled']={arm:compare(pool(tables)[arm],ana['cells'][arm]) for arm in ARMS}
  own=pool(tables); ex={arm:{f:[own[arm]['bins'][j][f]-own['K0']['bins'][j][f] for j in range(5)] for f in ['returns','same_text_returns','different_text_returns','within_opening_family_returns','cross_opening_family_returns']} for arm in ARMS[1:]}
  result['excess']=compare(ex,ana['excess_over_K0']); result['producer_groups_sha256']=sha(PROD)
 return result
def failures(comp):
 return sum(len(x['errors']) for x in comp['groups'].values())+sum(len(x['errors']) for x in comp.get('pooled',{}).values())+len(comp.get('excess',{}).get('errors',[]))
def main(stage):
 gen=ROOT/'generated'; now=time.time(); rows=export(); chosen=[r for r in rows if stage!='pilot' or r['trial'] in IDS[:2]]
 dest=gen/stage; tables,states=route(chosen,dest)
 # Seal all own state and table bytes before any corresponding producer values are opened.
 seal={n:{'bytes':(dest/n).stat().st_size,'sha256':sha(dest/n)} for n in ['export.json','tables.json','states.json']}; dump(ROOT/(stage.upper()+'_SEAL.json'),seal)
 measure=time.time()-now
 comp=comparisons(tables,IDS[:2] if stage=='pilot' else IDS,stage!='pilot'); dump(dest/'comparison.json',comp)
 status='DISCREPANCY' if failures(comp) else 'PASS'; cells=pool(tables); prose=render(cells,status); (dest/'report.txt').write_text(prose)
 if stage=='pilot':
  forecast=2*(measure*4+(time.time()-now-measure)*4)+900; remaining=10800-(time.time()-START)
  dump(ROOT/'PILOT_RESULT.json',dict(status=status,records=len(tables),differences=failures(comp),elapsed=time.time()-now,estimated_remaining_seconds=forecast,remaining_cap_seconds=remaining,forecast_pass=forecast<remaining,comparison=comp))
  assert status=='PASS' and forecast<remaining
 else:
  rebuilt=gen/'rebuild'; tables2,states2=route(export(),rebuilt); comp2=comparisons(tables2,IDS,True); (rebuilt/'report.txt').write_text(render(pool(tables2), 'DISCREPANCY' if failures(comp2) else 'PASS')); dump(rebuilt/'comparison.json',comp2)
  assert tables==tables2 and states==states2 and comp==comp2 and prose==(rebuilt/'report.txt').read_text()
  lang={arm:{lang:[sum(r['bins'][j]['readbank_agreements']/r['A'] for r in tables if r['id']==arm and (r['A']==27)==(lang=='en'))/sum(r['bins'][j]['opportunities'] for r in tables if r['id']==arm and (r['A']==27)==(lang=='en')) for j in range(5)] for lang in ['en','fi']} for arm in ARMS}
  dump(ROOT/'RESULT.json',dict(status=status,records=len(tables),differences=failures(comp),elapsed=time.time()-now,cells=cells,per_language_bank=lang,cross_reader_actions={f"{x['id']}/{x['trial']}":x['cross_reader_actions'] for x in states},guards=sum(x['guards'] for x in states),rebuild='PASS',comparison=comp))
START=1793328318 # 2026-10-30 02:45:18 UTC
if __name__=='__main__' and sys.argv[1] in ['pilot','full']: main(sys.argv[1])
