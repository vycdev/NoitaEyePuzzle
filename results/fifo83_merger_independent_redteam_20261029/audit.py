#!/usr/bin/env python3
import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[x]='1'
import sys, json, random, hashlib, gzip, time, itertools, math, pathlib, collections
from scipy.stats import beta
P=pathlib.Path(__file__).resolve().parent; G=P/'generated'; G.mkdir(exist_ok=True)
Ls=[2,5,9,20,24]
def compact(x): return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def write(path,x): path.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def sha(b): return hashlib.sha256(b).hexdigest()
def checkpoint(s):
 with (P/'CLOCK.txt').open('a') as f: f.write(time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())+' '+s+'\n')
def draw(phase,li,g):
 r=random.Random((313100000 if phase=='pilot' else 313200000)+10000*li+g); d=list(range(83)); r.shuffle(d); q=list(range(1,83)); r.shuffle(q); q=q[:27]; c=[r.randrange(1,83) for _ in range(6)]; pre=[r.randrange(27) for _ in range(Ls[li])]; a=r.randrange(27); b=r.randrange(26); b+=b>=a; shared=[r.randrange(27) for _ in range(64)]; independent=[r.randrange(27) for _ in range(64)]; return d,q,c,pre,a,b,shared,independent
# Row: input, FIFO newest first, previous, requested, guard, emitted, deck after action.
def literal(d,q,c,k,word,persistent,n):
 d=d[:]; fifo=[0]*k; prev=None; rows=[]
 for a in word:
  fifo=[q[a]]+fifo[:-1]; read=sum(c[j]*fifo[j] for j in range(k))%n; guard=int(d[read]==prev); out=d[(read+guard)%n]; old=prev; prev=out
  if persistent: d[0],d[q[a]]=d[q[a]],d[0]
  rows.append([a,fifo[:],old,read,guard,out,d[:] if persistent else None])
 return rows
def indexed(d,q,c,k,word,persistent,n):
 deck=d[:]; history=[]; prev=None; rows=[]
 for a in word:
  history.append(q[a]); reg=[history[-j-1] if j<len(history) else 0 for j in range(k)]; read=0
  for j in range(k): read=(read+c[j]*reg[j])%n
  pos=next(i for i,v in enumerate(deck) if v==prev) if prev is not None else -1
  guard=int(read==pos); out=deck[(read+guard)%n]; old=prev; prev=out
  if persistent:
   z=q[a]; deck=[deck[z] if i==0 else deck[0] if i==z else v for i,v in enumerate(deck)]
  rows.append([a,reg,old,read,guard,out,deck[:] if persistent else None])
 return rows
def runs_direct(mask):
 return [(i,j-i) for i in range(len(mask)) if mask[i] and (i==0 or not mask[i-1]) for j in [next((t for t in range(i,len(mask)) if not mask[t]),len(mask))]]
def runs_stream(mask):
 out=[]; start=None
 for i,v in enumerate(mask+[False]):
  if v and start is None: start=i
  if not v and start is not None: out.append((start,i-start)); start=None
 return out
def measure(x,y):
 d=next((i for i,(a,b) in enumerate(zip(x,y)) if a!=b),None); ok=d is not None and 0<d<min(len(x),len(y)); mask=[a==b for a,b in zip(x[d+1:d+65],y[d+1:d+65])] if ok else []
 rr=runs_direct(mask); assert rr==runs_stream(mask)
 equal=sum(mask); return {'d':d,'eligible':ok,'mask':mask,'runs':rr,'event':any(n>=13 for _,n in rr),'exact13':sum(n==13 for _,n in rr),'lmax':max([n for _,n in rr],default=0),'n4':sum(n>=4 for _,n in rr),'n8':sum(n>=8 for _,n in rr),'rf':sum(n for _,n in rr if n>=2)/equal if equal else None}
