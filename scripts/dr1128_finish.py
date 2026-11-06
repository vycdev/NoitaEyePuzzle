"""Close mandatory failed-control stop; no further solver or Eye calls."""
from dr1128_controls import loadcores
from dr1128_solver import *
def premise_certificate():
    row=next(r for r in read(R/'PINNED_CORE_CONTROLS1128.json')['rows'] if r['model']=='GRAY_JUMP')
    facts=read(ROOT/row['receipt']['path'])['facts'];spec=read(G/'inputs/pinned_GRAY_JUMP_cp.json')
    cp=read(G/'outputs/pinned_GRAY_JUMP_cp.child.json');lit=read(G/'outputs/pinned_GRAY_JUMP_literal.child.json')
    cw=cp['result']['witnesses'][0];lw=dict(P=cw['P'],q=0,assignment=lit['result']['assignment'])
    # A reset, if present in a core, is separate from injective glyph naming.
    if any(g==83 for g,x in lw['assignment']):
        lw['q']=dict(lw['assignment'])[83];lw['assignment']=[p for p in lw['assignment'] if p[0]!=83]
    assert literal_check(spec,cw) and literal_check(spec,lw)
    ph=charts(cw['P'],9);pos=dict(lw['assignment']);points=[]
    for f in facts:
        u,v,p,c=f['edge'];s=lw['q'] if u==83 else ph[p].index(pos[u]);target=ph[c].index(pos[v]);d=(target-s)%83
        assert d in row['D']
        points.append(dict(id=f['id'],edge=f['edge'],source_ring=s,target_ring=target,step=d,step_index=row['D'].index(d)))
    obj=dict(status='PROVEN_PREMISE_FAULT',model='GRAY_JUMP',core_receipt=row['receipt'],fact_count=len(facts),old_charts_match_G1=False,D=row['D'],P_D=cw['P'],SAT_master_witness=cw,independent_literal_witness=lw,checked_fact_trace=points,old_receipt_literal_status='UNSAT under inherited GRAY_JUMP charts',new_derived_chart_status='SAT in both exact engines, both witnesses checked by forward card movements',interpretation='The old observed facts transfer, but the old fixed-chart impossibility does not. The required five-UNSAT validation assertion is false for the requested G1 interpretation. This says nothing about the full Eye packet or the union.',Eye_packet_imports=0,plaintext_shown=False)
    write(R/'PREMISE_FAULT1128.json',obj);return obj
def seed_replay():
    rows=[]
    for case,seed in enumerate(range(1128100000,1128100004)):
        old=read(G/f'answers/control{case}.json');rng=random.Random(seed);D=rng.sample(range(1,83),27);P=permutation(D);q=rng.randrange(83);sigma=rng.sample(range(83),83);pt=[[rng.randrange(27) for _ in range(length)] for length in L];ct=encode(D,P,q,pt,sigma)
        same=all(old[k]==v for k,v in dict(D=D,P=P,q=q,naming=sigma,plaintext=pt,ciphertext=ct).items());assert same
        assert physical_facts(ct)==read(G/f'inputs/full_control{case}_cp.json')['facts']
        rows.append(dict(seed=seed,exact_replay=True))
    reduced=[]
    for case in range(12):
        n=3 if case<4 else 5;A=1 if n==3 else 2;rng=random.Random(1128001000+case);D=rng.sample(range(1,n),A);P=permutation(D,n);sigma=rng.sample(range(n),n);q=rng.randrange(n);ct=encode(D,P,q,[[rng.randrange(A) for _ in range(5)] for _ in range(2)],sigma,2)
        if case%3==1:ct[0][1]=ct[0][0]
        fs=physical_facts(ct,n,2)
        if case%3==2:fs=fs[::3]
        for rung in ['G1','G2']:assert fs==read(G/f'inputs/reduced{case}_{rung}_cp.json')['facts']
        reduced.append(dict(seed=1128001000+case,exact_replay=True))
    write(R/'SEED_REPLAY1128.json',dict(status='PASS',full=rows,reduced=reduced,source_fetches=0,null_draws=0))
