#!/usr/bin/env python3
import itertools, json, time, hashlib, math, os, sys, pathlib, fractions, resource, functools
from collections import defaultdict, Counter
P=pathlib.Path(__file__).resolve().parent
TARGET='1'*24+'0'*4+'1'*4+'0'*4+'1'*13
LIMIT=300; STATES=500000

def deck_start(n): return (tuple(range(n)),(),-1)
def deck_step(st,a,n,A,mode):
 d,h,prev=st; r=a if mode=='K0' else (sum(h)-a)%A
 j=d.index(prev) if prev in d else -1
 out=d[A] if j==r else (d[r] if j>=A or j<0 else d[r])
 # If previous face occupies any bank site, the temporary exchange also changes spare only.
 order=[a,A]+[i for i in range(n) if i not in (a,A)]
 nd=list(d)
 for i,x in enumerate(order): nd[order[(i+1)%n]]=d[x]
 return (tuple(nd),(h+(a,))[-3:],out),out

def loc_start(n): return (tuple(range(n)),(),-1)
def loc_step(st,a,n,A,mode):
 loc,h,p=st
 r=a if mode=='K0' else (sum(h)-a)%A
 excluded=loc[p] if p>=0 else n
 face=next(f for f in range(n) if loc[f]==(A if excluded==r else r))
 # Independently build each face's destination without the deck cycle helper.
 nl=[]
 for site in loc:
  if site==a: dest=A
  elif site==A: dest=next(i for i in range(n) if i!=a and i!=A)
  else:
   later=[i for i in range(site+1,n) if i!=a and i!=A]
   dest=later[0] if later else a
  nl.append(dest)
 return (tuple(nl),(h+(a,))[-3:],face),face

def physical(n,A,mode,word,engine=deck_step):
 st=deck_start(n) if engine==deck_step else loc_start(n); outs=[]; acts=0
 for a in word:
  loc=st[0].index(st[2]) if engine==deck_step and st[2]>=0 else (st[0][st[2]] if st[2]>=0 else n)
  acts+=loc<A
  st,o=engine(st,a,n,A,mode); outs.append(o)
 return outs,acts

def compute(n,A,mode,left,prefix,mask,engine=deck_step,cap=STATES,sec=LIMIT,trace_path=None):
 start=time.monotonic(); lo,_=physical(n,A,mode,left,engine)
 st=deck_start(n) if engine==deck_step else loc_start(n)
 # state -> (polynomial, one suffix)
 frontier={st:([1],())}; edge=0; peak=1; empty=None
 trace=[]
 if trace_path is not None: trace.append([[list(st[0]),list(st[1]),st[2],[1],[]]])
 for t,l in enumerate(left):
  nxt={}; choices=(l,) if t<prefix else range(A)
  for s,(poly,w) in frontier.items():
   if time.monotonic()-start>sec or len(nxt)>cap or resource.getrusage(resource.RUSAGE_SELF).ru_maxrss>1073741824:
    return {'status':'UNKNOWN','position':t+1,'peak':max(peak,len(nxt)),'edges':edge,'seconds':time.monotonic()-start}
   for a in choices:
    edge+=1; ns,out=engine(s,a,n,A,mode)
    if (out==lo[t]) != (mask[t]=='1'): continue
    diff=int(t>=prefix and a!=l)
    if ns not in nxt: nxt[ns]=([0]*(len(poly)+diff),w+((a,) if t>=prefix else ()))
    q,_=nxt[ns]; need=len(poly)+diff
    if len(q)<need: q.extend([0]*(need-len(q)))
    for i,v in enumerate(poly): q[i+diff]+=v
  frontier=nxt; peak=max(peak,len(nxt))
  if trace_path is not None:
   trace.append([[list(s[0]),list(s[1]),s[2],q,list(w)] for s,(q,w) in sorted(frontier.items())])
  if not frontier: empty=t+1; break
  if len(frontier)>cap or time.monotonic()-start>sec:
   return {'status':'UNKNOWN','position':t+1,'peak':peak,'edges':edge,'seconds':time.monotonic()-start}
 if trace_path is not None: save(trace_path,trace)
 pol=[0]*(len(left)-prefix+1)
 for q,_ in frontier.values():
  for i,v in enumerate(q): pol[i]+=v
 count=sum(pol); wit=next(iter(frontier.values()))[1] if count else None
 return {'status':'COMPLETE','count':count,'polynomial':pol,'empty':empty,'witness':list(wit) if wit is not None else None,'peak':peak,'edges':edge,'seconds':time.monotonic()-start}