def state(row,persistent): return [row[1],row[5],row[6]] if persistent else [row[1],row[5]]
def witness(left,right,m,persistent,common,L):
 d=m['d']; result=[]
 if not m['eligible']: return result
 for start,n in m['runs']:
  if n<13: continue
  onset=d+1+start; end=onset+n-1
  # pre-emission equality includes previous output and pre-action deck, reconstructed from prior tick.
  def preeq(i): return left[i][1]==right[i][1] and left[i][2]==right[i][2] and (not persistent or (left[i-1][6]==right[i-1][6] if i else True))
  first=next((i for i in range(onset,len(left)) if state(left[i],persistent)==state(right[i],persistent)),None)
  timing='already' if preeq(onset) else 'inside' if first is not None and onset<=first<=end else 'after' if first is not None and first>end else 'never'
  anchor=onset-1 if preeq(onset) else first
  div=[i for i in range((anchor+1 if anchor is not None else len(left)),len(left)) if state(left[i],persistent)!=state(right[i],persistent)]
  if common and anchor is not None: assert not div
  result.append({'onset':onset,'end':end,'length':n,'pre_equal':preeq(onset),'fifo_equal':left[onset][1]==right[onset][1],'previous_equal':left[onset][2]==right[onset][2],'guards':[left[onset][4],right[onset][4]],'first_post_equal':first,'timing':timing,'later_divergences':div,'same_input':common})
 return result
def make(phase,li,g,k,reg,model,engine):
 d,q,c,pre,a,b,shared,ind=draw(phase,li,g); common=reg=='same'; persistent=model=='persistent'; wl=pre+[a]+shared; wr=pre+[b]+(shared if common else ind)
 l=engine(d,q,c,k,wl,persistent,83); r=engine(d,q,c,k,wr,persistent,83); x=[t[5] for t in l]; y=[t[5] for t in r]; m=measure(x,y)
 if persistent and common:
  # Deck difference is nonidentity under common right multiplication; check actual conjugacy directly.
  dl=l[Ls[li]][6]; dr=r[Ls[li]][6]; assert dl!=dr
  def delta(u,v):
   inv=[0]*83
   for i,z in enumerate(u): inv[z]=i
   return [inv[z] for z in v]
  prev=delta(dl,dr)
  for i in range(Ls[li]+1,len(l)):
   z=q[wl[i]]; T=list(range(83)); T[0],T[z]=T[z],T[0]; expected=[T[prev[T[j]]] for j in range(83)]; actual=delta(l[i][6],r[i][6]); assert expected==actual and actual!=list(range(83)); prev=actual
 return {'id':[phase,li,g,k,reg,model], 'left':l,'right':r,'measure':m,'witness':witness(l,r,m,persistent,common,Ls[li]),'fork_collision':l[Ls[li]][5]==r[Ls[li]][5]}
def null(rec):
 phase,li,g,k,reg,model=rec['id']; seed=int.from_bytes(hashlib.sha256(json.dumps([313000000,'null',phase,li,g,k,reg,model],separators=(',',':')).encode()).digest(),'big'); rng=random.Random(seed); x=[v[5] for v in rec['left']]; y=[v[5] for v in rec['right']]; d=rec['measure']['d']
 if d is not None:
  for i in range(d+1,len(x)):
   for arr in (x,y):
    z=rng.randrange(82); arr[i]=z+(z>=arr[i-1])
 return {'id':rec['id'],'left':x,'right':y,'measure':measure(x,y),'fork_collision':x[Ls[li]]==y[Ls[li]]}
def save(path,rows):
 with path.open('wb') as f:
  with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0) as z:
   for row in rows: z.write((compact(row)+'\n').encode())
def load(path):
 with gzip.open(path,'rt') as f: return [json.loads(x) for x in f]
