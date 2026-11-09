"""Exact decoder controls, then prospectively sealed bilingual puzzle pilots."""
from m108_1216_engine import *
from m108_1216_solver import solve
from m108_1216_sources import source_packet
import copy
def call(spec,cap=30):
 # Inline controls are one solver batch in this owned worker; disk before each.
 disk('control_solver');return solve(spec,cap)
def controls(d):
 rows=[];rng=random.Random(1216360000+d['index'])
 for j in range(12):
  n=[3,4,6,50,51,52][j%6];pt=[[rng.randrange(27) for _ in range(n)] for _ in range(2)];pt[1][-2:]=[rng.randrange(2),rng.randrange(2)]
  keys=[j%16,(j+1)%16];sigma=rng.sample(range(83),83);ct=encode(d,keys[0],sigma,pt);crib=copy.deepcopy(pt);crib[1][-2:]=[-1,-1];literal=set()
  for k in keys:
   for vs in itertools.product(range(2),repeat=2):
    p=copy.deepcopy(pt);p[1][-2:]=vs;z=independent(d,k,list(range(83)),p)
    if pattern(sum(z,[]))==pattern(sum(ct,[])):literal.add((k,*vs))
  found=set();attempts=[]
  for k in keys:
   blocked=[]
   while True:
    spec=dict(host=d,ct=ct,keys=[k],crib=crib,alphabet=[0,1],block_plaintexts=blocked)
    o=call(spec,25);attempts.append(dict(key=k,status=o['status'],seconds=o['seconds']))
    assert o['status'] in ('SAT','UNSAT'),(d['name'],'reduced',j,o)
    if o['status']=='UNSAT':break
    v=(k,*o['plaintext'][1][-2:]);assert v not in found;found.add(v);blocked.append(o['plaintext'])
  assert found==literal,(d['name'],j,found,literal)
  rows.append(dict(case=j,cells=2*n,keys=keys,unknown_source_cells=2,alphabet=2,literal_tuples=8,literal_projected_solutions=sorted(literal),solver_projected_solutions=sorted(found),unused_naming_completions_quotiented=True,crosses49=n>49,attempts=attempts))
 # Full supplied-key recovery of a fresh distinct synthetic packet.
 pt=[[rng.randrange(27) for _ in range(n)] for n in L];key,sigma=draw(1216370000+d['index'],d);ct=encode(d,key,sigma,pt);assert independent(d,key,sigma,pt)==ct
 o=call(dict(host=d,ct=ct,keys=[key],sigma=sigma),60);assert o['status']=='SAT' and o['plaintext']==pt
 full=dict(status=o['status'],correct=1027,seconds=o['seconds'],independent_replay=True)
 faults=[]
 for spec in [dict(host=d,ct=[[17],[17]],crib=[[0],[4]]),dict(host=d,ct=[[17],[18]],crib=[[0],[0]])]:
  o=call(spec,30);assert o['status']=='UNSAT';faults.append(dict(status=o['status'],seconds=o['seconds']))
 mutants=[]
 for b,t in [(0,0),(8,L[8]-1)]:
  z=copy.deepcopy(ct);z[b][t]=(z[b][t]+1)%83;o=call(dict(host=d,ct=z,keys=[key],sigma=sigma,crib=pt),30);assert o['status']=='UNSAT';mutants.append(dict(kind='ciphertext',body=b,cell=t,status=o['status']))
 for mode in ('state_frozen','extra_reset49'):
  z=[]
  for b,row in enumerate(pt):
   rr=[];s=0
   for t,a in enumerate(row):
    s=before(b,t,s)
    if mode=='state_frozen' or (mode=='extra_reset49' and t==49):s=0
    rr.append(sigma[emit(d['index'],key,b,t,s,a)]);s=advance(d['index'],s,a)
   z.append(rr)
  assert z!=ct,(d['name'],mode,'ineffective mutant');o=call(dict(host=d,ct=z,keys=[key],sigma=sigma,crib=pt),30);assert o['status']=='UNSAT';mutants.append(dict(kind=mode,status=o['status']))
 # Four genuine legal contrast packets preserve the complete first49 and
 # copied cores/borders of a physical witness, modifying only later source.
 base=read(ROOT/read(R/'ADMISSION1216.json')['rows'][d['index']]['physical']['artifact']['path']);contrasts=[]
 from m108_1216_stage2 import physical_metrics
 for j in range(4):
  for attempt in range(1000):
   p=copy.deepcopy(base['plaintext']);b=rng.randrange(9);lo=ALIGN[b]+35;t=rng.randrange(lo,L[b]);p[b][t]=(p[b][t]+1+rng.randrange(26))%27
   c=encode(d,base['key'],base['sigma'],p);met=physical_metrics(c)
   if met['labels']==83 and met['no_doubles'] and met['forks'] and met['mask'] and met['isomorphs']==18 and c!=base['ciphertext']:break
  else:raise RuntimeError('CONTRAST_CONSTRUCTION_LIMIT')
  assert all(a[:49]==b[:49] for a,b in zip(c,base['ciphertext']));assert independent(d,base['key'],base['sigma'],p)==c
  o=call(dict(host=d,ct=c,keys=[base['key']],sigma=base['sigma']),60);assert o['status']=='SAT' and o['plaintext']==p
  pp=G/f'answers/contrast_{d["name"]}_{j}.json';write(pp,dict(host=d,key=base['key'],sigma=base['sigma'],plaintext=p,ciphertext=c));contrasts.append(dict(case=j,status='SAT',metrics=met,seconds=o['seconds'],artifact=pin(pp),first49_preserved=True,source_changes=1))
 rec=dict(name=d['name'],status='PASS',reduced=rows,supplied_key=full,proved_faults=faults,mutants=mutants,contrasts=contrasts)
 dump('CONTROLS1216_'+d['name'],rec);return rec