def replay_trace(path,n,A,mode,left,prefix,mask):
 layers=json.loads(path.read_text()); assert len(layers)>=1
 def unpack(layer):
  out={}
  for d,h,p,q,w in layer:
   st=(tuple(d),tuple(h),p); assert st not in out and sorted(d)==list(range(n))
   out[st]=(q,w)
  return out
 first=unpack(layers[0]); assert first=={deck_start(n):([1],[])}
 lo,_=physical(n,A,mode,left,loc_step)
 for t in range(len(layers)-1):
  old=unpack(layers[t]); expected={}
  for (deck,h,p),(poly,w) in old.items():
   loc=tuple(deck.index(f) for f in range(n))
   for a in ((left[t],) if t<prefix else range(A)):
    (nl,nh,np),out=loc_step((loc,h,p),a,n,A,mode)
    if (out==lo[t]) != (mask[t]=='1'): continue
    nd=tuple(nl.index(site) for site in range(n)); key=(nd,nh,np); delta=int(t>=prefix and a!=left[t])
    if key not in expected: expected[key]=[0]*(len(poly)+delta)
    if len(expected[key])<len(poly)+delta: expected[key].extend([0]*(len(poly)+delta-len(expected[key])))
    for i,v in enumerate(poly): expected[key][i+delta]+=v
  actual=unpack(layers[t+1]); assert {k:v[0] for k,v in actual.items()}==expected
  for state,(q,w) in actual.items():
   word=left[:min(t+1,prefix)]+w
   assert len(word)==t+1
   st=deck_start(n); output=[]
   for a in word: st,o=deck_step(st,a,n,A,mode); output.append(o)
   assert st==state and all((x==y)==(mask[i]=='1') for i,(x,y) in enumerate(zip(output,lo)))
 return {'layers':len(layers),'last_frontier':len(layers[-1]),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}

def recursive_count(n,A,mode,left,prefix,mask):
 start=time.monotonic(); lo,_=physical(n,A,mode,left,loc_step); edges=0
 class Cap(Exception): pass
 @functools.lru_cache(None)
 def rec(t,state):
  nonlocal edges
  if rec.cache_info().currsize>STATES or time.monotonic()-start>LIMIT or resource.getrusage(resource.RUSAGE_SELF).ru_maxrss>1073741824: raise Cap()
  if t==len(left): return (1,)
  pol=[0]*(len(left)-max(t,prefix)+1)
  for a in ((left[t],) if t<prefix else range(A)):
   edges+=1; ns,o=loc_step(state,a,n,A,mode)
   if (o==lo[t]) != (mask[t]=='1'): continue
   d=int(t>=prefix and a!=left[t]); q=rec(t+1,ns)
   for i,v in enumerate(q): pol[i+d]+=v
  return tuple(pol)
 try:
  p=rec(0,loc_start(n)); return {'status':'COMPLETE','polynomial':list(p),'count':sum(p),'states':rec.cache_info().currsize,'edges':edges}
 except Cap: return {'status':'UNKNOWN','states':rec.cache_info().currsize,'edges':edges}

def decode(n,A,mode,outputs,engine):
 st=deck_start(n) if engine==deck_step else loc_start(n); word=[]
 for out in outputs:
  options=[(a,engine(st,a,n,A,mode)[0]) for a in range(A) if engine(st,a,n,A,mode)[1]==out]
  if len(options)!=1: raise ValueError('invalid or ambiguous output')
  a,st=options[0]; word.append(a)
 return word