def verify():
    keys=0;chars=0;streams=[]
    for case in range(4):
        x=read(G/f'answers/control{case}.json');path=G/f'outputs/full_control{case}_census.keys.jsonl';count=0
        for line in path.read_text().splitlines():
            w=json.loads(line);assert literal_reencrypt(x['P'],x['D'],x['ciphertext'],w);keys+=1;chars+=sum(map(len,w['text']));count+=1
        streams.append(dict(stream=pin(path),keys=count))
    checked=0;calls=0;caps=[]
    for p in sorted((G/'outputs').glob('*.child.json')):
        rec=read(p);calls+=1;obj=rec.get('result') or {}
        if rec['status']=='WATCHDOG_CAP':caps.append(dict(label=rec['label'],cap=rec['cap'],seconds=rec['seconds']))
        if obj.get('status')=='SAT' and 'witnesses' in obj:
            ip=G/f'inputs/{rec["label"]}.json'
            if not ip.exists():continue
            spec=read(ip)
            for w in obj['witnesses']:assert literal_check(spec,w);checked+=1
    write(R/'REENCRYPTION1128.json',dict(status='PASS',full_key_streams=streams,full_keys=keys,characters=chars,master_coordinate_witnesses_checked=checked,child_receipts=calls,watchdog_caps=caps,scope='Every reported full packet key is independently re-encrypted. Partial core witnesses certify only their listed physical facts; no full packet decode is inferred.'))
    return keys,chars,checked,caps
