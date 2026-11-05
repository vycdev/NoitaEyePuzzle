from pd1086_first_solver import *

def main():
 clock('stage2_first_power_before');from pd1086_first_controls import qualify
 qualify();prior=read(R/'POWER_CP1086.json');eligible=[]
 for r in prior['rows']:
  positives=[c for c in r['calls']if c['kind']=='plant'];negatives=[c for c in r['calls']if c['kind']=='null']
  if len(positives)==2 and all((c.get('classes')or 0)>0 for c in positives)and all(c['status']=='COMPLETE'and c['classes']==0 for c in negatives):eligible.append(r['recipe'])
 write(R/'FIRST_FREEZE1086.json',dict(before_any_recovery_plant=True,recipes=eligible,source=pin(ROOT/'scripts/pd1086_first_solver.py'),exact_census_source=pin(ROOT/'scripts/pd1086_cp_solver.py'),circuit_controls=pin(R/'CONTROLS_CP1086.json'),first_controls=pin(R/'CONTROLS_FIRST1086.json'),engineering_parent=pin(R/'POWER_CP1086.json'),cap_seconds=120,class_cap=65536,recovery='Single exact feasibility solve. On SAT, emit and select first legal full plaintext/key, then finish. No uniqueness, global ranking or completed positive-class census is claimed. On INFEASIBLE return COMPLETEEMPTY. UNKNOWN fails. DefaultCPordering,seed1086000000andoneworkerunchanged.',eligibility='Fromthefrozencircuitpoweroutputs,keepsrecipeswhosefirst2developmentparentsbothemitawitnessandbothstrictnullsexhaustempty;noansweraccuracyorreadabilityusedtoselectrecipes.',power='Rerunthose2parentsand2nullswithfirstwitnessmode;parentsmustSAT,nullsmustCOMPLETEEMPTY. Exacttinyclass-setcensuscontrolsalreadyqualifytheunderlyingcircuit;checkfirstwitnessmembershipandfourfull-keytruths.',selection='FirstlegalCPwitness. Englishorder5scoreisreportonlyonthissinglecandidate;Finnishorder4pinned;A27v3reportonly. No sourcebook, crib, supplied naming, supplied class map or answer reaches search.',eye='Beforefreshplants,role-specificmodeisfrozen: samecircuit,publicrecipe,120secondcap,oneworker,seedandinputs. Eye/nullcensusescontinuetoblockemittedplaintextsundertheexistingexactenumerator. OnlyINFEASIBLEgivesanemptyfinitecensus/exclusion;capsremainUNKNOWN. A gate testsselectedplaintextrecovery,notproofthatallotherlegalplaintextshavebeenenumerated.'))
 checkpoint('freeze exact first witness recovery before any fresh plant')
 rows=[]
 for name in eligible:
  m=recipe(name);calls=[]
  for c in next(r for r in prior['rows']if r['recipe']==name)['calls']:

   if clock('first_power_stage_budget',recipe=name)+120>5400:
    calls.append(dict(kind=c['kind'],case=c['case'],status='UNRESOLVED_STAGE2_TIME_LIMIT',pass_=False));continue
   ct=read(ROOT/c['development']['path'])['ciphertext'];o,call=solve(m,ct,f'first_power_{name}_{c["kind"]}{c["case"]}');good=o['status']=='SAT'and len(o['witnesses'])==1 if c['kind']=='plant'else o['status']=='COMPLETE'and not o['witnesses'];calls.append(dict(kind=c['kind'],case=c['case'],status=o['status'],emitted_witnesses=len(o['witnesses']),exact_total_classes=0 if o['status']=='COMPLETE'and not o['witnesses']else None,pass_=good,call=call))
  good=all(c['pass_']for c in calls);rows.append(dict(recipe=name,verdict='POWER_PASS'if good else'UNRESOLVED',calls=calls));write(R/'POWER_FIRST1086.json',dict(rows=rows,kept=[r['recipe']for r in rows if r['verdict']=='POWER_PASS'],positive_class_totals_unknown=True));clock('stage2_first_recipe_checkpoint',recipe=name,pass_=good);checkpoint(f'{name} first witness power {good}')
 if not rows:write(R/'POWER_FIRST1086.json',dict(rows=[],kept=[],reason='No circuit recipe emitted witnesses on both development parents with empty completed nulls.'))
 clock('stage2_first_complete',ready=[r['recipe']for r in rows if r['verdict']=='POWER_PASS']);checkpoint('record first witness engineering readiness')
if __name__=='__main__':main()