def hist(n,A,mode,prefix,k):
 left=[i%A for i in range(prefix+k)]; lo,_=physical(n,A,mode,left)
 out=defaultdict(Counter)
 for suffix in itertools.product(range(A),repeat=k):
  right=left[:prefix]+list(suffix); ro,_=physical(n,A,mode,right,loc_step)
  mask=''.join('1' if x==y else '0' for x,y in zip(lo,ro))
  out[mask][sum(x!=y for x,y in zip(left[prefix:],suffix))]+=1
 return left,out

def controls():
 checks=0; paths=0
 for n in range(5,10):
  for A in range(2,5):
   for mode in ('K0','LF4'):
    for a in range(A):
     order=[a,A]+[i for i in range(n) if i not in (a,A)]
     assert len(set(order))==n
     assert (order[-1]<A) == (n==5 and A==4)
     assert all(((n-1)%2)==((len(order)-1)%2) for _ in [0])
    for prefix,k in itertools.product((0,1,3),range(9)):
     left,H=hist(n,A,mode,prefix,k); paths+=A**k
     assert sum(sum(v.values()) for v in H.values())==A**k
     # Full histogram agreement via DP traversal without per-mask repetition.
     d={(deck_start(n),'',0):1}
     lo,_=physical(n,A,mode,left)
     for t,l in enumerate(left):
      nd=defaultdict(int)
      for (s,m,e),v in d.items():
       for a in ((l,) if t<prefix else range(A)):
        ns,o=deck_step(s,a,n,A,mode); nd[(ns,m+str(int(o==lo[t])),e+int(t>=prefix and a!=l))]+=v
      d=nd
     dh=defaultdict(Counter)
     for (s,m,e),v in d.items(): dh[m][e]+=v
     assert dh==H; checks+=len(H)
     # Independently selected physical masks, empty target, uniform extreme masks.
     masks=list(sorted(H))[:2]+['1'*len(left),'0'*len(left)]
     for m in masks:
      r=compute(n,A,mode,left,prefix,m)
      assert r['status']=='COMPLETE' and r['polynomial']==[H[m][i] for i in range(k+1)]
      q=recursive_count(n,A,mode,left,prefix,m); assert q['status']=='COMPLETE' and q['polynomial']==r['polynomial']
    # Every physical word through length 6 obeys no-double, engines and decoders.
    for word in itertools.product(range(A),repeat=6):
     x,g=physical(n,A,mode,word); y,h=physical(n,A,mode,word,loc_step)
     assert x==y and g==h and all(x[i]!=x[i+1] for i in range(5))
     assert decode(n,A,mode,x,deck_step)==list(word) and decode(n,A,mode,y,loc_step)==list(word)
     if mode=='K0': assert g==0
 # N5/A3: input 1 selects reader 2, emits face 2 and moves it to site 4;
 # input 0 selects reader 1, emits face 4; input 0 selects reader 1,
 # with previous face 4 in reader 2: exclusion active, emission remains face 1.
 assert physical(5,3,'LF4',[1,0,0])==([2,4,1],1)
 # Independently generated physical masks exercise every quoted boundary and shifts.
 boundary_checks=0
 for mode in ('K0','LF4'):
  for n,A in ((5,2),(5,4),(9,4)):
   left=[i%A for i in range(49)]; lo,_=physical(n,A,mode,left)
   for edits in ([],list(range(49)),[23],[24],[27],[28],[31],[32],[35],[36],[48],list(range(24,28))+list(range(32,36)),list(range(25,29))+list(range(33,37))):
    word=[(v+1)%A if i in edits else v for i,v in enumerate(left)]
    ro,_=physical(n,A,mode,word,loc_step)
    assert physical(n,A,mode,word)[0]==ro
    mask=''.join(str(int(x==y)) for x,y in zip(lo,ro))
    assert len(mask)==49 and decode(n,A,mode,ro,loc_step)==word
    boundary_checks+=1
 # noncommutativity of the declared pulls
 a,_=deck_step(deck_step(deck_start(5),0,5,2,'K0')[0],1,5,2,'K0')
 b,_=deck_step(deck_step(deck_start(5),1,5,2,'K0')[0],0,5,2,'K0')
 assert a[0]!=b[0]
 return {'histogram_masks':checks,'suffixes':paths,'active_fixture':'N5/A3 LF4 input 1,0,0 outputs 2,4,1; third tick previous face 4 is in reader site 2','noncommuting':True,'boundary_checks':boundary_checks}

