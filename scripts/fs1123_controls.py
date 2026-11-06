"""Frozen symbolic-model controls and independent exhaustive comparisons."""
from fs1123_sources import *
from fs1123_independent import *
def keyset(call):
 return {(w['key'],tuple(w['naming']),tuple(w['D'])):w['text'] for w in (json.loads(z) for z in (ROOT/call['all_keys']['path']).read_text().splitlines())}
def main():
 clock('stage1_controls_before');assert (R/'SOUNDNESS1123.md').exists()
 write(R/'BUILD_REPAIRS1123.json',dict(before_controls=True,repairs=['Removed duplicate copied helper definitions.','Development R0 CP test reproduced7keys in52.163s; added exact cached joint context-pair support tables for R0/R1-at16. Second development replay reproduced7keys in59.073s.','Replaced repeated CP solves with exact all-solution enumeration and key deduplication; identical finite semantics, avoids repeated presolve.'],development_not_control_credit=True))
 build_support();language();rows=[];full=[];faults=[];replays=[];priorpairs=[]
 try:
  for i in range(12):
   clock('stage1_reduced',i=i);n=5;A=3+i%2;sw=3;m=['CUBIC','BITREVERSE','GRAY'][i%3];rung=['R0','R1','R2','R3','R4','R4'][i%6];seed=1123100000+i;rng=random.Random(seed)
   books=books_for(m,rung,n,A);D=tuple(sorted(rng.sample(range(1,n),A))) if books is None else rng.choice(books);q=rng.randrange(n);sig=list(range(n));rng.shuffle(sig);pt=[[rng.randrange(A) for _ in range(k)] for k in [8,9,10]];ct=encode_d(m,q,pt,sig,D,n,sw)
   want=exhaustive(m,rung,ct,n,A,sw);o,c=solve(m,rung,ct,f'control_reduced{i}',n,A,sw,cap=120)
   got=keyset(c);assert o['status']=='COMPLETE' and got==want,(i,o['status'],len(got),len(want))
   quotient=None
   if rung=='R4':
    ordered=exhaustive(m,'R3',ct,n,A,sw);lift={}
    for (reset,naming,dd),text in want.items():
     for order in itertools.permutations(range(A)):
      d2=tuple(dd[a] for a in order);rev={a:j for j,a in enumerate(order)};lift[reset,naming,d2]=[[rev[a] for a in row] for row in text]
    assert lift==ordered;quotient=dict(ordered=len(ordered),representatives=len(want),orbit_size=math.factorial(A),all_orbits_exact=True)
   path=G/f'controls/reduced{i}.json';write(path,dict(model=m,rung=rung,n=n,A=A,switch=sw,seed=seed,q=q,naming=sig,D=D,plaintext=pt,ciphertext=ct))
   rows.append(dict(i=i,model=m,rung=rung,n=n,A=A,keys=len(got),all_q=n,all_sigma=math.factorial(n),sets_equal=True,quotient=quotient,call=c,artifact=pin(path)))
  for i,rung in enumerate(['R0','R1','R2','R4']):
   m=['CUBIC','BITREVERSE','CUBIC_JUMP','GRAY'][i];rng=random.Random(1123110000+i);dd=steps(m) if rung=='R0' else rng.choice(books_for(m,rung)) if rung!='R4' else tuple(sorted(rng.sample(range(1,83),27)));q=rng.randrange(83);sig=list(range(83));rng.shuffle(sig);pt=[[rng.randrange(27) for _ in range(k)] for k in L];ct=encode_d(m,q,pt,sig,dd);sup=dict(q=q,X=[sig.index(g) for g in range(83)],D=dd)
   assert physical_literal_d(m,q,pt,sig,dd)==ct
   o,c=solve(m,rung,ct,f'control_full{i}',cap=120,supplied=sup);ind=verify_z3(m,rung,ct,supplied=sup,cap=30)
   assert o['status']=='COMPLETE' and o['accepted_keys']==1 and ind['status']=='SAT'
   path=G/f'controls/full{i}.json';write(path,dict(model=m,rung=rung,seed=1123110000+i,q=q,naming=sig,D=dd,plaintext=pt,ciphertext=ct))
   full.append(dict(i=i,characters=sum(L),call=c,independent=ind,artifact=pin(path)))
   bad=copy.deepcopy(ct);b=i;t=8+i;bad[b][t+1]=bad[b][t];o,c=solve(m,'R4',bad,f'control_fault{i}',cap=30);ind=verify_z3(m,'R4',bad,cap=30)
   assert o['status']=='COMPLETE' and not o['accepted_keys'] and ind['status']=='UNSAT'
   faults.append(dict(i=i,model=m,call=c,independent=ind,proof=dict(body=b,clocks=[t,t+1],type='same_chart_equal_glyph_requires_zero_step',every_codebook=True)))
  prior=read(ROOT/'results/widen_1121_20261106/CONTROLS1121.json')['replays']
  for i,r in enumerate(prior):
   clock('stage1_R0_replay',i=i);data=read(ROOT/r['artifact']['path']);o,c=solve(r['model'],'R0',data['ciphertext'],f'control_replay{i}',cap=240)
   assert o['status']=='COMPLETE' and o['accepted_keys']==r['expected'],(i,o['status'],o['accepted_keys'],r['expected'])
   replays.append(dict(i=i,model=r['model'],expected=r['expected'],actual=o['accepted_keys'],call=c))
  pp=read(ROOT/'results/widen_1121_20261106/PILOT_ROUND0_1121.json')['cases'];pw=read(ROOT/'results/widen_1121_20261106/POWER_ROUND0_1121.json')['rows']
  for m in ['BITREVERSE','GRAY']:
   for i in range(2):
    row=next(r for r in pp if r['model']==m and r['family']=='ADD' and r['i']==i);want=next(r for r in pw if r['model']==m and r['family']=='ADD' and r['i']==i);rr=[]
    for kind in ['plant','null']:
     clock('stage1_R1_16_replay',model=m,i=i,kind=kind);ct=read(ROOT/row[kind]['path'])['ciphertext'];o,c=solve(m,'R1_16',ct,f'control_R1_{m}_{i}_{kind}',cap=240,score=kind=='plant');expected=want[kind+'_keys']
     assert o['status']=='COMPLETE' and o['accepted_keys']==expected,(m,i,kind,o['status'],o['accepted_keys'],expected)
     if kind=='null':ind=verify_z3(m,'R1_16',ct,cap=120);assert ind['status']=='UNSAT'
     else:
      ans=read(ROOT/row['answer']['path']);key=(ans['q'],tuple(ans['naming']),tuple(ans['D']));assert keyset(c).get(key)==ans['plaintext'];w=o['selected'];correct=sum(x==y for x,y in zip(sum(w['text'],[]),sum(ans['plaintext'],[])));assert correct==want['correct'] and correct>=math.ceil(.98*sum(L));ind=dict(status='SAT',selected_correct=correct)
     rr.append(dict(kind=kind,call=c,independent=ind,expected=expected))
    priorpairs.append(dict(model=m,i=i,calls=rr))
  write(R/'CONTROLS1123.json',dict(status='PASS',reduced=rows,full=full,faults=faults,R0_replays=replays,R1_at16_replays=priorpairs,Eye_reads=0))
 except Exception as e:
  write(R/'CONTROLS1123.json',dict(status='FAILED_CONTROL',error=repr(e),reduced=rows,full=full,faults=faults,R0_replays=replays,R1_at16_replays=priorpairs,Eye_reads=0));raise
 clock('stage1_controls_complete',reduced=len(rows),supplied=len(full),faults=len(faults));checkpoint('stage1 symbolic census exhaustive controls prior replays and proved faults')
if __name__=='__main__':main()
