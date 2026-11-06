"""Read-only independent recount and seed replay; no puzzle naming search."""
from ud1100_common import *
from ud1100_models import member,NAMES,SIZES

def recount():
 ns=dict(globals());defs(ROOT/'scripts/m88_1098_independent.py',{'physical'},ns);m88physical=ns['physical']
 ns=dict(globals());defs(ROOT/'scripts/m87_1091_recount.py',{'physical'},ns);bankphysical=ns['physical']
 cached={}
 def oldtable(inp):
  m=inp['recipe'];ct=inp['ciphertext'];key=canon(m)+canon(list(map(len,ct)))
  if key not in cached:cached[key]=(m88physical if 'family' in m else bankphysical)(m,ct)
  return cached[key]
 inputs={};certificates=0;facts=0;deleted=0
 def getinput(p):
  key=p['path']
  if key not in inputs:
   assert pin(ROOT/key)==p;inputs[key]=read(ROOT/key)
  return inputs[key]
 def core(c,d):
  nonlocal certificates,facts,deleted
  T=oldtable(d);fs=c['facts'];n=d['recipe']['n'];candidates=list(range(n))
  for f in fs:
   b,t=f['body'],f['offset'];assert d['ciphertext'][b][t]==f['glyph']==c['glyph'];assert sorted(T[b][t])==f['sites'];candidates=[x for x in candidates if x in f['sites']];facts+=1
  assert not candidates
  assert len(c['removal_witnesses'])==len(fs)
  for i,w in enumerate(c['removal_witnesses']):
   assert w['removed']==[fs[i]['body'],fs[i]['offset']]
   assert all(w['sat_site'] in f['sites'] for j,f in enumerate(fs) if i!=j);deleted+=1
  certificates+=1
 for r in read(G/'stage1_cores.json')['cores']:core(r['core'],getinput(r['input']))
 motif=read(G/'all_motif_cores.json')['rows']
 for r in motif:core(r['core'],getinput(r['input']))
 # The fixed two-fact proof is separately checked under all399 consumed rules.
 fact=read(G/'fact_cores.json')['rows'];labels={r['label']:r for r in motif}
 for r in fact:core(r['core'],getinput(labels[r['label']]['input']))
 checks=read(G/'stage1_checks.json');domaincalls=0
 for r in checks['calls']:
  d=getinput(r['input']);T=oldtable(d);domain={y:list(range(d['recipe']['n'])) for body in d['ciphertext'] for y in body}
  for b,body in enumerate(d['ciphertext']):
   for t,y in enumerate(body):domain[y]=[x for x in domain[y] if x in T[b][t]]
  o=read(ROOT/r['output']['path']);assert {str(k):v for k,v in domain.items()}==o['initial_domains'];assert any(not v for v in domain.values());domaincalls+=1
 for r in checks['plants']:
  d=getinput(r['input']);T=oldtable(d);domain={y:set(range(d['recipe']['n'])) for body in d['ciphertext'] for y in body}
  for b,body in enumerate(d['ciphertext']):
   for t,y in enumerate(body):domain[y]&=set(T[b][t])
  assert all(domain.values())
 family_members=0;prefix_hashes=[]
 for name,size in zip(NAMES,SIZES):
  count=0
  for k in (range(size) if size<=1024 else [0]):
   m=member(name,k);T=m88physical(m,[[0]*49 for _ in range(9)])
   for b in range(9):
    for t in range(49):assert set(T[b][t])=={(x+t)%83 for x in m['bank']}
   assert all((x+1)%83 not in m['bank'] for x in m['bank']);count+=1
  family_members+=count;prefix_hashes.append(dict(family=name,checked=count,member_count=size,all_disjoint=True))
 result=dict(status='PASS',historical_domain_calls=domaincalls,all_domain_agreements=True,gate_plants=len(checks['plants']),certificate_records=certificates,occurrence_facts=facts,single_deletion_witnesses=deleted,independent_rule_tables=len(cached),finite_proposal_members_recounted=family_members,OCTAVE24_representative=1,OCTAVE24_other_keys='Symbolic prefix independence proved in UNARY_SCREEN1100; all24bits affect only t>=49.',families=prefix_hashes,method='Original independent1094/1098physical rule reconstruction (not census) independently replays the new checker certificates and scalar unary domains. No naming search, selector, or Eye run.')
 if '--verify-only' not in sys.argv:write(R/'RECOUNT1100.json',result)
 return result

