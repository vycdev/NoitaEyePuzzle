"""Step 491: answer-free projection and independent return/histogram measurements."""
import collections, hashlib, itertools, json, pathlib, statistics, sys
D=pathlib.Path(__file__).resolve().parent
SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon28_game_dev_ciphers_20261030')
G=D/'generated'
ARMS=('K0','SUM83','AFF83','HASH8','TAB83','LCG82')
OPEN=(24,24,24,5,9,5,20,20,20)
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
 return {'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def project():
 manifest=json.loads((SRC/'GENERATED_MANIFEST.json').read_text())
 expected={pathlib.Path(x['path']).relative_to('results/marathon28_game_dev_ciphers_20261030').as_posix():x for x in manifest}
 seals={};inventory={}
 for cohort in ('main','main_v2'):
  for name in ('jobs.json','packets.jsonl'):
   rel=f'generated/{cohort}/{name}'; p=SRC/rel; got=digest(p); assert all(got[k]==expected[rel][k] for k in got); seals[rel]=got
  jobs=json.loads((SRC/f'generated/{cohort}/jobs.json').read_text()); assert len(jobs)==192
  expected_jobs={(j['trial'],j['id']) for j in jobs}; assert len(expected_jobs)==192
  records=[]; seen=set();langs=collections.Counter()
  with (SRC/f'generated/{cohort}/packets.jsonl').open() as f:
   for line in f:
    packet=json.loads(line)
    q={k:packet[k] for k in ('trial','id','control','language','S','H')}
    del packet
    arm=q['id'].removesuffix('_NULL'); assert arm in ARMS and (q['trial'],arm) in expected_jobs
    assert q['control']==q['id'].endswith('_NULL'); q['parent']=arm
    ident=(q['trial'],q['id']); assert ident not in seen; seen.add(ident); langs[q['language']]+=1
    records.append(q)
  assert len(records)==384 and len(seen)==384 and langs=={'en':192,'fi':192}
  assert all((trial,arm+suffix) in seen for trial,arm in expected_jobs for suffix in ('','_NULL'))
  target=G/(cohort+'_projection.jsonl')
  with target.open('w') as f:
   for q in records:f.write(json.dumps(q,sort_keys=True,separators=(',',':'))+'\n')
  inventory[cohort]={'jobs':len(jobs),'packets':len(records),'groups':len({q['trial'] for q in records}),'languages':dict(langs),'projection':digest(target)}
 for name in ('REPRODUCE.md','GENERATED_MANIFEST.json','INPUT_CLOSURE.json','DESIGN.json','MAIN_FREEZE.json','AMENDED_MAIN_FREEZE.json','AMENDMENT.json'):
  seals[name]=digest(SRC/name)
 dump(D/'INPUT_SEALS.json',{'sources':seals,'inventory':inventory})
def check_h(S,H):
 for h in H:
  i,j=h['i'],h['j']; a,b=h['start'],h['other_start']; n=h['length']
  assert 0<=i<j<len(S) and a>=0 and b>=0 and h['end']==a+n and h['other_end']==b+n and h['offset']==b-a
  x,y=S[i][a:a+n],S[j][b:b+n]; assert len(x)==len(y)==n
  forward={};back={}
  for u,v in zip(x,y):
   assert u not in forward or forward[u]==v
   assert v not in back or back[v]==u
   forward[u]=v;back[v]=u
  assert dict(h['arrows'])==forward and h['distinct']==len(forward) and h['strength']==n-len(forward) and h['literal_equalities']==sum(u==v for u,v in zip(x,y))
def measure(S,H):
 check_h(S,H)
 lag=[0]*64; runs=[]
 for a,b in itertools.combinations(S,2):
  d=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
  if not 0<d<min(len(a),len(b)):continue
  n=0
  for k in range(1,66):
   hit=k<=64 and d+k<min(len(a),len(b)) and a[d+k]==b[d+k]
   if hit:lag[k-1]+=1;n+=1
   elif n:runs.append(n);n=0
 # Structurally separate list/groupby audit.
 lag2=[0]*64;runs2=[]
 for a,b in itertools.combinations(S,2):
  diffs=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
  if not diffs or diffs[0]==0:continue
  d=diffs[0]; bits=[d+k<min(len(a),len(b)) and a[d+k]==b[d+k] for k in range(1,65)]
  lag2=[x+y for x,y in zip(lag2,bits)]
  runs2.extend(len(list(g)) for v,g in itertools.groupby(bits) if v)
 assert lag==lag2 and sorted(runs)==sorted(runs2)
 def flat(values):
  c=collections.Counter(values); n=sum(c.values()); return (83*sum(v*v for v in c.values())-n*n)/n if n else None
 mask=[set(range(n)) for n in OPEN]; covered=[set(x) for x in mask]
 for h in H:
  covered[h['i']].update(range(h['start'],h['end']));covered[h['j']].update(range(h['other_start'],h['other_end']))
 def values(m):return (v for i,s in enumerate(S) for t,v in enumerate(s) if t not in m[i])
 s2=sum(lag[:32]);den=sum(lag);num=sum(x for x in runs if x>=2)
 assert den==sum(runs)
 return dict(S2=s2,E8=sum(lag[:8])/s2 if s2 else None,lag_counts=lag,Lmax=max(runs,default=0),N4=sum(x>=4 for x in runs),N8=sum(x>=8 for x in runs),RF_numerator=num,RF_denominator=den,RF=num/den if den else None,flatness=flat(itertools.chain.from_iterable(S)),b=flat(values(mask)),bc=flat(values(covered)),doubles=sum(x==y for s in S for x,y in zip(s,s[1:])))
if __name__=='__main__':
 if sys.argv[1]=='project':project()