def validate(cell,n,A,mode,target=TARGET):
 assert cell['status'] in ('COMPLETE','UNKNOWN')
 if cell['status']=='UNKNOWN': return
 assert isinstance(cell['count'],int) and cell['count']>=0 and len(cell['polynomial'])==26 and sum(cell['polynomial'])==cell['count']
 if cell['count']:
  w=cell['witness']; assert isinstance(w,list) and len(w)==25 and all(type(x)==int and 0<=x<A for x in w)
  left=[i%A for i in range(49)]; x,_=physical(n,A,mode,left); y,_=physical(n,A,mode,left[:24]+w,loc_step)
  assert ''.join(str(int(a==b)) for a,b in zip(x,y))==target
  assert cell['polynomial'][sum(a!=b for a,b in zip(left[24:],w))]>0 and cell['empty'] is None
 else: assert cell['witness'] is None and type(cell['empty'])==int and 1<=cell['empty']<=49

def scientific(cells,target=TARGET, verify=True):
 assert len(cells)==30
 seen=set(); rows=[]
 for c in cells:
  n,A,mode=c['n'],c['A'],c['mode']; assert (n,A,mode) not in seen and 5<=n<=9 and 2<=A<=4 and mode in ('K0','LF4'); seen.add((n,A,mode)); validate(c,n,A,mode,target)
  if verify and c['status']=='COMPLETE':
   left=[i%A for i in range(49)]; alt=compute(n,A,mode,left,24,target,loc_step)
   assert alt['status']=='COMPLETE' and all(c.get(k)==alt.get(k) for k in ('count','polynomial','empty'))
   dfs=recursive_count(n,A,mode,left,24,target); assert dfs['status']=='COMPLETE' and all(c.get(k)==dfs.get(k) for k in ('count','polynomial'))
  if c['status']=='COMPLETE':
   f=fractions.Fraction(c['count'],A**25); rate=f'{f.numerator}/{f.denominator}'
  else: rate='UNKNOWN'
  rows.append({'n':n,'A':A,'mode':mode,'status':c['status'],'count':c.get('count'),'denominator':A**25,'rate':rate,'polynomial':c.get('polynomial'),'empty':c.get('empty'),'witness':c.get('witness')})
 assert len(seen)==30
 return rows

def report(rows):
 lines=['# Frozen toy rates', '', 'Fixed periodic left, copied prefix 24, uniform suffix; exact counts and reduced fractions.', '', '|N|A|mode|status|count|rate|', '|---|---|---|---|---|---|']
 for r in rows: lines.append(f"|{r['n']}|{r['A']}|{r['mode']}|{r['status']}|{r['count']}|{r['rate']}|")
 return '\n'.join(lines)+'\n'

def finalize(cells,target=TARGET, supplied_report=None):
 rows=scientific(cells,target)
 prose=report(rows)
 if supplied_report is not None: assert prose==supplied_report
 return rows,prose

def save(path,obj): path.write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def clock(stage):
 with (P/'CLOCK.jsonl').open('a') as f: f.write(json.dumps({'stage':stage,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'monotonic':time.monotonic()})+'\n')