def verify(rows,phase,groups,engine=indexed):
 expected={(phase,li,g,k,reg,model) for li in range(5) for g in range(groups) for k in range(1,7) for reg in ('same','independent') for model in ('static','persistent')}; seen=set()
 for r in rows:
  key=tuple(r['id']); assert key in expected and key not in seen; seen.add(key); _,li,g,k,reg,model=key
  regenerated=make(phase,li,g,k,reg,model,engine); assert compact(r)==compact(regenerated),key
 assert seen==expected
 return True
def interval(e,n): return [0 if e==0 else float(beta.ppf(.025,e,n-e+1)),1 if e==n else float(beta.ppf(.975,e+1,n-e))]
def aggregate(rows,nulls):
 tables={}
 for typ,data in [('physical',rows),('null',nulls)]:
  for rec in data:
   _,li,g,k,reg,model=rec['id']; key=f'{typ}|L{Ls[li]}|k{k}|{reg}|{model}'; t=tables.setdefault(key,{'groups':0,'eligible':0,'events':0,'exact13_runs':0,'fork_collisions':0,'lags':[0]*64,'opportunities':[0]*64,'lmax':{},'n4':{},'n8':{},'rf':[],'rf_undefined':0,'timing':{},'onset_guards':{},'fifo_equal':0,'previous_equal':0,'later_divergence_runs':0,'witnesses':0})
   m=rec['measure']; t['groups']+=1; t['eligible']+=m['eligible']; t['events']+=m['event']; t['exact13_runs']+=m['exact13']; t['fork_collisions']+=rec['fork_collision']
   for j,v in enumerate(m['mask']): t['opportunities'][j]+=1; t['lags'][j]+=v
   for name in ('lmax','n4','n8'): v=str(m[name]); t[name][v]=t[name].get(v,0)+1
   if m['rf'] is None: t['rf_undefined']+=1
   else: t['rf'].append(m['rf'])
   for w in rec.get('witness',[]):
    t['witnesses']+=1; t['timing'][w['timing']]=t['timing'].get(w['timing'],0)+1; z=str(w['guards']); t['onset_guards'][z]=t['onset_guards'].get(z,0)+1; t['fifo_equal']+=w['fifo_equal']; t['previous_equal']+=w['previous_equal']; t['later_divergence_runs']+=bool(w['later_divergences'])
 for t in tables.values(): t['ci95']=interval(t['events'],t['groups'])
 return tables
def report(tables):
 lines=['# Frozen synthetic group-event table','','Events / 64; eligibility / 64. Exact 95% Clopper–Pearson intervals are in TABLES.json.','', '| L | k | regime | model | physical | eligible | null |','|---:|---:|---|---|---:|---:|---:|']
 for li,L in enumerate(Ls):
  for k in range(1,7):
   for reg in ('same','independent'):
    for model in ('static','persistent'):
     a=tables[f'physical|L{L}|k{k}|{reg}|{model}']; b=tables[f'null|L{L}|k{k}|{reg}|{model}']; lines.append(f"| {L} | {k} | {reg} | {model} | {a['events']} | {a['eligible']} | {b['events']} |")
 return '\n'.join(lines)+'\n'
def render_report(t):
 def totals(typ,reg,model):
  cells=[v for key,v in t.items() if key.startswith(typ+'|') and key.endswith('|'+reg+'|'+model)]
  timings=collections.Counter(); guards=collections.Counter()
  for c in cells: timings.update(c['timing']); guards.update(c['onset_guards'])
  return {'events':sum(c['events'] for c in cells),'eligible':sum(c['eligible'] for c in cells),'groups':sum(c['groups'] for c in cells),'witnesses':sum(c['witnesses'] for c in cells),'timing':dict(timings),'guards':dict(guards),'fifo_equal':sum(c['fifo_equal'] for c in cells),'previous_equal':sum(c['previous_equal'] for c in cells),'later_divergence_runs':sum(c['later_divergence_runs'] for c in cells)}
 lines=['# FIFO83 independent merger audit: sealed results','', 'Synthetic draws only. Group cells share keys and source draws across arms; the descriptive totals below are not independent samples. See TABLES.json for every cell, lag, opportunity, interval, run histogram, RF and state category. No natural-source or Eye probability, family exclusion, decoding, key recovery, or gate credit follows.','']
 for typ in ('physical','null'):
  for reg in ('same','independent'):
   for model in ('static','persistent'):
    lines.append('- '+typ+' / '+reg+' / '+model+': `'+compact(totals(typ,reg,model))+'`')
 return '\n'.join(lines)+'\n'
