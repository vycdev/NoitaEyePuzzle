"""Freeze and execute the bundled independent Tropical red-team replay."""
from sh1223_common import *
def freeze():
 clock('stage2_crosscheck_freeze');old=ROOT/'results/marathon108_1216_20261109';cases=[]
 for tag in [*[f'gate_TROPICAL_GUARD83_{j}'for j in range(4)],'Eye_TROPICAL_GUARD83']:
  seal=read(old/('SEAL_'+tag+'.json'));assert pin(ROOT/seal['input']['path'])==seal['input'];cases.append(dict(tag=tag,input=seal['input'],cap=3600,expected='UNSAT' if tag.startswith('Eye') else 'SAT_SAME_TEXT'))
 dump('CROSSCHECK_FREEZE1223',dict(utc=utc(),cleanroom=pin(ROOT/'scripts/sh1223_cleanroom.py'),reference='TROPICAL_GUARD83 pinned at cddc76945; own legacy copy changes only import to task-local resource paths.',reference_copy=pin(ROOT/'scripts/sh1223_legacy.py'),fresh_cases=32,fresh_seed=1223210000,fresh_rule='32full1027-cell iid A27 packets, all16orientations twice; compare literal ciphertext and a supplied-key cleanroomR decode, plus unconstrained prior gate replay.',cases=cases,answers='Read1216gate answer files only after all four new gate replay outputs are sealed; no new owner-gate credit.',Eye_access='Exactly one legacy frozen Eye input replay, cap3600, after pushed freeze. No model changes after Eye.',disagreement='A different ciphertext, nonSAT gate, wrong gate text, or EyeSAT stops solver stages; caps are incomplete/UNKNOWN, not semantic disagreement.',encoding='No copy equality constraints; legacy entrances exactly as1216; channel all83inverse names, slot=3letter+(charge mod3), transition table; one solver thread.'))
 checkpoint('stage2 clean-room crosscheck and named legacy Eye replay freeze')
def synth():
 import sh1223_cleanroom as c
 import sh1223_legacy as legacy
 clock('stage2_crosscheck_synthetic');d=legacy.designs()[2];rows=[]
 for j in range(32):
  disk('cleanroom_supplied_control:'+str(j));rng=random.Random(1223210000+j);pt=[[rng.randrange(27)for _ in range(n)]for n in L];key=j%16;sigma=rng.sample(range(83),83)
  ct=legacy.encode(d,key,sigma,pt);assert c.encode(key,sigma,pt)==ct
  out=c.solve(dict(ct=ct,keys=[key],sigma=sigma),60);assert out['status']=='SAT' and out['plaintext']==pt
  rows.append(dict(case=j,key=key,cells=1027,status='SAT',correct=1027,seconds=out['seconds'],ciphertext_agrees=True))
 dump('CROSSCHECK_SYNTH1223',dict(utc=utc(),status='PASS',cases=32,cells=32864,rows=rows));print('CLEANROOM32PASS',flush=True)
def prepare_inputs():
 freeze=read(R/'CROSSCHECK_FREEZE1223.json');entries=[]
 for row in freeze['cases']:
  p=ROOT/row['input']['path'];assert pin(p)==row['input'];old=read(p);tag='cross_'+row['tag'];spec=dict(ct=old['ct'],variant='LEGACY');ip=G/'inputs'/(tag+'.json');write(ip,spec);entries.append(dict(tag=tag,input=pin(ip),cap=row['cap'],expected=row['expected']))
 dump('CROSSCHECK_INPUT_SEAL1223',dict(utc=utc(),entries=entries,solver_receives_no_answers=True));return entries
def grade():
 from sh1223_cleanroom import encode
 clock('stage2_crosscheck_grade');freeze=read(R/'CROSSCHECK_FREEZE1223.json');seals=read(ROOT/'results/marathon108_1216_20261109/GATE_INPUT_SEAL1216_TROPICAL_GUARD83.json');rows=[];agree=True
 # Hash every output first, then open synthetic answer files only.
 outputs={r['tag']:pin(G/'outputs'/('cross_'+r['tag']+'.json'))for r in freeze['cases'] if (G/'outputs'/('cross_'+r['tag']+'.json')).exists()};dump('CROSSCHECK_OUTPUT_SEAL1223',dict(utc=utc(),outputs=outputs,sealed_before_answers=True))
 for row in freeze['cases']:
  tag=row['tag'];op=G/'outputs'/('cross_'+tag+'.json')
  if not op.exists():rows.append(dict(tag=tag,status='UNRUN_TIME_LIMIT'));continue
  o=read(op);r=dict(tag=tag,status=o['status'],seconds=o['seconds'],expected=row['expected'])
  if tag.startswith('Eye'):r['agrees']=o['status']=='UNSAT';r['disagreement']=o['status']=='SAT'
  elif o['status']=='SAT':
   a=seals['answers'][tag];assert pin(ROOT/a['path'])==a;answer=read(ROOT/a['path']);correct=sum(x==y for a,b in zip(o['plaintext'],answer['plaintext'])for x,y in zip(a,b));ct=read(G/'inputs'/('cross_'+tag+'.json'))['ct'];assert encode(o['key'],o['sigma'],o['plaintext'])==ct
   r.update(correct=correct,total=1027,agrees=correct==1027,disagreement=correct!=1027)
  else:r.update(agrees=False,disagreement=o['status']=='UNSAT')
  agree=agree and r.get('agrees',False);rows.append(r)
 dump('CROSSCHECK1223',dict(utc=utc(),status='PASS' if agree and len(rows)==5 else 'DISAGREEMENT' if any(r.get('disagreement')for r in rows) else 'INCOMPLETE_CAPPED_OR_UNRUN',rows=rows,solver_stop=any(r.get('disagreement')for r in rows),synthetic32=pin(R/'CROSSCHECK_SYNTH1223.json'),new_gate_credit=0))
if __name__=='__main__':{'freeze':freeze,'synth':synth,'inputs':prepare_inputs,'grade':grade}[sys.argv[1]]()