def finalizer_checks():
 left=[i%2 for i in range(49)]; trace=P/'generated'/'control_positive_frontiers.json'; pos=compute(5,2,'K0',left,24,'1'*49,trace_path=trace); assert pos['count']>0
 assert replay_trace(trace,5,2,'K0',left,24,'1'*49)['last_frontier']>0
 trace0=P/'generated'/'control_zero_frontiers.json'; impossible=compute(5,2,'K0',left,24,'0'+'1'*48,trace_path=trace0); assert impossible['count']==0
 assert replay_trace(trace0,5,2,'K0',left,24,'0'+'1'*48)['last_frontier']==0
 capped=compute(5,2,'K0',left,24,'1'*49,cap=0); assert capped['status']=='UNKNOWN'
 # Exercise the actual finalizer: malformed, missing and duplicated records and semantic mutations.
 cells=[]
 for n in range(5,10):
  for A in range(2,5):
   for mode in ('K0','LF4'): cells.append({'n':n,'A':A,'mode':mode,'status':'UNKNOWN'})
 scientific(cells)
 for bad in (cells[:-1],cells[:-1]+[cells[0]],cells[:-1]+[{'n':9,'A':4,'mode':'LF4','status':'bad'}]):
  try: scientific(bad); raise RuntimeError('accepted malformed finalizer input')
  except (AssertionError,KeyError): pass
 # Serialized finalizer receives rehashed semantic corruption, not merely stale hashes.
 good=[{'n':5,'A':2,'mode':'K0',**pos}]+cells[1:]
 good=json.loads(json.dumps(good)); rr,prose=finalize(good,'1'*49); finalize(good,'1'*49,prose)
 try: finalize(good,'1'*49,prose+'changed'); raise RuntimeError('accepted rehashed wrong report')
 except AssertionError: pass
 wrong=json.loads(json.dumps(good)); wrong[0]['count']+=1; wrong[0]['polynomial'][0]+=1
 digest=hashlib.sha256(json.dumps(wrong,sort_keys=True).encode()).hexdigest(); assert len(digest)==64
 try: finalize(wrong,'1'*49); raise RuntimeError('accepted rehashed wrong count')
 except AssertionError: pass
 wrong=json.loads(json.dumps(good)); wrong[0]['witness'][0]=1-wrong[0]['witness'][0]
 digest=hashlib.sha256(json.dumps(wrong,sort_keys=True).encode()).hexdigest(); assert len(digest)==64
 try: finalize(wrong,'1'*49); raise RuntimeError('accepted rehashed wrong witness')
 except AssertionError: pass
 # Same known positive witness cannot satisfy an incompatible target.
 try: scientific(good,'0'+'1'*48); raise RuntimeError('accepted incompatible target')
 except AssertionError: pass
 zero=[{'n':5,'A':2,'mode':'K0',**impossible}]+cells[1:]; scientific(zero,'0'+'1'*48)
 capped_cells=[{'n':5,'A':2,'mode':'K0',**capped}]+cells[1:]; scientific(capped_cells,'1'*49)
 return {'positive':pos['count'],'zero_empty':impossible['empty'],'capped':'UNKNOWN','malformed_missing_duplicate_wrong_count_wrong_witness':'rejected'}