def generate(phase,groups):
 rows=[]; ns=[]
 for li in range(5):
  for g in range(groups):
   for k in range(1,7):
    for reg in ('same','independent'):
     for model in ('static','persistent'):
      a=make(phase,li,g,k,reg,model,literal); b=make(phase,li,g,k,reg,model,indexed); assert compact(a)==compact(b); rows.append(a); ns.append(null(a))
 return rows,ns
def controls():
 checkpoint('controls_start'); t0=time.monotonic(); counts={}; guard=0
 # Timed representative subset precedes the exhaustive pass.
 for word in itertools.product(range(2),repeat=9):
  assert literal(list(range(5)),[1,2],[1,2,3],3,word,True,5)==indexed(list(range(5)),[1,2],[1,2,3],3,word,True,5)
 subset_seconds=time.monotonic()-t0
 for persistent in (False,True):
  count=0
  for deck in (list(range(5)),[2,4,1,0,3]):
   for k in range(1,4):
    for coeff in itertools.product(range(1,5),repeat=k):
     for prefix in itertools.product(range(2),repeat=k):
      for a,b in ((0,1),(1,0)):
       for suffix in itertools.product(range(2),repeat=6):
        for word in (prefix+(a,)+suffix,prefix+(b,)+suffix):
         x=literal(deck,[1,2],coeff,k,word,persistent,5); y=indexed(deck,[1,2],coeff,k,word,persistent,5); assert x==y; guard+=sum(t[4] for t in x)
        if persistent:
         assert literal(deck,[1,2],coeff,k,prefix+(a,),True,5)[-1][6]!=literal(deck,[1,2],coeff,k,prefix+(b,),True,5)[-1][6]
        count+=1
  assert count==149504; counts[str(persistent)]=count
 for n in range(12):
  for bits in itertools.product((False,True),repeat=n): assert runs_direct(list(bits))==runs_stream(list(bits))
 assert measure([0,1]+[2]*13+[3],[0,2]+[2]*13+[4])['exact13']==1
 assert measure([0,1]+[2]*17,[0,2]+[2]*17)['lmax']==17
 assert not measure([0,1],[0,1])['eligible'] and not measure([0,1],[1,1])['eligible']
 assert measure([0,1,2],[0,2,1])['rf'] is None
 # Equal register is not full state when retained output differs.
 assert state([0,[1],None,0,0,2,None],False)!=state([0,[1],None,0,0,3,None],False)
 # Identical retained state can diverge after different future inputs.
 one=literal(list(range(5)),[1,2],[1],1,[0,0],False,5); two=literal(list(range(5)),[1,2],[1],1,[0,1],False,5)
 assert state(one[0],False)==state(two[0],False) and state(one[1],False)!=state(two[1],False)
 assert literal(list(range(5)),[1,2],[1],1,[0],False,5)==literal(list(range(5)),[1,2],[1],1,[0],False,5)
 # Explicit supplied-state legal unequal-deck continuation: site 0/1 differ, repeated input q=2 swaps 0/2.
 # Find a deterministic word with a >=13 equal output run, searching supplied decks and word independently of data.
 rng=random.Random(313); fixture=None
 for trial in range(20000):
  d=list(range(83)); other=d[:]; other[0],other[1]=other[1],other[0]; q=list(range(1,28)); c=[2]; word=[rng.randrange(2,27) for _ in range(40)]
  a=literal(d,q,c,1,word,True,83); b=literal(other,q,c,1,word,True,83); mask=[u[5]==v[5] for u,v in zip(a,b)]; rr=runs_direct(mask)
  if any(n>=13 for _,n in rr) and all(u[6]!=v[6] for u,v in zip(a,b)): fixture={'word':word,'runs':rr,'initial_decks':'identity and swap sites 0,1','q':'1..27','coefficient':2,'k':1,'no_deck_merger':True}; break
 assert fixture
 write(P/'SUPPLIED_STATE_FIXTURE.json',fixture)
 write(P/'CONTROLS.json',{'tiny_paired_paths_per_model':counts,'tiny_guard_activations':guard,'mask_lengths_0_through_11':'exhaustive pass','exact_13_17':'pass','absent_mismatch_d0_zero_rf':'pass','equal_fifo_unequal_previous':'pass','supplied_state':'pass','subset_paths':512,'subset_seconds':subset_seconds,'seconds':time.monotonic()-t0})
 checkpoint('controls_done')