def main():
    clock('closeout_before');assert read(R/'CONTROLS1128.json')['status']=='FAILED_CONTROL'
    # Preserve the initial pre-repair inventory before the list-schema admission repair.
    original=read(R/'CORE_INPUTS1128.json');write(R/'CORE_INPUTS_INITIAL1128.json',original)
    cores,fs=loadcores();premise=premise_certificate();seed_replay();keys,chars,witnesses,caps=verify()
    pins=read(R/'PINS1128.json');pres=[dict(path=p['path'],same=sha(ROOT/p['path'])==p['sha256']) for p in pins['files']];assert all(p['same'] for p in pres)
    owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==pins['owner_rule_sha256']
    write(R/'PRESERVATION1128.json',dict(status='PASS',files=pres,owner_rule_unchanged=True,source_packet_read_or_hash=False,protected_lane_outputs_read=False,shared_files_edited=False))
    write(R/'STAGE_DISPOSITION1128.json',dict(status='FAILED_CONTROL_STOP',blocking_rule='Task Stage1: FAILED_CONTROL stops the step.',precise_blocker='G1 with the GRAY_JUMP codebook is SAT on its105fact1120core under P_D-derived charts, while the required control demands UNSAT. The old receipt fixes inherited charts, not P_D powers. Three other pinned masters cap; no timeout is credited.',stage0='COMPLETE',stage1='FAILED_CONTROL',stage2=dict(G1='NOT_RUN_STOP_RULE',G2='NOT_RUN_STOP_RULE',shrunk_core_sizes=None,certified_union_available=len(fs)),stage3=dict(verdict='NOT_RUN_STOP_RULE',iterations=0,master_seconds=0,census_seconds=0,extractor_seconds=0,plants=0,nulls=0),stage4=dict(G1='NOT_RUN_STOP_RULE',G2='NOT_RUN_STOP_RULE',Eye_nulls_run=0,Eye_packet_imports=0,FREEZE1128_pushed=False),stage5=dict(gates=0,passes=0,Eye_decodes=0),readable_text=False,long_job_request=False,loop_implementation='Unqualified scaffold; never run. Master call guard forbids loop after failed controls.'))
    repair=read(R/'BUILD_REPAIR1128.json');repair['development_addendum']='A fixed-P one-hot support SAT specialization was added during development to reduce pinned-query overhead. Some supplied-key controls used it; recorded per-child engine fields distinguish them. Its cap signal did not return in three calls, so the parent hard watchdog killed them at30seconds and persisted UNKNOWN. No solver mismatch was relabelled, no five-replay PASS was claimed, and the substantive GRAY_JUMP premise failure stops the step.';write(R/'BUILD_REPAIR1128.json',repair)
    with (R/'SOUNDNESS1128.md').open('a') as f:f.write('\n## Post-control disposition\n\nThe fixed-P specialization also has a one-hot SAT support encoding, with injective glyph columns and fact assumption literals. Three pinned calls hit the outer watchdog and remain UNKNOWN. The GRAY_JUMP changed-chart query is SAT in that encoding and in independent literal enumeration, so Stage1 is FAILED_CONTROL and every later stage is stopped. The loop/extractor and natural-prose helpers are unqualified scaffolds, never invoked. No claim that the final development revision passed a complete frozen control suite is made.\n')
    elapsed=clock('closeout_verified',keys=keys,characters=chars,coordinate_witnesses=witnesses)
    (ROOT/'notes/DERIVE2_20261106.md').write_text(f'''# DERIVE — unknown codebook and derived charts, step1128

No readable Eye text appeared. **FAILED_CONTROL stops the step:** the required GRAY_JUMP replay is SAT under codebook-derived charts, even though its old fixed-chart certificate is UNSAT. No Eye packet was imported, read or hashed, and no Eye decode or owner gate ran.

Start **2026-11-06T13:45:36Z**, lane3, hard cap12,600 measured awake seconds; verification used {elapsed:.3f} seconds. One numerical worker/thread at a time, no subagents, repository-local task/temp/cache writes. Every executed stage and closeout is committed and pushed; shared ledgers/maps/AGENTS and other pending files are untouched. [CLOCK1128](../results/derive2_1128_20261106/CLOCK1128.jsonl) records stage checks.

The implementation has an unknown-permutation CP-SAT master, a separate Z3 encoding, literal reduced enumeration, fixed-codebook native census adapter, support-SAT specialization for pinned P, and unqualified loop/extractor/prose scaffolds. G1 orders the complement tail of P=[0,D,remaining sites]; G2 frees that tail. Inverse chart channels express P[z_b]=z_(b-1), physical edges require their modular difference in D, and shared reset q is separate from the injective glyph naming. No language or assumed-copy equation enters the master. [SOUNDNESS1128](../results/derive2_1128_20261106/SOUNDNESS1128.md) preceded controls; its post-control appendix discloses the development specialization and final unqualified state.

Stage0 pins the933/959packet metadata92163ee3…,1120census/certifier sources, strict null law, inherited1054/1076builder, SELECTOR1076,A27v3 and unchanged owner98%plus-proven-equivalence rule. The repaired fail-closed exact-path book audit reads4,620accessible administrative records, asserts the allowlist before content access and excludes running1122/1124,fs1123,ks1119,1066aliases and long-job paths. [RESERVATIONS1128](../results/derive2_1128_20261106/RESERVATIONS1128.json) lists protected/missing coverage; freshness is conditional on those accessible records. No prose was fetched or used. Committed certified core facts from1117,1120,1121are pinned; the final inventory contains{len(cores)}certificates and{len(fs)}distinct facts. A pre-control loader encountered1121's list of hidden-component proofs; [BUILD_REPAIR1128](../results/derive2_1128_20261106/BUILD_REPAIR1128.json) preserves the exception and repair. The initial23certificate inventory is preserved separately, and the corrected list-schema inventory adds1121before closeout; no union solve used either inventory.

[REDUCED_CONTROLS1128](../results/derive2_1128_20261106/REDUCED_CONTROLS1128.json) passes12instances×2rungs: complete CP-SAT survivor sets equal exhaustive D/P,q,naming enumeration, and Z3 agrees on every SAT/UNSAT verdict. [FULL_CONTROLS1128](../results/derive2_1128_20261106/FULL_CONTROLS1128.json) passes4fresh supplied-D full-size uniform plants, seeds1128100000–3; each complete census retains its true key and has exactly1full key. All4proven same-chart nonzero-step faults are UNSAT in CP-SAT and Z3. Controls are development checks, not owner-gate credit or a final frozen all-green suite.

|1120codebook pinned in G1|Pinned master|Independent literal check|Charts match old certificate?|
|---|---|---|---|
|TRIANGLE_RANK|Watchdog cap; UNKNOWN|UNSAT|Yes|
|SYMMETRIC_RANK|Watchdog cap; UNKNOWN|UNSAT|Yes|
|RECIPROCAL_RANK|UNSAT|UNSAT|Yes|
|FIBONACCI_RANK|Watchdog cap; UNKNOWN|UNSAT|Yes|
|GRAY_JUMP|SAT|SAT|No|

The three caps each had20second solve budgets and30second parent watchdogs. Their literal proofs do not substitute for the missing master verdicts. More decisively, [PREMISE_FAULT1128](../results/derive2_1128_20261106/PREMISE_FAULT1128.json) supplies two checked30glyph coordinate witnesses and a forward-step trace for all105facts under the derived-chart GRAY_JUMP codebook. The1120source's GRAY_JUMP branch uses inherited body charts; it is a separately powered historical control, not one of the new derived-chart recipes. SQUARE_RANK was admitted but failed null power and has no Eye exclusion in that record. Its place cannot silently be substituted into a five-UNSAT replay contract. Physical observations transfer to new charts; their old impossibility verdict does not. This positive core witness does **not** prove a full Eye key or even compatibility with the certified core union.

The task explicitly says **“FAILED_CONTROL stops the step.”** That rule is the precise blocker for dependent stages, not missing data or an unfinished helper. Stage2G2/G1union verdicts are **NOT RUN**, with no shrunk core sizes. Stage3pilot is **NOT RUN**,0iterations and0master/census/extractor pilot seconds,0plants/nulls. Stage4G1/G2Eye loops and all4Eye-parent nulls are **NOT RUN**; no FREEZE1128 was issued and no Eye import occurred. Stage5has0gates,0passes and0Eye decodes. No CLASS_DEAD,OPEN,DERIVE_WALL,POWERED or priced long-job claim is made. [STAGE_DISPOSITION1128](../results/derive2_1128_20261106/STAGE_DISPOSITION1128.json) records each condition.

Closeout independently re-encrypts all{keys}reported full keys/{chars:,}characters, rechecks{witnesses:,}returned coordinate witnesses, and exactly seed-replays all4full-size and12reduced draws. [REENCRYPTION1128](../results/derive2_1128_20261106/REENCRYPTION1128.json),[SEED_REPLAY1128](../results/derive2_1128_20261106/SEED_REPLAY1128.json) and preservation pins pass. Bulk remains ignored under generated/dr1128 with a compact manifest and regeneration instructions. The fatal premise certificate is compact and committed. No private fixture,historical answer,protected lane output,long-job data,game/Steam/save/login,contact/external research post,installation,other-process intervention,system/power setting or event-log access occurred.

NEXT: Correct the pinned-replay contract to the four matching1120derived-chart recipes plus a positive GRAY_JUMP transfer control, then requalify the unknown-codebook master before the core-union arm.
''')
    (ROOT/'notes/pending/step1128_IDEAS_ROWS.md').write_text('''# Step1128 lane3 handoff

The unknown-codebook master matches exhaustive reduced puzzle oracles and all four supplied-codebook full-size controls, but the mandatory five-codebook replay fails because GRAY_JUMP changes its chart law. The explicit FAILED_CONTROL rule stops the core-union, pilot and Eye stages; no readable text or class exclusion is claimed.

|Tier|Idea|Status|Evidence|Scope / next|
|---|---|---|---|---|
|1|Unknown27step codebook with its own derived chart powers; G1ascending complement/G2free tail|FAILED_CONTROL; dependent stages not run|[DERIVE](../DERIVE2_20261106.md),[controls](../../results/derive2_1128_20261106/CONTROLS1128.json)|12reduced instances×2rungs exact;4full supplied-Dplants retained;4premise faults UNSAT;1/5pinned replay UNSAT,3UNKNOWN,1SAT. No Eye import/gate/decode.|
|1|Transfer old physical core observations into a new chart family|PROVEN_PREMISE_FAULT in requested replay expectation|[105fact SAT certificate](../../results/derive2_1128_20261106/PREMISE_FAULT1128.json)|GRAY_JUMP's old inherited-chart exclusion does not imply a derived-chart exclusion; two checked30glyph witnesses satisfy the transferred core. No full Eye or core-union witness follows.|

NEXT: Correct the pinned-replay contract to four matching derived-chart recipes plus a positive GRAY_JUMP transfer control, then requalify the master.
''')
    manifest=[]
    for p in sorted(G.rglob('*')):
        if p.is_file() and p.suffix!='.log':manifest.append(pin(p))
    write(R/'GENERATED_MANIFEST1128.json',dict(files=manifest,total_bytes=sum(p['bytes'] for p in manifest),excluded_volatile_logs='*.log: process logs are not scientific input/output receipts and may still receive checkpoint output.',regeneration='Run scripts/dr1128_regenerate.py --synthetic in this clone. It reproduces the seeded supplied-key/reduced packet facts without fetching books, reading Eye data or launching solvers. Full original development calls: scripts/dr1128_controls.py (stops with FAILED_CONTROL). Do not run dependent stage scripts under the failed-control stop.',dependencies=['Python3.12','numpy','ortools','z3-solver','python-sat','clang++17'],Eye_packet_imports=0))
    clock('closeout_complete',status='FAILED_CONTROL_STOP');checkpoint('closeout proven chart-premise fault and stopped-stage receipts')
if __name__=='__main__':main()