def prepare():
 clock('stage3_start');ret=read(R/'ROOT1216.json')['retained'];ds=[d for d in read(R/'HOSTS1216.json')['hosts'] if d['name'] in ret]
 # Build only new owned sources/binaries. This copied detector additionally
 # retains literal copied spans, a disclosed strengthening of the null lock.
 src=(ROOT/'scripts/pfx1209_nullnative.cpp').read_text().replace('||4*literal>width','')
 (ROOT/'scripts/m108_1216_detect.cpp').write_text(src)
 for name,src,args in [('replay','m108_1216_replay.cpp',[]),('independent.dylib','m108_1216_detect.cpp',['-dynamiclib'])]:
  rr=run(['/usr/bin/clang++','-O2','-std=c++17',*args,str(ROOT/'scripts'/src),'-o',str(G/name)],'build_'+name,120);assert rr['code']==0,rr
 # Independent full physical audit covers every proposal, before recovery use.
 audits=[]
 for d in read(R/'HOSTS1216.json')['hosts']:
  for j in range(2):
   rng=random.Random(1216350000+d['index']*10+j);p=[[rng.randrange(27) for _ in range(n)] for n in L];k,s=draw(1216355000+d['index']*10+j,d);assert independent(d,k,s,p)==encode(d,k,s,p);audits.append(dict(name=d['name'],case=j,characters=1027))
 dump('INDEPENDENT_ENCODER1216',dict(status='PASS',cases=32,characters=32864,rows=audits,source=pin(ROOT/'scripts/m108_1216_replay.cpp'),binary=pin(G/'replay')))
 recs=[]
 for d in ds:
  clock('controls:'+d['name']);recs.append(controls(d));print('CONTROLS',d['name'],'PASS',flush=True)
 from m108_1216_null import matched
 nulltests=[]
 for d in ds:
  a=read(ROOT/recs[[r['name'] for r in recs].index(d['name'])]['contrasts'][0]['artifact']['path']);x=matched(a['ciphertext'],1216390000+d['index']);y=matched(a['ciphertext'],1216390000+d['index']);assert x==y and x['status']=='PASS';nulltests.append(dict(name=d['name'],certificate=x['certificate'],seed_replayed=True))
 dump('CONTROLS1216',dict(status='PASS',hosts=[x['name'] for x in recs],independent_cases=32,reduced_sets=12*len(ds),nulls=nulltests))
 stage3_start=next(json.loads(x)['utc'] for x in (R/'CLOCK1216.jsonl').read_text().splitlines() if json.loads(x)['stage']=='stage3_start')
 dump('PILOT_FREEZE1216',dict(utc=utc(),hosts=[d['name'] for d in ds],rung='R: ciphertext-only, no crib, naming, source book or language score supplied',cap_seconds=1800,stage3_deadline=(dt.datetime.fromisoformat(stage3_start)+dt.timedelta(minutes=50)).isoformat(),launch_order='EN then FI then matched null per host; no partial cap launches',orientation_scheduling='16 equal per-orientation caps, cap/16 each; completeUNSAT requires all16 complete; one CP-SAT thread per child, at most2 children',
  seeds={d['name']:dict(EN=1216400000+d['index']*100,FI=1216400001+d['index']*100,null=1216410000+d['index']) for d in ds},
  source_roles='Fresh pilot book per language, never panel or calibration. Same frozen segmented source.',
  null_rule='Matched four-cell block shuffles, allfirst49 plus maximal rich isomorph spans/borders (including literal copies) locked; per-body histogram, lengths and openings preserved, >=30changes, no common renaming; no recovery-conditioned selection.',
  POWERED='Both EN/FI recover>=1007/1027, legal complete re-encryption and all residuals certified by planted and recovered keys; one null run at same cap',
  controls=pin(R/'CONTROLS1216.json'),solver=pin(ROOT/'scripts/m108_1216_solver.py'),model=pin(ROOT/'scripts/m108_1216_models.py'),root=pin(ROOT/'scripts/m108_1216_root.py'),independent=pin(ROOT/'scripts/m108_1216_replay.cpp'),null=pin(ROOT/'scripts/m108_1216_null.py')))
 checkpoint('stage3 exact fallback controls and PILOT_FREEZE1216 before fresh inputs')