def replay():
 checks=0;newplants=0;edits=0;chars=0
 # Regenerate the exact240random small rule tables and compare the exhaustive
 # status through direct source-rank pairs; all namings preserve equality.
 rng=random.Random(1100020000);rs=read(G/'screen_reduced.json')['rows'];namings=0;encodings=0
 for i,r in enumerate(rs):
  n=4+i%3;A=1+rng.randrange(n-1);bodies=2+i%2;h=3+i%3;bank=rng.sample(range(n),A);T=[]
  for b in range(bodies):
   p=list(range(n));rng.shuffle(p);phase=rng.randrange(n);speed=1+rng.randrange(n-1);T.append([[p[(x+phase+speed*t)%n] for x in bank] for t in range(h)])
  yes=any(T[b][t][a]==T[c][t+1][z] for b in range(bodies) for c in range(bodies) if c!=b for t in range(h-1) for a in range(A) for z in range(A))
  assert r['admits_F']==yes and r['n']==n and r['A']==A and r['bodies']==bodies and r['horizon']==h
  assert r['all_namings']==math.factorial(n);assert r['all_source_pair_choices']==math.factorial(n)*bodies*(bodies-1)*(h-1)*A*A
  namings+=r['all_namings'];encodings+=r['all_source_pair_choices'];checks+=3
 rng=random.Random(1100021000)
 for admit in [True,False]:
  for i in range(4):
   gaps=[2]*7+[3]*11+[4]*9;random.Random(10980017+i*31).shuffle(gaps);bank=[sum(gaps[:a]) for a in range(27)];T=[]
   for b,length in enumerate(L):T.append([[ (x+t+int(admit and b==4))%83 for x in bank] for t in range(length)])
   pt=[[rng.randrange(27) for _ in range(length)] for length in L];sig=list(range(83));rng.shuffle(sig);w=None
   if admit:
    for b in range(9):
     for c in range(9):
      if b==c:continue
      for t in range(48):
       common=sorted(set(T[b][t])&set(T[c][t+1]))
       if common:
        x=common[0];w=(b,t,c,t+1,x,T[b][t].index(x),T[c][t+1].index(x));break
      if w:break
     if w:break
    b,t,c,u,x,a,z=w;pt[b][t]=a;pt[c][u]=z
   ciphertext=[[sig[T[b][t][a]] for t,a in enumerate(body)] for b,body in enumerate(pt)]
   p=G/f'controls/screen_{"admit" if admit else "forbid"}_{i}.json';d=read(p);assert d['bank']==bank and d['rule_tables']==T and d['plaintext']==pt and d['naming']==sig and d['ciphertext']==ciphertext
   assert d['screen']['admits_F']==admit;newplants+=1;checks+=6;chars+=sum(map(len,pt))
 # A minimum one-cell insertion is reconstructed from each stored parent.
 for r in read(R/'FACT_POSITIVES1100.json')['plants']:
  d=read(ROOT/r['artifact']['path']);child=copy.deepcopy(d['parent']);b,t=d['destination'];j,u=d['source'];child[b][t]=child[j][u];assert child==d['edited'] and sum(a!=z for x,y in zip(child,d['parent']) for a,z in zip(x,y))==1
  assert list(map(len,child))==L and not any(a==z for row in child for a,z in zip(row,row[1:]));assert all(lcp(child[i],child[j])==k for i,j,k in TREE);assert [a==z for a,z in zip(child[0][:49],child[1][:49])]==MASK;edits+=1;checks+=4
 result=dict(status='PASS',random_reduced_members=len(rs),all_namings_replayed_by_bijection_invariance=namings,literal_pair_encodings_recounted=encodings,full_size_synthetic_plants=newplants,planted_characters=chars,minimal_prior_plant_edits=edits,deterministic_checks=checks,fresh_recovery_gates=0,Eye_solver_replay=False,seeds=[1100020000,1100021000],method='Independent regeneration from RNG seeds and literal bank/phase formulas, not calling screen/reduced/full_plants generation functions.')
 if '--verify-only' not in sys.argv:write(R/'SEED_REPLAY1100.json',result)
 return result

def main():
 clock('stage4_verify_before');print(canon(recount()),flush=True);print(canon(replay()),flush=True);clock('stage4_verify_complete')
if __name__=='__main__':main()
