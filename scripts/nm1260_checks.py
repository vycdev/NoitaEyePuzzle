"""Fitted-table integration and finite exhaustive TC practice-puzzle checks."""
from nm1260_solver import *

def tiny(p,output):
 """Compare all fitted-ranked certificates with an independent finite census.

The production heuristic must also return a certificate, so exact enumeration
cannot hide a failed fitted-table integration check.
"""
 out=solve(p,output);n=p['n'];a=p['a'];assert out['keys'],'FITTED_HEURISTIC_NO_TINY_KEY'
 probs=np.load(str(output)+'.marginals.npy');Q=np.load(str(output)+'.names.npy');rs=model.banks(n,a);perms=list(itertools.permutations(range(n)));qs=np.asarray(perms);domains=[];ranked=[]
 for j in range(a):
  d=[]
  for perm in perms:
   TT=[list(range(n)) for _ in range(a)];TT[j]=list(perm)
   if model.legal(TT,n,a,2):d.append(list(perm))
  got,_=candidates(probs[j],j,rs,limit=None,exhaustive=True);assert {tuple(x) for x in d}=={tuple(x['row']) for x in got};domains.append(d);ranked.append([x['row'] for x in got])
 brute=set();converted=set();tuples=0
 ctflat=[y for rr in p['ciphertext'] for y in rr]
 # Independent numeric deck paths; explicitly test every q permutation.
 for TT in itertools.product(*domains):
  path=[]
  for text in p['crib']:
   deck=list(range(n))
   for x in text:
    path.append(deck[rs[x]]);rot=deck[1:]+deck[:1];deck=[rot[v] for v in TT[x]]
  good=np.all(qs[:,ctflat]==np.asarray(path),axis=1);tuples+=len(qs)
  for qi in np.flatnonzero(good):brute.add((tuple(map(tuple,TT)),tuple(qs[qi].tolist())))
 # Enumerate fitted-ranked legal moves, infer reset names from observed paths,
 # and enumerate unused-name completions in fitted-log-score order.
 best_score=-float('inf')
 for TT in itertools.product(*ranked):
  mapping={};used={};consistent=True
  for text,ct in zip(p['crib'],p['ciphertext']):
   deck=list(range(n))
   for x,y in zip(text,ct):
    v=deck[rs[x]]
    if (y in mapping and mapping[y]!=v) or (v in used and used[v]!=y):consistent=False;break
    mapping[y]=v;used[v]=y;deck=[deck[(u+1)%n] for u in TT[x]]
   if not consistent:break
  if not consistent:continue
  missing=[g for g in range(n) if g not in mapping];values=[v for v in range(n) if v not in used]
  for rem in itertools.permutations(values):
   qq=[mapping.get(g,-1) for g in range(n)]
   for g,v in zip(missing,rem):qq[g]=v
   key=replay(p,list(TT),qq)
   if key:
    sig=(tuple(map(tuple,TT)),tuple(qq));converted.add(sig)
    score=sum(float(np.log(np.maximum(probs[j,np.arange(n),TT[j]],1e-250)).sum()) for j in range(a))+float(np.log(np.maximum(Q[np.arange(n),qq],1e-250)).sum());best_score=max(best_score,score)
 assert brute==converted and brute,'FITTED_CONVERTER_CENSUS_MISMATCH'
 assert (tuple(map(tuple,out['keys'][0]['T'])),tuple(out['keys'][0]['q'])) in brute
 out['exhaustive']=dict(n=n,a=a,brute_keys=len(brute),converted_keys=len(converted),tuples=tuples,sets_equal=True,fitted_tables=True,production_certified=True,best_fitted_legal_score=best_score)
 write(output,out);return out

def main():
 clock('stage1_begin');rows=[];tinyrows=[];faults=[]
 for i in range(10):
  p,answer=plant('EN' if i<5 else 'FI',1260000001000+i,0,30,'K');write(G/'answers'/f'roundtrip{i}.json',answer);o,r=launch(f'roundtrip{i}',p);assert o['keys'];rows.append(r)
  if i==0:
   bad=[z[:] for z in p['ciphertext']];bad[0][0]=next(x for x in range(83) if x not in (bad[0][0],bad[0][1]));post=[];rs=model.banks(83,27)
   for text in answer['plaintext']:
    deck=[answer['q'].index(v) for v in range(83)];rr=[]
    for x in text:
     deck=deck[1:]+deck[:1]
     for u,v in model.canonical_tape(answer['T'][x]):deck[u],deck[v]=deck[v],deck[u]
     rr.append(deck[rs[x]])
    post.append(rr)
   for tag,ct in [('reset_fault',bad),('timing_fault',post)]:
    out,rec=launch(tag,dict(p,ciphertext=ct));assert not out['keys'] and out['status']=='UNSAT';faults.append(rec)
 dump('ROUNDTRIPS1260',dict(status='PASS',cases=10,characters=10270,rows=rows));dump('FAULTS1260',dict(status='PASS',rows=faults))
 for i,(n,a) in enumerate(((6,2),(7,2),(8,2),(6,3))):
  clock('tiny_'+str(i));rng=random.Random(1260000002000+i);key=model.uniform_key(1260000002100+i,n,a);text=[[rng.randrange(a) for _ in range(21+i)],[rng.randrange(a) for _ in range(25+i)]]
  p=dict(n=n,a=a,crib=text,ciphertext=model.physical(text,key['T'],key['q'],n,a),fixed_actions={'0':key['T'][0]},cap=90,copies=[],soft_seconds=20,soft_iterations=240,fold_words=True)
  out,r=launch('tiny'+str(i),p,'tiny');assert out['exhaustive']['sets_equal'];tinyrows.append(dict(r,check=out['exhaustive']));dump('TINY1260',dict(status='RUNNING',rows=tinyrows))
 dump('TINY1260',dict(status='PASS',rows=tinyrows));checkpoint('Stage1 fitted tiny checks and full-key round trips pass')
 dec=[]
 for k in (1,4,8):
  for i,lang in enumerate(('EN','FI')):
   p,answer=plant(lang,1260000003000+k*10+i,k,600);write(G/'answers'/f'control_k{k}_{lang}.json',answer);out,r=launch(f'control_k{k}_{lang}',p);dec.append(dict(r,k=k,language=lang));dump('LADDER_CONTROLS1260',dict(status='RUNNING',rows=dec))
   if not out['keys']:
    dump('CONTROLS1260',dict(status='FAIL',stop=f'Names-unknown k{k} {lang} qualification returned no legal key',rows=dec));checkpoint('Stage1 qualification stop recorded');return
 source=ROOT/'generated/rd1256/inputs/pilot26_plant1_FI.json';expected=next(c['input'] for c in read(ROOT/'results/tcround_1256_20261110/INPUTS_pilot26.json')['cases'] if c['tag']=='pilot26_plant1_FI');assert pin(source)==expected;p=read(source);out,r=launch('supplied_names_k26',p);r['exact1256input']=expected
 dump('CONTROLS1260',dict(status='PASS' if out['keys'] else 'FAIL',known_roundtrips=10,rejected_faults=2,tiny_sets=4,names_unknown_certified=len(dec),supplied_names_k26=r,stop=None if out['keys'] else 'Names-supplied k26 qualification failed'));checkpoint('Stage1 names-unknown qualification completed')

if __name__=='__main__':main()