def pilots():
 clock('stage3_pilots');freeze=read(R/'PILOT_FREEZE1216.json');ds=[d for d in read(R/'HOSTS1216.json')['hosts'] if d['name'] in freeze['hosts']];entries=[];answers={};inputs=[]
 from m108_1216_null import matched
 for d in ds:
  for lang in ('EN','FI'):
   seed=freeze['seeds'][d['name']][lang];book=next(x['book'] for x in read(R/'SOURCES1216.json')['books'] if x['language']==lang and x['role']=='pilot');p,prov=source_packet(lang,seed,book=book);k,s=draw(seed+9000000,d);ct=encode(d,k,s,p);a=dict(host=d,key=k,sigma=s,plaintext=p,ciphertext=ct,provenance=prov);tag='pilot_'+d['name']+'_'+lang;ap=G/f'answers/{tag}.json';write(ap,a);answers[tag]=pin(ap);entries.append((tag,dict(host=d,ct=ct),1800))
   if lang=='EN':
    z=matched(ct,freeze['seeds'][d['name']]['null']);assert z['status']=='PASS';np=G/f'answers/{tag}_null_certificate.json';write(np,z['certificate']);entries.append(('pilot_'+d['name']+'_null',dict(host=d,ct=z['ciphertext']),1800))
 dump('PILOT_INPUT_SEAL1216',dict(utc=utc(),answers=answers,inputs=[dict(tag=t,spec_hash=hashlib.sha256(json.dumps(s,sort_keys=True).encode()).hexdigest()) for t,s,c in entries],no_answers_to_solver=True))
 entries.sort(key=lambda e:(freeze['hosts'].index(e[0][6:].rsplit('_',1)[0]),{'EN':0,'FI':1,'null':2}[e[0].rsplit('_',1)[1]]))
 outs=wave(entries,'pilot1216',dt.datetime.fromisoformat(freeze['stage3_deadline']));dump('PILOT_OUTPUT_SEAL1216',dict(utc=utc(),outputs={tag:pin(G/f'outputs/{tag}.json') for tag in outs},all_outputs_sealed_before_answers=True))
 rows=[]
 for d in ds:
  grades=[]
  for l in ('EN','FI'):
   tag='pilot_'+d['name']+'_'+l;grades.append(dict(language=l,**grade(outs[tag],d,read(ROOT/answers[tag]['path']),1800)))
  powered=all(x['success'] for x in grades);row=dict(name=d['name'],plants=grades,null=outs['pilot_'+d['name']+'_null']['status'],POWERED=powered);rows.append(row);print('PILOT',row,flush=True)
 dump('PILOT1216',dict(utc=utc(),rows=rows,POWERED=[r['name'] for r in rows if r['POWERED']],no_Eye_call=True));clock('stage3_complete');checkpoint('stage3 sealed bilingual pilots and power verdicts')
if __name__=='__main__':prepare() if sys.argv[1]=='prepare' else pilots()
