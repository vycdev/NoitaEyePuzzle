"""Frozen partial-text ladder; conditional gate admission, never an Eye bypass."""
from tk1234_controls import *
RUNGS=['100','50','25','opening24','opening12','nothing']
def freeze():
    clock('stage2_freeze',True);assert (R/'STAGE1_PANELS1234.json').exists()
    snapshot=G/'frozen_stage2';snapshot.mkdir(exist_ok=True)
    for p in (ROOT/'scripts/tk1234_native.cpp',ROOT/'scripts/tk1234_support.inc',G/'native'):shutil.copyfile(p,snapshot/p.name)
    dump('STAGE2_FREEZE1234',dict(utc=utc(),engine='native',engine_binary=pin(snapshot/'native'),source=pin(snapshot/'tk1234_native.cpp'),support=pin(snapshot/'tk1234_support.inc'),script=pin(ROOT/'scripts/tk1234_stage2.py'),model=pin(ROOT/'scripts/tk1234_model.py'),selection='No engine recovered a full-size unknown-action key. Choose the low-memory exact row-support engine with full physical controls and all chart transports; no comparative recovery advantage is claimed.',rungs=RUNGS,cap=90,pilot_per_rung=1,panel_per_rung=4,languages=['EN','EN','FI','FI'],panel_seed_base=1234003000000,pilot_seed_base=1234003009000,release_cells=V,release_rule='Never directly supply these cells; remove all incoming copy ties, retain outgoing ties and openings/masks. No enumeration of hand-chosen variant letters.',success='At least3of4>=1007of1027correct with exact legal all-body re-encryption; every difference certified by a legal complete key that gives the same entire ciphertext. Outputs sealed before answer evaluation. No plaintext-unique model exception is bypassed: a valid different text itself demonstrates nonuniqueness.',workers=2,worst_case_call_budget='6*(1pilot+4plants)*90+4nulls*90=3060seconds, below3600even before two-worker savings;540seconds reserved for construction/bookkeeping.',gate='Nothing>=3/4 requires a new pushed3600-second same-settings4+4owner gate before any Eye byte. Opening12/24>=3/4 requires new pushed true-in-menu gate. Otherwise write unsubmittedREQUEST_DRAFT_1234; lane3alone owns job submission.',Eye_payload_reads=0))
    checkpoint('stage2 partial text ladder freeze')
