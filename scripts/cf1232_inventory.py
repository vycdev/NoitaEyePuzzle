"""Audit the gated puzzle protocols, without opening ciphertext or answers."""
from cf1232_common import *
def first_commit(p):
    return subprocess.check_output(['git','log','--reverse','--format=%H','--diff-filter=A','--',p],text=True).splitlines()[0]
def source_pin(p,commit):
    raw=subprocess.check_output(['git','show',commit+':'+p])
    return dict(commit=commit,path=p,bytes=len(raw),sha256=sha(raw),current_equal=raw==(ROOT/p).read_bytes())
def main():
    clock('stage1_inventory_start');job_status('stage1');rows=[]
    def add(name,step,gate,freeze,eye,sources,first,gate_row=None,eye_row=None):
        g=read(ROOT/gate);f=read(ROOT/freeze);e=read(ROOT/eye)
        if gate_row is not None:g=gate_row
        if eye_row is not None:e=eye_row
        assert g.get('status',g.get('verdict'))=='PASS',(name,'gate')
        if 'calls' in e and 'eye_'+name in e['calls']:e=e['calls']['eye_'+name]
        er=e.get('rows',[e])[0];assert er['status']=='UNSAT',(name,'Eye')
        commit=first_commit(freeze)
        ps=[source_pin(p,commit) for p in sources]
        assert all(p['current_equal'] for p in ps),(name,'SOURCE_DRIFT')
        texts=[(ROOT/p).read_text() for p in sources]
        # Manual semantic audit accompanies this lexical guard. A clock reset
        # named copyReset is a fixed host action, not a plaintext equality.
        suspicious=[]
        for p,s in zip(sources,texts):
            for i,line in enumerate(s.splitlines(),1):
                if re.search(r'(SKELETON|source_ties|tie_class|COPY_SOURCE_PAIR_EMPTY|S3_EMPTY_COMMON_RANK|spec\[.ties.|spec.get\(.copies)',line):suspicious.append(dict(path=p,line=i,text=line))
        assert not suspicious,(name,suspicious)
        pg=g.get('plant_grades',g.get('plants',g.get('rows',[])))
        times=[z.get('seconds',0) for z in pg if z.get('status')=='SAT']
        rows.append(dict(name=name,step=step,gate='PASS',gate_successes=g.get('plant_successes',g.get('successes')),gate_protocol_commit=commit,gate_receipt=pin(ROOT/gate),freeze=pin(ROOT/freeze),Eye_receipt=pin(ROOT/eye),sources_at_gate_commit=ps,Eye_seconds=er.get('seconds'),gate_SAT_seconds=sum(times),first_contradiction=first,first_exact_cell='NOT_MEASURED_IN_FROZEN_RECEIPT',copy_tie_used=False,tie_input_abi=False,source_prior_contains_copies=True,classification='COPY_INDEPENDENT_DEATH_BY_EXISTING_UNCONSTRAINED_DECODER',new_Eye_call=False))
    add('M1-3',1199,'results/rgate_1199_20261108/OWNER_GATE1199.json','results/rgate_1199_20261108/DECODER_FREEZE1199.json','results/rgate_1199_20261108/EYE1199.json',['scripts/pm1196_baseline.cpp','scripts/pm1196_afhost.cpp'],'Full parameter sweep; first-death bracket 271..1027, exact cell unmeasured; no plaintext tie input')
    p='results/m1red_1210_20261108/JOBCOLLECT1210.json';collect=read(ROOT/p)
    for z in collect['rows']:
        add(z['name'],1200,p,'results/marathon105_1200_20261108/FREEZE1200.json',p,['scripts/m105_1200_solver.cpp','scripts/m105_1200_afhost.cpp','scripts/m105_1200_engine.py'],'Complete host/domain search, no source equality input; exact first cell absent',dict(z,status=z['verdict']),z['Eye'])
    add('RTL',1201,'results/hostvar_1201_20261108/OWNER_GATE_RTL1201.json','results/hostvar_1201_20261108/FREEZE1201B_RTL.json','results/hostvar_1201_20261108/EYE_RTL1201.json',['scripts/hv1201_solver.cpp','scripts/hv1201_afhost.cpp'],'Complete RTL host search; clock, occupied-site domains and naming only')
    for name in ['M1_BEATTY17','M1_STERN17']:
        add(name,1206,f'results/m1red_1210_20261108/basepre/PUBLISHED_GATE_{name}.json','results/basepre_1206_20261108/LONG_DECODER_FREEZE1206.json',f'results/jobcontrast_1215_20261109/JOB_EYE1215_{name}.json',['scripts/bp1206_solver3.cpp','scripts/bp1206_afhost.cpp','scripts/bp1206_prefilter3.cpp'],'Group unary / per-body offset / Hall pruning, zero plaintext branches; exact Eye first-empty cell unobserved')
    for name in ['PFXCOUNT7','PFXWORD7']:
        add(name,1209,f'results/pfxsplit_1209_20261108/GATE1209_{name}.json',f'results/pfxsplit_1209_20261108/DECODER_FREEZE1209_{name}.json',f'results/pfxsplit_1209_20261108/EYE1209_{name}.json',['scripts/pfx1209_solver.cpp','scripts/pfx1209_afhost.cpp','scripts/pfx1209_engine.py'],'Frozen suffix occupied-site/shared-name filter; 6,533,760 AF tuples exhausted; no copied-source equations')
    for name in ['GRAY_FOLD','QUADRATIC_STAIR']:
        add(name,1211,f'results/marathon107_1211_20261108/GATE1211_{name}.json',f'results/marathon107_1211_20261108/FREEZE1211_{name}.json',f'results/marathon107_1211_20261108/EYE1211_{name}.json',['scripts/m107_1211_corelib.h','scripts/m107_1211_solver.cpp','scripts/m107_1211_serialize.py'],'Frozen suffix occupied-site/shared-name filter, with public warped phases; no copied-source equations')
    for name in ['PERIOD_RESIDUE_ENTRY','OPEN_PARITY_ENTRY']:
        add(name,1213,f'results/chartsplit_1213_20261109/GATE1213_{name}.json',f'results/chartsplit_1213_20261109/FREEZE1213_{name}.json',f'results/chartsplit_1213_20261109/EYE1213_{name}.json',['scripts/cs1213_corelib.h','scripts/cs1213_core_fast.cpp','scripts/cs1213_solver.cpp','scripts/cs1213_serialize.py'],'Frozen per-body context/offset naming filter, 6,533,760 AF tuples; absolute phase requirements, no copied-source equations')
    assert len(rows)==14
    excluded=[dict(steps=[1216,1217,1219,1221],reason='Owner excludes all six 1216 atlas hosts and descendants; no new model test or decoder run'),dict(steps=[1212],reason='CARRY1212 explicitly skipped; 1227 already certifies copy-free Eye and two parents UNSAT'),dict(steps=[1226],reason='Saddle explicitly skipped; death already in prefix'),dict(steps=[1202,1203,1204,1205,1207,1208,1214,1218,1220,1222],reason='No completed fresh PASS plus Eye R UNSAT for an additional eligible decoder; legality-only calls, unpowered gates and pending job results do not qualify')]
    x=dict(utc=utc(),scope='Committed ledger/map/notes and exact receipts for1199..1222; excludes owner-protected hosts and all1230/1231 payloads',eligible_decoders=len(rows),rows=sorted(rows,key=lambda x:x['gate_SAT_seconds']),copy_implicated_cores=[],copy_implicated_count=0,collapsing='No eligible decoder has a source-copy equality parameter to remove. Shared suffix-filter relaxations are not claimed to make distinct prefix encoders identical.',excluded=excluded,fail_criterion_triggered=True,stage2='NOT_APPLICABLE_EMPTY_COPY_IMPLICATED_SET',stage3='NOT_APPLICABLE_EMPTY_COPY_DEPENDENT_SET',logical_reason='For all14, the frozen search already allowed arbitrary plaintext at repeated passages. Adding the126 retained opening/mask ties only restricts that set. Existing UNSAT therefore implies UNSAT with those ties and no copies, without a repeated Eye call.',caveat='This does not remove public host charts, ALIGN constants or encoder reset actions. Those are fixed mechanics, not source equality clauses. Synthetic source copies may affect recovery power but cannot cause these exact unconstrained UNSATs.',Eye_parent_bytes_read=0)
    dump('INVENTORY1232',x)
    dump('STAGE1_1232',dict(utc=utc(),seconds=clock('stage1_done'),eligible=14,copy_implicated=0,new_Eye_calls=0))
    p=ROOT/'notes/COPYFREE_20261109.md'
    with p.open('a') as f:
        f.write('\nThe inventory contains **14 eligible gated decoder protocols and zero copy-implicated cores**. All fourteen already searched arbitrary repeated-passage plaintext. Their source generators used copies, but their decoder input formats contain no copy equalities. Removing S3 copy ties is therefore a no-op for these historical decoders; adding the retained opening/mask ties cannot rescue an existing unconstrained UNSAT. Their scoped exclusions stand, without a repeated Eye call. Fixed public charts, alignments and encoder resets remain part of the requested unchanged mechanics.\n\n')
        f.write('| Decoder | Historical Eye seconds | First contradiction category | Copy equation used |\n|---|---:|---|---|\n')
        for r in rows:f.write(f"| {r['name']} | {r['Eye_seconds']} | {r['first_contradiction']} | No |\n")
        f.write('\nExact first-empty cells were not recorded for these Eye sweeps; no new location is invented. INVENTORY1232 pins each decoder source at its committed gate protocol. The explicit empty-inventory branch skips Stages 2–3, with zero new pilots, gates or Eye R calls. The separately authorized seven MARATHON110 roots follow in Stage 5; all seven retain their prior failed post49_copied_isomorphs admission.\n')
    checkpoint('stage1 INVENTORY1232 fourteen copy-independent gated exclusions')
if __name__=='__main__':main()