def rehearsal(rows,ns):
 checkpoint('rehearsal_start'); save(G/'rehearsal.jsonl.gz',rows); save(G/'rehearsal_null.jsonl.gz',ns); re=load(G/'rehearsal.jsonl.gz'); nn=load(G/'rehearsal_null.jsonl.gz'); verify(re,'pilot',4); assert compact([null(r) for r in re])==compact(nn)
 tab=aggregate(re,nn); write(G/'rehearsal_tables.json',tab); (G/'rehearsal_report.md').write_text(report(tab)); (G/'rehearsal_final_report.md').write_text(render_report(tab)); assert json.loads((G/'rehearsal_tables.json').read_text())==aggregate(load(G/'rehearsal.jsonl.gz'),load(G/'rehearsal_null.jsonl.gz')); assert (G/'rehearsal_report.md').read_text()==report(tab); assert (G/'rehearsal_final_report.md').read_text()==render_report(tab)
 # Valid-hash corruption exercises the real serialization/reload and full semantic validator.
 checks={}
 for name in ('missing','duplicate','truncated','state','guard','false_merger','shifted_onset'):
  changed=json.loads(compact(re))
  if name=='missing': changed.pop()
  elif name=='duplicate': changed[-1]=changed[0]
  elif name=='truncated': changed[0]['left'].pop()
  elif name=='state': changed[0]['left'][0][1][0]=(changed[0]['left'][0][1][0]+1)%83
  elif name=='guard': changed[0]['left'][0][4]^=1
  else:
   candidates=[r for r in changed if r['witness']]
   assert candidates
   if name=='false_merger': candidates[0]['witness'][0]['timing']='already'
   else: candidates[0]['witness'][0]['onset']+=1
  path=G/('altered_'+name+'.jsonl.gz'); save(path,changed); h=sha(path.read_bytes())
  try: verify(load(path),'pilot',4); accepted=True
  except (AssertionError,IndexError,KeyError): accepted=False
  checks[name]={'reloaded':True,'recomputed_hash':h,'rejected':not accepted}; assert not accepted
 # Artificial output masks serialized and reloaded before aggregate/report; include interrupted and clipped runs.
 artificial=[]
 for n in (13,17):
  x=[0,1]+[2]*n+[3,4,5]+[6]*13; y=[0,2]+[2]*n+[4,4,0]+[6]*13
  artificial.append({'id':['fixture',0,n,1,'same','static'],'left':x,'right':y,'measure':measure(x,y),'fork_collision':False})
 for label,x,y in [('no_mismatch',[0,1,2],[0,1,2]),('d0',[0,1,2],[1,1,2]),('zero_rf',[0,1,2],[0,2,1])]:
  artificial.append({'id':['fixture',1,label,1,'independent','static'],'left':x,'right':y,'measure':measure(x,y),'fork_collision':False})
 path=G/'artificial.jsonl.gz'; save(path,artificial); loaded=load(path); assert loaded==json.loads(compact(artificial)); assert loaded[0]['measure']['exact13']==2 and loaded[1]['measure']['lmax']==17
 for r in loaded: assert r['measure']==json.loads(compact(measure(r['left'],r['right'])))
 ft=aggregate([],loaded); write(G/'artificial_tables.json',ft); (G/'artificial_report.md').write_text(report_like_fixture(ft)); assert json.loads((G/'artificial_tables.json').read_text())==aggregate([],load(path)); assert (G/'artificial_report.md').read_text()==report_like_fixture(ft)
 write(P/'REHEARSAL.json',{'corruptions':checks,'artificial_reloaded_before_finalization':True,'artificial_13_17_interrupted_clipped':True,'production_tables_and_report_reload':True,'note':'Fixture corrections and failed checks, if any, are preserved in FAILURES.txt.'}); checkpoint('rehearsal_done')