def run():
    clock('stage2_ladder',True);f=read(R/'STAGE2_FREEZE1234.json');pushed=subprocess.check_output(['git','show','origin/main:results/tckey_1234_20261109/STAGE2_FREEZE1234.json']);assert pushed==(R/'STAGE2_FREEZE1234.json').read_bytes();assert pin(ROOT/'scripts/tk1234_stage2.py')==f['script']
    # The call wrapper receives an explicit frozen binary; later native builds
    # cannot change this ladder after its settings have been committed.
    rows=[]
    for ri,rung in enumerate(f['rungs']):
        clock('stage2_rung_'+rung,True);p,a=plant('EN',f['pilot_seed_base']+ri);p=transport(p);p.update(crib=crib(a['plaintext'],rung),engine='native',engine_binary=f['engine_binary']['path'],branch_policy='moved_first')
        for b,t in V:assert p['crib'][b][t] is None
        tag='partial_pilot_'+rung;write(G/f'answers/{tag}.json',a);po,pr=call(tag,p,f['cap']);outputs=[]
        for offset in (0,2):
            tasks=[]
            for i in range(offset,offset+2):
                p,a=plant(f['languages'][i],f['panel_seed_base']+100*ri+i);p=transport(p);p.update(crib=crib(a['plaintext'],rung),engine='native',engine_binary=f['engine_binary']['path'],branch_policy='moved_first')
                for b,t in V:assert p['crib'][b][t] is None
                tag=f'partial_{rung}_{i}';write(G/f'answers/{tag}.json',a);tasks.append((tag,p,f['cap']))
            outputs+=wave(tasks)
        dump('PARTIAL_SEAL_'+rung+'_1234',dict(utc=utc(),rows=[r for o,r in outputs],before_answer_evaluation=True))
        panel=[]
        for i,(out,row) in enumerate(outputs):
            answer=read(G/f'answers/partial_{rung}_{i}.json');correct=None;differences=None;certified=False
            if out['keys']:
                key=out['keys'][0];correct=sum(x==y for r,t in zip(key['plaintext'],answer['plaintext']) for x,y in zip(r,t));differences=[[b,t] for b,(r,s) in enumerate(zip(key['plaintext'],answer['plaintext'])) for t,(x,y) in enumerate(zip(r,s)) if x!=y]
                packet=read(ROOT/row['input']['path']);verify(packet,key);assert physical(answer['plaintext'],answer['T'],answer['q'])==packet['ciphertext'];certified=True
            panel.append(row|dict(correct=correct,differences=differences,legal_ciphertext_equivalence_certified=certified,success=correct is not None and correct>=1007 and certified))
        result=dict(rung=rung,rows=panel,pilot=pr,solved=sum(r['success'] for r in panel),cap=f['cap']);rows.append(result);dump('PARTIAL_'+rung+'_1234',result);dump('STAGE2_PROGRESS1234',dict(utc=utc(),rungs=rows))
    # Controls get the same hidden-key pipeline and source equalities. A capped
    # null with no selection is only a finite-budget observation, not UNSAT.
    nulls('stage2',f['cap'])
    passed=[r['rung'] for r in rows if r['solved']>=3];Lstar=passed[-1] if passed else None
    status='STAGE3_ELIGIBLE' if 'nothing' in passed else 'STAGE4_ELIGIBLE' if any(x in passed for x in ('opening12','opening24')) else 'UNPOWERED_NO_GATE_OR_EYE_CALL'
    dump('STAGE2_1234',dict(utc=utc(),elapsed=clock('stage2_done'),rungs=rows,L_star=Lstar,gate_status=status,Eye_payload_reads=0,Eye_calls=0,owner_gates=0))
    if status=='UNPOWERED_NO_GATE_OR_EYE_CALL':request()
    print('STAGE2 COMPLETE L*',Lstar,status,flush=True)
def request():
    f=read(R/'STAGE2_FREEZE1234.json')
    dump('REQUEST_DRAFT_1234',dict(utc=utc(),submitted=False,submission_owner='lane3',status='DRAFT_ONLY_UNSUBMITTED',purpose='Synthetic TC/K0 known/partial-plaintext puzzle key recovery, not an Eye call.',engine='Exact row-support native search plus bidirectional canonical-endpoint CP-SAT/CDCL comparisons.',engine_pins=[f['source'],f['support'],pin(ROOT/'scripts/tk1234_cpsat.py'),pin(ROOT/'scripts/tk1234_solver.py')],ladder=['4fresh2EN2FI fulltext+naming with3600s/call','Only after3/4pass:4freshfulltextunknownnaming/actions with7200s/call','Only after3/4pass:partial100/50/25/opening24/opening12/nothing with1800s/call','Fresh independent owner98%+equivalence4+4gate required before any Eye fit'],caps=dict(known_naming=3600,known_text_only=7200,partial=1800),expected_hours='Known-naming plus known-text cohorts alone:12CPUhours /2workers=6awakehours worst case; full six-rung partial ladder adds12CPUhours/6awakehours, plus controls/overhead. Expected requested worst-case12–14awakehours. Stopping after a failed rung is allowed only in that future frozen plan.',prerequisites='No recovery claim from a cap. Preserve all inputs, held-back gate books, standing owner gate and frozen settings. At most2numericalworkers. This executor submits no job.',evidence=pin(R/'STAGE2_1234.json')))
if __name__=='__main__':globals()[sys.argv[1]]()
