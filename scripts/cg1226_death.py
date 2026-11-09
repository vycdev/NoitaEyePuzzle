"""Freeze, positive controls and bounded one-group Eye/parent diagnostics."""
from cg1226_controls import *
from cg1226_death_solver import solve_relaxed
RELAX={
 'a':'Drop shared image naming across each body entrance: one free83permutation/body for entrance onward; state and clock continue. Original naming remains a legal choice. Deterministic tables retained as coordinate system.',
 'b':'NO_OP: R has no explicit S2c plaintext-copy clauses.',
 'c':'NO_OP: R has no explicit mask or no-double clauses; encoder intrinsic restrictions remain.',
 'd':'NO_OP: R has no explicit opening plaintext ties.',
 'e':'Drop state==0 at28/36, allow any legal reset state; public atlas phase tables retained. This diagnoses state-reset clauses, not an alternative atlas phase law.',
 'f':'Drop all image and state channels at t>=49; free image independently at each suffix cell. Prefix R remains unchanged.'}
def freeze():
 clock('stage1_start');d=read(OLD/'FREEZE1223_SADDLE_REFRACTION83__V_FREE_TRANSPORT1.json')['host'];dump('FREEZE_DEATH1226',dict(utc=utc(),host=d,relaxations=RELAX,cap=600,packets=['Eye']+['parent'+str(j)for j in range(4)],control_count=50,seed_base=1226000000000,source='FreshreservedEN/FIsegmentedS2c; every planted key fixed for positivecontrol.',full_replay='One1223Saddlegateplant ciphertext-only at its original350.211541cap; answeronlyafteroutputseal.',stage_deadline=(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=2400)).isoformat(),solver=pin(ROOT/'scripts/cg1226_death_solver.py'),full_solver=pin(ROOT/'scripts/cg1226_transport_solver.py'),classification='TRANSPORT_CORE iff aSATandallothernonnooprelaxationsUNSAT. HOST_CORE iff aUNSAT or onlyfSAT. MIXED iff aSATandothernonnoopSAT. OtherwiseUNRESOLVED. CAPPEDisUNKNOWN,neversurvival.',Eye_input=read(OLD/'FREEZE1223_SADDLE_REFRACTION83__V_FREE_TRANSPORT1.json')['Eye_input'],parents=pin(OLD/'PARENTS1223.json'),grades_unchanged=True,prior_exposure='Allninebodyframingand1223UNSATknown; noheldoutclaim.',control_rule='All50freshplantedkeys feasible in all6relaxations before anyEye read; no scientific change afterfreeze.'))
 checkpoint('FREEZE_DEATH1226 exact clause audit and diagnostic ladder')
def controls():
 f=read(R/'FREEZE_DEATH1226.json');d=f['host'];rows=[]
 for j in range(50):
  clock('death_positive:'+str(j));lang=['EN','FI'][j%2];books=[x['book']for x in read(R/'SOURCES1226.json')['books']if x['language']==lang];seed=f['seed_base']+j;pt,prov=source_packet(lang,seed,book=books[j//2%2]);key,sigma=draw(seed+100000,d);ct=encode(d,key,sigma,pt);assert independent(d,key,sigma,pt)==ct
  for rung in RELAX:
   o=solve_relaxed(dict(host=d,ct=ct,relax=rung,keys=[key],sigma=sigma,crib=pt),20);assert o['status']=='SAT'and o['plaintext']==pt,(j,rung,o)
  rows.append(dict(case=j,key=key,all_six_keep_key=True))
 dump('DEATH_POSITIVE1226',dict(status='PASS',plants=50,relaxation_witnesses=300,rows=rows))
 old=read(OLD/'SEAL_gate_SADDLE_REFRACTION83__V_FREE_TRANSPORT1_0.json');spec=read(ROOT/old['input']['path']);tag='death_full_gate_replay';out=wave([(tag,spec,350.211541)],tag,'cg1226_transport_solver.py')[tag];dump('DEATH_FULL_REPLAY_SEAL1226',dict(output=pin(G/'outputs'/(tag+'.json')),before_answer=True));answer=read(ROOT/'generated/sh1223/answers/gate_SADDLE_REFRACTION83__V_FREE_TRANSPORT1_0.json');g=grade(out,d,answer,350.211541);assert g['success']and g['correct']==1027;dump('DEATH_FULL_REPLAY1226',g);checkpoint('DEATH1226 300 positive witnesses and exact full-model replay')
def run_death():
 clock('death_Eye_start');f=read(R/'FREEZE_DEATH1226.json');assert read(R/'DEATH_POSITIVE1226.json')['status']=='PASS';d=f['host'];p=f['Eye_input'];assert pin(ROOT/p['path'])==p;packets=[('Eye',read(ROOT/p['path'])['ct'])]
 for row in read(OLD/'PARENTS1223.json')['rows'][:4]:
  p=row['input'];assert pin(ROOT/p['path'])==p;packets.append(('parent'+str(row['case']),read(ROOT/p['path'])['ct']))
 cutoff=dt.datetime.fromisoformat(f['stage_deadline']);entries=[('death_'+r+'_'+tag,dict(host=d,ct=ct,relax=r),600)for r in ['f','a','e','b','c','d']for tag,ct in packets];outs=wave(entries,'DEATH1226','cg1226_death_solver.py',cutoff);rows=[dict(rung=r,packet=tag,status=outs['death_'+r+'_'+tag]['status'],seconds=outs['death_'+r+'_'+tag]['seconds'],cap=600)for r in RELAX for tag,ct in packets];ee={x['rung']:x['status']for x in rows if x['packet']=='Eye'};a=ee['a'];other=[ee['e'],ee['f']]
 label='HOST_CORE'if a=='UNSAT'else'TRANSPORT_CORE'if a=='SAT'and all(v=='UNSAT'for v in other)else'MIXED'if a=='SAT'and'SAT'in other else'HOST_CORE'if ee['f']=='SAT'and all(ee[r]=='UNSAT'for r in ['a','b','c','d','e'])else'UNRESOLVED'
 contrast=[]
 for r in RELAX:
  eye=ee[r];ps=[x['status']for x in rows if x['rung']==r and x['packet']!='Eye'];contrast.append(dict(rung=r,Eye=eye,parents=ps,separate=(eye=='SAT'and'UNSAT'in ps)or(eye=='UNSAT'and'SAT'in ps)))
 dump('DEATH1226',dict(utc=utc(),label=label,rows=rows,Eye=ee,qualification=RELAX,diagnostic_only=True));dump('EYE_CONTRAST_DEATH1226',dict(rows=contrast,ever_separate=any(x['separate']for x in contrast)));checkpoint('DEATH1226 '+label+' diagnostic Eye and parents')
if __name__=='__main__':{'freeze':freeze,'controls':controls,'run':run_death}[sys.argv[1]]()