def report_like_fixture(t): return compact(t)+'\n'
def main():
 mode=sys.argv[1]; start=time.monotonic()
 if mode=='controls': controls(); return
 if mode=='pilot':
  checkpoint('pilot_start'); rows,ns=generate('pilot',4); rehearsal(rows,ns); tables=aggregate(rows,ns); failures=[]
  for L in Ls:
   for k in range(1,7):
    s=tables[f'physical|L{L}|k{k}|same|static']['events']; i=tables[f'physical|L{L}|k{k}|independent|static']['events']
    if s<3 or i>1: failures.append([L,k,s,i])
  elapsed=time.monotonic()-start; write(P/'PILOT.json',{'groups_per_opening':4,'physical':len(rows),'null':len(ns),'contrast_failures':failures,'elapsed_seconds':elapsed,'forecast_twice_scaled_seconds':elapsed*32,'reserve_seconds':1200}); checkpoint('pilot_done'); assert not failures; return
 if mode=='main':
  checkpoint('main_start'); rows,ns=generate('main',64); save(G/'main_physical.jsonl.gz',rows); save(G/'main_null.jsonl.gz',ns); del rows,ns; __import__('gc').collect(); checkpoint('main_generated'); re=load(G/'main_physical.jsonl.gz'); nn=load(G/'main_null.jsonl.gz'); assert compact([null(r) for r in re])==compact(nn); verify(re,'main',64); t=aggregate(re,nn); write(P/'TABLES.json',t); (P/'TABLE.md').write_text(report(t)); (P/'REPORT.md').write_text(render_report(t)); checkpoint('main_aggregated');
  seal={p.name:{'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size} for p in [G/'main_physical.jsonl.gz',G/'main_null.jsonl.gz',P/'TABLES.json',P/'TABLE.md',P/'REPORT.md']}; write(P/'CLOSED_SEAL.json',seal); checkpoint('seal_closed'); return
 if mode=='replay':
  checkpoint('replay_start'); re=load(G/'main_physical.jsonl.gz'); nn=load(G/'main_null.jsonl.gz'); verify(re,'main',64,indexed); assert compact([null(r) for r in re])==compact(nn); tab=aggregate(re,nn); assert tab==json.loads((P/'TABLES.json').read_text()); assert report(tab)==(P/'TABLE.md').read_text(); assert render_report(tab)==(P/'REPORT.md').read_text(); save(G/'clean_reconstruction.jsonl.gz',(make(*r['id'][0:1],*r['id'][1:3],r['id'][3],r['id'][4],r['id'][5],indexed) for r in re)); assert sha((G/'clean_reconstruction.jsonl.gz').read_bytes())==sha((G/'main_physical.jsonl.gz').read_bytes()); write(P/'VALIDATION.json',{'every_main_row_seed_regenerated':len(re),'nulls_rebuilt':len(nn),'state_and_witness_disagreements':0,'tables_and_report_identical':True,'clean_bytes_identical':True,'seconds':time.monotonic()-start}); checkpoint('replay_done'); return
 raise ValueError(mode)
if __name__=='__main__': main()