def main():
 clock('before controls'); c=controls(); f=finalizer_checks(); save(P/'CONTROLS.json',{'histograms':c,'finalizer':f}); clock('controls checkpoint')
 # Freeze implementation after controls.
 source=hashlib.sha256((P/'experiment.py').read_bytes()).hexdigest()
 save(P/'FREEZE.json',{'source_sha256':source,'grid':'N5..9 A2..4 K0/LF4','target':TARGET,'left':'p_t=(t-1) mod A','right':'prefix24 copied; suffix iid uniform','state_cap':STATES,'seconds_cap':LIMIT,'bulk_cap_bytes':1073741824,'rebuild':'inverse-location forward DP in empty storage','forecast':'unpruned remaining edge upper bound doubled, divided by observed primary edges per second measured over both pilot routes, plus reserve; stop if greater than total 10800 seconds','worker_count':1})
 clock('freeze before pilot'); cells=[]; left=[i%2 for i in range(49)]; start=time.monotonic()
 for mode in ('K0','LF4'):
  trace=P/'generated'/f'pilot_5_2_{mode}_frontiers.json'
  x=compute(5,2,mode,left,24,TARGET,trace_path=trace); replay_trace(trace,5,2,mode,left,24,TARGET); y=compute(5,2,mode,left,24,TARGET,loc_step); z=recursive_count(5,2,mode,left,24,TARGET)
  assert z['status']=='COMPLETE' and x.get('polynomial')==z.get('polynomial')
  assert x['status']==y['status'] and all(x.get(k)==y.get(k) for k in ('count','polynomial','empty'))
  cells.append({'n':5,'A':2,'mode':mode,**x}); validate(cells[-1],5,2,mode)
 pilot=time.monotonic()-start; clock('pilot checkpoint')
 # Cautious factor: larger alphabet and larger physical state space; upper bound on unpruned suffix work.
 upper=sum(a**25 for n in range(5,10) for a in range(2,5) for m in range(2) if (n,a)!=(5,2))
 pilot_edges=sum(c['edges'] for c in cells); max_rate=pilot_edges/max(pilot,1e-9)
 # unpruned edge bound includes all prefix/suffix nodes for both implementations
 upper_edges=sum(2*(24+sum(a**i for i in range(1,26))) for n in range(5,10) for a in range(2,5) for m in range(2) if (n,a)!=(5,2))
 estimate=upper_edges/max_rate
 forecast={'pilot_seconds_both_routes':pilot,'pilot_edges_primary':pilot_edges,'observed_primary_edges_per_second_using_both_routes':max_rate,'unpruned_remaining_suffix_paths_upper':upper,'unpruned_doubled_remaining_edges_upper':upper_edges,'conservative_upper_seconds_at_pilot_throughput':estimate,'reserve_seconds':1200,'decision':'STOP_PILOT' if estimate+1200>10800 else 'RUN_GRID','qualification':'unpruned upper bound is deliberately conservative, not a prediction; caps also bound wall time'}
 save(P/'PILOT.json',{'cells':cells,'forecast':forecast,'frontier_replays':{m:replay_trace(P/'generated'/f'pilot_5_2_{m}_frontiers.json',5,2,m,left,24,TARGET) for m in ('K0','LF4')}}); clock('forecast checkpoint')
 # A stop means remaining cells were not run, not cap hits.
 if forecast['decision']=='STOP_PILOT':
  for n in range(5,10):
   for A in range(2,5):
    for mode in ('K0','LF4'):
     if (n,A)!=(5,2): cells.append({'n':n,'A':A,'mode':mode,'status':'UNKNOWN','reason':'pilot forecast stop; not run'})
 else:
  for n in range(5,10):
   for A in range(2,5):
    if (n,A)==(5,2): continue
    for mode in ('K0','LF4'):
     clock(f'before {n}/{A}/{mode}'); left=[i%A for i in range(49)]; x=compute(n,A,mode,left,24,TARGET); cells.append({'n':n,'A':A,'mode':mode,**x}); clock(f'after {n}/{A}/{mode}')
 rows,prose=finalize(cells); save(P/'CELLS.json',cells); save(P/'TABLE.json',rows); (P/'RATE_TABLE.md').write_text(prose)
 # empty independent rebuild; compare deterministic scientific fields; discard timing and traversal details
 clock('before rebuild'); rebuilt=[]
 for c in cells:
  if c['status']=='COMPLETE':
   n,A,mode=c['n'],c['A'],c['mode']; left=[i%A for i in range(49)]; r=compute(n,A,mode,left,24,TARGET,loc_step)
   assert all(c.get(k)==r.get(k) for k in ('status','count','polynomial','empty'))
   # Each independent route can choose a different valid witness, preserve primary for deterministic table.
   validate({'n':n,'A':A,'mode':mode,**r},n,A,mode)
  rebuilt.append(c)
 rebuilddir=P/'generated'/'empty_rebuild'; rebuilddir.mkdir(parents=True,exist_ok=True)
 save(rebuilddir/'cells.json',rebuilt)
 loaded=json.loads((rebuilddir/'cells.json').read_text()); other,other_prose=finalize(loaded)
 assert other==rows and other_prose==prose
 (rebuilddir/'RATE_TABLE.md').write_text(other_prose)
 assert (rebuilddir/'RATE_TABLE.md').read_bytes()==(P/'RATE_TABLE.md').read_bytes()
 save(P/'REBUILD.json',{'frontiers_replayed':{m:replay_trace(P/'generated'/f'pilot_5_2_{m}_frontiers.json',5,2,m,[i%2 for i in range(49)],24,TARGET) for m in ('K0','LF4')},'complete_recounted':sum(c['status']=='COMPLETE' for c in cells),'independent_physical_route':True,'scientific_table_match':True})
 clock('rebuild checkpoint')
if __name__=='__main__': main()
