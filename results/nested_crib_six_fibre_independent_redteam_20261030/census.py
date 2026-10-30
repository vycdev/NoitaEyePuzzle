#!/usr/bin/env python3
import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[x]='1'
import itertools, json, hashlib, time, math, sys, datetime
from pathlib import Path
import counter332 as sat
H=Path(__file__).resolve().parent; G=H/'generated'; G.mkdir(exist_ok=True)
SOURCE=Path('/Users/vycdev/code/NoitaEyePuzzle/results/equal_plaintext_value_scaling_20261030')
IDS=[(391900500,'K0'),(391900500,'LF4'),(391900502,'K0'),(391900502,'LF4'),(391900600,'K0'),(391900600,'LF4')]
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def digest(p): return {'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def now(stage):
 t=datetime.datetime.now(datetime.timezone.utc); elapsed=(t-datetime.datetime.fromisoformat('2026-10-30T01:01:52+00:00')).total_seconds()
 with (H/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':t.isoformat(),'awake_s':elapsed})+'\n')
 if elapsed>9600: raise TimeoutError('delivery reserve reached')
def auth():
 m=SOURCE/'GENERATED_MANIFEST.json'; local=H.parent/'equal_plaintext_value_scaling_20261030'/'GENERATED_MANIFEST.json'
 assert digest(m)==digest(local)
 entries={x['path']:x for x in json.loads(m.read_text())['files']}; receipts={'manifest':digest(m),'inputs':{}}
 for seed,mode in IDS:
  stem=f'controls_{seed}_{mode}'
  for suffix in ('plant','seal'):
   rel=f'generated/{stem}_{suffix}.json'; p=SOURCE/rel; d=digest(p); assert d=={k:entries[rel][k] for k in ('bytes','sha256')}; receipts['inputs'][rel]=d
  seal=json.loads((SOURCE/f'generated/{stem}_seal.json').read_text()); assert seal['plant']==receipts['inputs'][f'generated/{stem}_plant.json']
 dump(H/'INPUT_AUTH.json',receipts)
def load(seed,mode):
 raw=json.loads((SOURCE/f'generated/controls_{seed}_{mode}_plant.json').read_text())
 return {k:raw[k] for k in ('seed','n','mode','packet','shape','true_equalities','false_equalities')}
def actions(n,bank,a):
 result=[]
 for tri in itertools.combinations(range(n),3):
  for c in (tri,(tri[0],tri[2],tri[1])):
   p=list(range(n))
   for i,x in enumerate(c):p[x]=c[(i+1)%3]
   if all((p[r]+1)%n != bank[a] for r in bank):result.append(tuple(p))
 p=tuple(range(n))
 if all((p[r]+1)%n != bank[a] for r in bank):result.insert(0,p)
 return result
def canon(p,deck,acts,words):
 obs=sorted(set(itertools.chain.from_iterable(p['cipher']))); pos={c:i for i,c in enumerate(deck)}
 return (tuple(pos[c] for c in obs),tuple(tuple(a) for a in acts),tuple(tuple(w) for w in words))
def frozen(x):return tuple(map(frozen,x)) if isinstance(x,list) else x
def deckdecode(p,deck,acts):
 bank=p['reads']; n=p['n']; fallback=min(set(range(n))-set(bank)); ws=[]
 for row in p['cipher']:
  d=list(deck);hist=[];prev=None; w=[]
  for c in row:
   choices=[]
   for a in range(len(bank)):
    z=a if p['mode']=='K0' else (sum(hist)-a)%len(bank); r=bank[z]
    actual=fallback if prev is not None and d[r]==prev else r
    if d[actual]==c:choices.append(a)
   if len(choices)!=1:return None
   a=choices[0]; w.append(a);d=[d[(acts[a][i]+1)%n] for i in range(n)]; hist=(hist+[a])[-3:];prev=c
  ws.append(w)
 return ws
def locdecode(p,deck,acts):
 n=p['n'];bank=p['reads'];fallback=min(set(range(n))-set(bank)); inv=[]
 for a in acts:
  q=[0]*n
  for i,j in enumerate(a):q[j]=i
  inv.append(q)
 base=[0]*n
 for i,c in enumerate(deck):base[c]=i
 ws=[]
 for row in p['cipher']:
  pos=base[:];hist=[];prev=None;w=[]
  for c in row:
   options=[]
   for a in range(len(bank)):
    z=a if p['mode']=='K0' else (sum(hist)-a)%len(bank); r=bank[z]; actual=fallback if prev is not None and pos[prev]==r else r
    if pos[c]==actual:options.append(a)
   if len(options)!=1:return None
   a=options[0];w.append(a);pos=[inv[a][(x-1)%n] for x in pos];hist=(hist+[a])[-3:];prev=c
  ws.append(w)
 return ws
def physical(p):
 n=p['n']; bank=p['reads']; acts=[actions(n,bank,a) for a in range(len(bank))]; obs=sorted(set(itertools.chain.from_iterable(p['cipher']))); absent=sorted(set(range(n))-set(obs)); found={}; total=0
 # Absent names are fixed in ascending position order; one representative per orbit.
 for positions in itertools.permutations(range(n),len(obs)):
  deck=[None]*n
  for card,site in zip(obs,positions):deck[site]=card
  for site,card in zip((i for i,v in enumerate(deck) if v is None),absent):deck[site]=card
  for aa in itertools.product(*acts):
   total+=1; w=locdecode(p,deck,aa)
   if w is not None:
    assert deckdecode(p,deck,aa)==w
    sig=canon(p,deck,aa,w);assert sig not in found;found[sig]={'key':{'deck':deck[:],'actions':aa},'words':w}
 return found,total
def holds(w,eq):return all(w[b][i:i+l]==w[d][j:j+l] for b,i,d,j,l in eq)
def levels(x):
 o=x['shape']['opening'];t=x['true_equalities'];f=x['false_equalities'];return [('C0',0,[]),('E_open',0,o)]+[(f'E_iso_{i}',i,o+t[:i]) for i in range(1,len(t)+1)]+[(f'FALSE_{i}',i,o+f[:i]) for i in range(1,len(t)+1)]
def replay(p,w):
 assert deckdecode(p,w['key']['deck'],w['key']['actions'])==w['words']; assert locdecode(p,w['key']['deck'],w['key']['actions'])==w['words']
 # Check every absent-name permutation, including changed complete deck.
 obs=set(itertools.chain.from_iterable(p['cipher'])); absent=sorted(set(range(p['n']))-obs)
 for perm in itertools.permutations(absent):
  remap=dict(zip(absent,perm)); deck=[remap.get(c,c) for c in w['key']['deck']]
  assert deckdecode(p,deck,w['key']['actions'])==w['words'];assert canon(p,deck,w['key']['actions'],w['words'])==canon(p,w['key']['deck'],w['key']['actions'],w['words'])
def runone(x,out):
 p=x['packet']; t=time.monotonic(); universe,visited=physical(p); elapsed=time.monotonic()-t; rows={}; outputs={}
 for name,e,eq in levels(x):
  pp={**p,'equalities':eq}; ours={s for s in universe if holds(s[2],eq)}; s=sat.solve(pp,90,256); assert s['status'] in ('EXHAUSTED','TIME_CAPPED','COUNT_CAPPED')
  ss=set()
  for w in s['witnesses']:
   replay(p,w);assert holds(w['words'],eq); sig=canon(p,w['key']['deck'],w['key']['actions'],w['words']);assert sig not in ss;ss.add(sig)
  for sig in ours:replay(p,universe[sig])
  rows[name]={'e':e,'status':s['status'],'physical':len(ours),'sat':len(ss),'physical_only':len(ours-ss),'sat_only':len(ss-ours),'texts':len({z[2] for z in ours}),'whole_s':s['whole_s']}
  outputs[name]={'physical':sorted(ours),'sat':sorted(ss),'status':s['status']}
  if s['status']!='EXHAUSTED' or ours!=ss: raise RuntimeError('CAPPED_OR_MISMATCH '+name)
 dump(out,{'rows':rows,'sets':outputs,'visited':visited,'physical_s':elapsed});return rows,elapsed
if __name__=='__main__':
 now('authentication');auth();print('authenticated')
def encode(p,deck,acts,words):
 n=p['n']; bank=p['reads']; fallback=min(set(range(n))-set(bank)); out=[];guards=0
 for w in words:
  d=list(deck);hist=[];prev=None;row=[]
  for a in w:
   z=a if p['mode']=='K0' else (sum(hist)-a)%len(bank);r=bank[z]
   if prev is not None and d[r]==prev:r=fallback;guards+=1
   c=d[r];row.append(c);d=[d[(acts[a][i]+1)%n] for i in range(n)];prev=c;hist=(hist+[a])[-3:]
  out.append(row)
 return out,guards
def control():
 now('control start'); n=4; bank=[0,2]; acts=[actions(n,bank,i) for i in range(2)]; words=[[0,1,1,0],[0,1,0,1]]
 p={'n':n,'reads':bank,'shuffle':[1,2,3,0],'mode':'LF4','cipher':[],'equalities':[],'known':[]}; key={'deck':[0,1,2,3],'actions':[list(range(4)),[3,0,2,1]]}
 p['cipher'],guards=encode(p,key['deck'],key['actions'],words);assert guards>0
 physical_set,visited=physical(p);assert canon(p,key['deck'],key['actions'],words) in physical_set
 # Exhaust all full named card permutations, then independently project.
 brute=set();raw=0
 for deck in itertools.permutations(range(n)):
  for aa in itertools.product(*acts):
   raw+=1; w=deckdecode(p,deck,aa)
   if w is not None:brute.add(canon(p,deck,aa,w))
 assert brute==set(physical_set)
 # Explicit noncommutation checks factor actions against complete shuffle/action map.
 assert any(tuple(a[b[i]] for i in range(n))!=tuple(b[a[i]] for i in range(n)) for a in acts[0] for b in acts[1])
 eq=[[0,0,1,0,1]]; false=[[0,0,0,1,1]]; assert holds(words,eq) and not holds(words,false)
 tests={};sets={}
 for name,es in [('C0',[]),('true',eq),('false',eq+false),('empty',[[0,0,0,0,1],[0,0,0,1,1],[0,0,0,2,1],[0,0,0,3,1],[0,0,1,0,1],[0,0,1,1,1],[0,0,1,2,1],[0,0,1,3,1]])]:
  ref={s for s in physical_set if holds(s[2],es)};out=sat.solve({**p,'equalities':es},90,256);found=set()
  for w in out['witnesses']:
   replay(p,w);found.add(canon(p,w['key']['deck'],w['key']['actions'],w['words']))
  assert out['status']=='EXHAUSTED' and ref==found and len(found)==len(out['witnesses']); tests[name]={'count':len(ref),'status':'EMPTY' if not ref else 'EXHAUSTED'};sets[name]=sorted(ref)
 assert set(map(frozen,sets['true']))<=set(map(frozen,sets['C0'])); assert canon(p,key['deck'],key['actions'],words) not in set(map(frozen,sets['false']))
 # Cap must be reported as incomplete even where no subsequent query has established exhaustion.
 capped=sat.solve(p,90,1);assert capped['status']=='COUNT_CAPPED'
 # Semantic validation cannot be bypassed by rehashing.
 valid=next(iter(physical_set.values())); tampered=json.loads(json.dumps(valid));tampered['words'][0][0]^=1
 try:replay(p,tampered)
 except AssertionError:pass
 else:raise AssertionError('semantic mutation accepted')
 dump(G/'control.json',{'packet':p,'sets':sets,'tests':tests,'capped':{'status':'CAPPED','lower_bound':len(capped['witnesses'])},'visited':visited,'raw':raw,'guards':guards,'brute_agreement':True,'semantic_mutation_rejected':True})
 reloaded=json.loads((G/'control.json').read_text());assert reloaded['tests']==tests and reloaded['sets']==json.loads(json.dumps(sets))
 dump(H/'CONTROL_CHECKPOINT.json',{'passed':True,'fixture':digest(G/'control.json'),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});now('control end')
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='control':control()
def more_control():
 now('additional control start'); p={'n':4,'reads':[0,2],'shuffle':[1,2,3,0],'mode':'K0','cipher':[[0]],'equalities':[],'known':[]}
 found,vis=physical(p); assert len({s[2] for s in found})<len(found); assert len({s[1][1] for s in found})>1
 out=sat.solve(p,90,256); ss={canon(p,w['key']['deck'],w['key']['actions'],w['words']) for w in out['witnesses']};assert out['status']=='EXHAUSTED' and ss==set(found)
 assert len(set(range(4))-set(p['cipher'][0]))==3
 for w in found.values():replay(p,w)
 # Strict disk checker compares exact sets and independently validates their semantics.
 rows={'status':'EXHAUSTED','sets':sorted(found),'count':len(found),'texts':len({s[2] for s in found})}
 def check(r):
  assert r['status']=='EXHAUSTED';seq=[frozen(x) for x in r['sets']];assert len(seq)==len(set(seq));assert set(seq)==set(found);assert r['count']==len(seq);assert r['texts']==len({s[2] for s in seq})
 check(json.loads(json.dumps(rows)))
 tests={}
 for kind in ('missing','duplicate','unused_action','wrong_quotient','wrong_count','wrong_text_count'):
  r=json.loads(json.dumps(rows))
  if kind=='missing':r['sets'].pop()
  if kind=='duplicate':r['sets'].append(r['sets'][0])
  if kind=='unused_action':r['sets'][0][1][1]=[0,1,2,3] if r['sets'][0][1][1]!=[0,1,2,3] else [3,0,2,1]
  if kind=='wrong_quotient':r['sets'][0][0]=list(range(4))
  if kind=='wrong_count':r['count']+=1
  if kind=='wrong_text_count':r['texts']+=1
  try:check(r)
  except AssertionError:tests[kind]=True
  else:raise AssertionError(kind)
 # endpoints have a concrete set difference, compare independently computed exact filters.
 s=json.loads((G/'control.json').read_text());eq0=[[0,0,1,0,1]];eq1=[[0,0,1,1,1]];base={frozen(x) for x in s['sets']['C0']}; assert {x for x in base if holds(x[2],eq0)}!={x for x in base if holds(x[2],eq1)};tests['shifted_endpoint']=True
 dump(G/'extra_control.json',{'packet':p,'sets':rows,'visited':vis,'rejections':tests,'multiple_keys_one_plaintext':True,'unused_actions':True,'absent_permutations':6,'mismatch_fixture':{'status':'MISMATCH','missing':1},'rehashed_semantic_mutation_rejected':True})
 q=json.loads((G/'extra_control.json').read_text());check(q['sets']);assert all(q['rejections'].values());now('additional control end')
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='more_control':more_control()
def report(x,file):
 data=json.loads(file.read_text()); p=x['packet'];raw=json.loads((SOURCE/f"generated/controls_{x['seed']}_{x['mode']}_plant.json").read_text());planted=canon(p,raw['key']['deck'],raw['key']['actions'],raw['words']);replay(p,{'key':raw['key'],'words':raw['words']});seq=levels(x); rows=[];previous={'E_iso':None,'FALSE':None};base=None
 for name,e,eq in seq:
  d=data['sets'][name]; physical=[frozen(z) for z in d['physical']];satset=[frozen(z) for z in d['sat']]; assert len(physical)==len(set(physical)) and len(satset)==len(set(satset));s=set(physical);assert s==set(satset) and d['status']=='EXHAUSTED'; assert all(holds(z[2],eq) for z in s)
  if name=='C0':base=s
  if name=='E_open':assert s==base; previous={'E_iso':s,'FALSE':s}
  if name.startswith('E_iso_') or name.startswith('FALSE_'):
   prefix='E_iso' if name.startswith('E_iso_') else 'FALSE'; assert s<=previous[prefix];previous[prefix]=s
  assert (planted not in s) if name.startswith('FALSE_') else (planted in s)
  count=len(s);b=math.log2(count) if count else None;b0=math.log2(len(base));gain=b0-b if count else 'infinity'
  parent='E_open' if e==1 else (name.rsplit('_',1)[0]+'_'+str(e-1))
  parent_count=len(data['sets'][parent]['physical']) if e else len(base)
  incremental=(math.log2(parent_count/count) if count and parent_count else ('infinity' if parent_count and not count else None)) if e else None
  rows.append({'seed':x['seed'],'mode':x['mode'],'level':name,'count':count,'texts':len({z[2] for z in s}),'bits':b,'incremental_bits':incremental,'cumulative_bits':gain,'bits_per_equality':(gain/e if isinstance(gain,(int,float)) else gain) if e else None,'plant':planted in s,'status':'EMPTY' if not count else 'EXHAUSTED'})
 return rows
def freeze():
 now('freeze'); files=['census.py','counter332.py','encoding308.py','cnf.py','physical.py','selection.txt','INPUT_AUTH.json','CONTROL_CHECKPOINT.json'];dump(H/'FREEZE.json',{'files':{f:digest(H/f) for f in files},'control_fixtures':{f:digest(G/f) for f in ('control.json','extra_control.json')},'ids':IDS,'pilot':[[391900500,'K0'],[391900600,'LF4']],'cnf_seconds':90,'cnf_classes':256,'reserve_seconds':1200,'forecast':'2x pilot per-size costs for remaining plus 2x all six replay and report','utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
def execute():
 now('pilot start');pilot=[(391900500,'K0'),(391900600,'LF4')];cost={};allrows=[]
 for seed,mode in pilot:
  t=time.monotonic();x=load(seed,mode);r,_=runone(x,G/f'{seed}_{mode}.json');allrows+=report(x,G/f'{seed}_{mode}.json');cost[x['n']]=time.monotonic()-t;now(f'pilot {seed} {mode} checkpoint')
 # Four remaining plus complete replay for six fibres. 2x per-size measured cost.
 remaining=2*(2*cost[5]+2*cost[6]);rebuild=2*(4*cost[5]+2*cost[6]); elapsed=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat('2026-10-30T01:01:52+00:00')).total_seconds();forecast=remaining+rebuild
 dump(H/'PILOT.json',{'cost_s':cost,'remaining_and_rebuild_forecast_s':forecast,'available_before_delivery_s':9600-elapsed,'passes':forecast<9600-elapsed,'rows':allrows})
 if forecast>=9600-elapsed:raise RuntimeError('PILOT_STOP: forecast exceeds reserve')
 now('main start')
 for seed,mode in IDS:
  if (seed,mode) in pilot:continue
  x=load(seed,mode);runone(x,G/f'{seed}_{mode}.json');allrows+=report(x,G/f'{seed}_{mode}.json');now(f'main {seed} {mode} checkpoint')
 dump(H/'OWN_SEAL.json',{'outputs':{f'{seed}_{mode}':digest(G/f'{seed}_{mode}.json') for seed,mode in IDS},'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
 dump(H/'COMPARISON.json',{'verdict':'AGREEMENT','rows':allrows})
 now('historical comparison start');hist={}
 for seed,mode in IDS:
  stem=f'controls_{seed}_{mode}';seal=json.loads((SOURCE/f'generated/{stem}_seal.json').read_text());hp=SOURCE/f'generated/{stem}_sets.json';assert digest(hp)==seal['output']; old=json.loads(hp.read_text()); own=json.loads((G/f'{seed}_{mode}.json').read_text());hist[stem]={'historical_shape':list(old) if isinstance(old,dict) else 'list'}
  # Parse exact predecessor schema only after own seal.
  hist[stem]['historical']=old
 dump(G/'historical_raw.json',hist)
 now('rebuild start');rd=G/'rebuild';rd.mkdir(exist_ok=False);rebuilt=[]
 for seed,mode in IDS:
  x=load(seed,mode);runone(x,rd/f'{seed}_{mode}.json');new=json.loads((rd/f'{seed}_{mode}.json').read_text());old=json.loads((G/f'{seed}_{mode}.json').read_text());assert new['sets']==old['sets'];rebuilt+=report(x,rd/f'{seed}_{mode}.json');now(f'rebuild {seed} {mode} checkpoint')
 assert sorted(allrows,key=lambda x:(x['seed'],x['mode'],x['level']))==sorted(rebuilt,key=lambda x:(x['seed'],x['mode'],x['level']))
 dump(H/'REBUILD.json',{'sets_equal':True,'reports_equal':True,'fibres':6,'levels':len(rebuilt)});now('rebuild end')
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='freeze':freeze()
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='execute':execute()
