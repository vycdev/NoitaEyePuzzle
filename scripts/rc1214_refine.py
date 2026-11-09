"""Preserve the coarse detent/BOS receipt, then check exactly the detent lock."""
from rc1214_common import *
from rc1214_workers import wave,native_text
from rc1214_stage1 import summarize,MODES
STAGE1_END=dt.datetime.fromisoformat('2026-11-09T03:01:49.745759+00:00')
def refine():
 clock('stage1_strict_detent_refinement_before');assert (STAGE1_END-dt.datetime.now(dt.timezone.utc)).total_seconds()>=80,'STAGE1_TIME_LIMIT'
 disk('strict_compiler');src=(ROOT/'scripts/rc1214_root.cpp').read_text();old='bool freephase=mode==11||';new='bool freephase=(mode==11&&(t||(carry&&b)))||';assert old in src;src=src.replace(old,new)
 (ROOT/'scripts/rc1214_root_strict.cpp').write_text(src)
 vsrc=(ROOT/'scripts/rc1214_validate.cpp').read_text().replace('"rc1214_root.cpp"','"rc1214_root_strict.cpp"');(ROOT/'scripts/rc1214_validate_strict.cpp').write_text(vsrc)
 for n in ('root_strict','validate_strict'):
  clock('before_strict_compiler',source=n);disk('strict_'+n);subprocess.run(['clang++','-std=c++17','-O3',f'scripts/rc1214_{n}.cpp','-o',str(G/f'solver_{n}')],check=True)
 inputs=read(G/'answers/root_validation.json');p=G/'inputs/strict_validate.batch';p.write_text(str(len(inputs))+'\n'+''.join('11\n'+native_text(x['spec']|dict(seconds=20))for x in inputs))
 base=inputs[0]['spec'];test=wave([dict(tag='strict_validation',spec=base,cap=30,binary='generated/rc1214/solver_validate_strict',args=[str(p)])],workers=1)[0];assert test['status']=='PASS'and len(test['rows'])==200 and all(x['status']=='SURVIVES'for x in test['rows'])
 # A reduced one-cell fault distinguishes preserving BOS from dropping it.
 c=config('CARRY');k=inputs[0]['planted_key'];a0={site(c,k,0,0,a,None)for a in range(27)};union=set()
 for v in range(k['period']):
  kk=k|dict(tau=[v]*27)
  union.update(site(c,kk,0,0,a,0)for a in range(27))
 x=min(union-a0);sp=dict(config=c,ct=[[x]],supplied=k,sigma=list(range(83)))
 oo=wave([dict(tag='strict_BOS_fault',spec=sp,cap=30,binary='generated/rc1214/solver_root_strict',args=[11]),dict(tag='coarse_BOS_fault',spec=sp,cap=30,binary='generated/rc1214/solver_root',args=[11])]);assert [o['status']for o in oo]==['REJECTS_ALL','SURVIVES']
 packets=read(G/'inputs/root_packets.json');jobs=[dict(tag=f'root_{p["tag"]}_WIDEN_DETENT_MENU_STRICT',spec=dict(config=c,ct=p['ct']),cap=30,binary='generated/rc1214/solver_root_strict',args=[11])for p in packets];rr=wave(jobs)
 rows=read(R/'ROOT_ROWS1214.json')['rows'];coarse=[o for o in rows if o.get('mode')==11];rows=[o for o in rows if o.get('mode')!=11]+[o|dict(strict_initial_BOS=True)for o in rr];write(R/'ROOT_ROWS1214.json',dict(rows=rows,complete=all(sum(o.get('mode')==m and not o.get('menu_relaxation')for o in rows)>=9 for m in MODES),coarse_historical_rows=coarse))
 write(R/'RELAXATION_SCOPE_CORRECTION1214.json',dict(status='CORRECTED_AND_RETESTED',reason='Original mode11 unioned every phase even at the initial BOS, jointly relaxing two locks. It was sound as a superset but not one-lock credit. Strict mode11 changes only the hidden detent menu and retains the fixed initial phase0.',old_rows=coarse,strict_rows=rr,strict_positive_plants=200,strict_positive_status='ALL_SURVIVE',reduced_BOS_fault=[dict(tag=o['tag'],status=o['status'])for o in oo],source=pin(ROOT/'scripts/rc1214_root_strict.cpp'),binary=pin(G/'solver_root_strict'),old_seals_preserved=True))
 summarize(rows);p=read(R/'RELAXATIONS1214.json');p['strict_detent_correction']=pin(R/'RELAXATION_SCOPE_CORRECTION1214.json');write(R/'RELAXATIONS1214.json',p)
 write(R/'RANK_MENU_EQUIVALENCE1214.json',dict(status='PROVED_NO_NEW_ENCODERS',proof='For k+6q, h increases6Pq. Its Prouhet popcount divisor1+hmod6 is unchanged and its additive shift increases42Pqmod83. The full c0..82 menu absorbs that shift. Thus raw rank0..15 is already represented by k0..5, with exactly the same body charts, tau, S2 and every named plaintext; widening it only repeats aliases.',no_new_Eye_call=True))
 clock('stage1_strict_refinement_complete');assert dt.datetime.now(dt.timezone.utc)<STAGE1_END,'STAGE1_TIME_LIMIT';checkpoint('stage1 strict detent lock retest retaining initial BOS')
if __name__=='__main__':refine()
