"""L* companion controls. Never changes1x gates or the frozen engine."""
from fnc972_common import *
from fnc972_native import Engine
from fnc972_reference import encrypt
from fnc972_pilot import CAPS,summary,grade

def freeze():
 write(R/'LADDER_CONTROL_FREEZE.json',dict(before_companion_calls=True,engine_sha256=sha(ROOT/'scripts/fnc972_engine.cpp'),native_sha256=sha(ROOT/'scripts/fnc972_native.py'),caps=CAPS,rungs=['2x','4x'],selection='For each cell, only a longer rung whose two truth censuses already exhaust within2% is eligible for L* controls. Evaluate increasing rung order and stop after the first certified rung. Original1x outcomes are never replaced or regraded.',wrong_crib_extension='Use the same20 sampled944 decoy entries. For each body start with the true longer prefix, overwrite its leading characters by the decoy prefix clipped to the longer-prefix length. A None decoy body leaves its true longer prefix. Reject accidental exact whole-crib matches before calls. This supplies the extra known characters of the declared rung while preserving each sampled wrong opening. These are longer-crib diagnostics, not additional1x or owner-gate credit.',structural='Reuse exactly the two already certified parent null ciphertexts; supply the longer true prefix. No redraw or solver-based selection.',scope='Pilot companion added after initialT1/H3 ladder outputs showed that truth recovery and longer-rung null certification must be separated. All calls occur after this explicit freeze; this is adaptive pilot diagnostics and never an independent owner gate.'))
 clock('stage2_ladder_control_freeze')
def run():
 f=read(R/'LADDER_CONTROL_FREEZE.json');assert sha(ROOT/'scripts/fnc972_engine.cpp')==f['engine_sha256'];assert sha(ROOT/'scripts/fnc972_native.py')==f['native_sha256'];eng=Engine();rows=[];menus=read(G/'MENU.json')['alphabets']
 for rule in RULES:
  for A in [27,30]:
   p=R/f'PILOT_{rule}_A{A}.json'
   if not p.exists():continue
   plants=read(p)['plants']
   if len(plants)!=2:continue
   for name,m in [('2x',2),('4x',4)]:
    rs=[next(r for r in plant['rungs']if r['rung']==name)for plant in plants]
    if not all(r['exhaustive']and r['grade']['correct']and min(r['grade']['correct'])>=1007 for r in rs):continue
    clock('stage2_longer_controls_before',rule=rule,A=A,rung=name);calls=[]
    for pi,plant in enumerate(plants):
     ident=f'{rule}_A{A}_{pi}';answer=read(G/f'answers/{ident}.json')['source']['plaintext'];ct=read(G/f'inputs/{ident}.json')['ciphertext'];base=[r[:min(len(r),m*n)]for r,n in zip(answer,OPEN)]
     for di,old in enumerate(plant['wrong']):
      entry=menus[str(A)][old['menu_entry']];assert entry['id']==old['menu_entry'];crib=[]
      for pr,pfx in zip(base,entry['prefixes']):
       extra=[]if pfx is None else[ALPH['A'+str(A)].index(c)for c in pfx];row=pr[:];row[:min(len(row),len(extra))]=extra[:len(row)];crib.append(row)
      assert crib!=base,'ACCIDENTAL_TRUE_LONGER_DECOY';t=time.monotonic();z=eng.run(ct,rule,A,crib,cap=CAPS['wrong_crib_seconds'],maxnodes=CAPS['nodes'],maxhits=CAPS['witness_limit']);charge(f'longer_{ident}_{name}_wrong{di}',time.monotonic()-t);op=G/f'outputs/{ident}_{name}_longwrong{di}.json';write(op,z);g=grade(z,answer,ct,rule,A);calls.append(dict(plant=pi,kind='WRONG_CRIB',index=di,**summary(z),grade=g,output_sha256=sha(op)))
     for ni in range(2):
      nc=read(G/f'inputs/{ident}_null{ni}.json')['ciphertext'];t=time.monotonic();z=eng.run(nc,rule,A,base,cap=CAPS['structural_seconds'],maxnodes=CAPS['nodes'],maxhits=CAPS['witness_limit']);charge(f'longer_{ident}_{name}_null{ni}',time.monotonic()-t);op=G/f'outputs/{ident}_{name}_longnull{ni}.json';write(op,z);g=grade(z,answer,nc,rule,A);calls.append(dict(plant=pi,kind='STRUCTURAL',index=ni,**summary(z),grade=g,output_sha256=sha(op)))
     clock('stage2_longer_controls_plant_checkpoint',rule=rule,A=A,rung=name,plant=pi,calls=len(calls))
    certified=all(z['status']=='EMPTY'and z['exhaustive']for z in calls);rows.append(dict(rule=rule,A=A,rung=name,calls=calls,certified=certified,empty=sum(c['status']=='EMPTY'for c in calls),keys=sum(c['grade']['witnesses']for c in calls)));write(R/'LADDER_CONTROLS.json',dict(rows=rows));clock('stage2_longer_controls_checkpoint',rule=rule,A=A,rung=name,certified=certified)
    if certified:break
 write(R/'LADDER_CONTROLS.json',dict(rows=rows));clock('stage2_longer_controls_all_checkpoint')
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 else:run()
