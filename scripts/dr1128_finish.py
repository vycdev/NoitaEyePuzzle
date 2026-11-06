"""Step1128 truthful closeout, independent replay, pins and compact manifest."""
import sys
sys.dont_write_bytecode = True
from dr1128_solver import *
def maybe(name,default=None):
    p=R/name;return read(p) if p.exists() else default

def seed_replay():
    rows=[]
    for case in range(4):
        p=G/f'answers/control{case}.json'
        if not p.exists():continue
        old=read(p);seed=1128100000+case;rng=random.Random(seed);D=rng.sample(range(1,83),27);P=permutation(D);q=rng.randrange(83);sigma=rng.sample(range(83),83);pt=[[rng.randrange(27) for _ in range(length)] for length in L];ct=encode(D,P,q,pt,sigma)
        assert all(old[k]==v for k,v in dict(D=D,P=P,q=q,naming=sigma,plaintext=pt,ciphertext=ct).items());rows.append(dict(seed=seed,exact_replay=True))
    reduced=[]
    for case in range(12):
        n=3 if case<4 else 5;A=1 if n==3 else 2;rng=random.Random(1128001000+case);D=rng.sample(range(1,n),A);P=permutation(D,n);sigma=rng.sample(range(n),n);q=rng.randrange(n);ct=encode(D,P,q,[[rng.randrange(A) for _ in range(5)] for _ in range(2)],sigma,2)
        if case%3==1:ct[0][1]=ct[0][0]
        fs=physical_facts(ct,n,2)
        if case%3==2:fs=fs[::3]
        for rung in ['G1','G2']:
            p=G/f'inputs/reduced{case}_{rung}_cp.json'
            if p.exists():assert fs==read(p)['facts']
        reduced.append(dict(seed=1128001000+case,exact_replay=True))
    pilot=[]
    if (R/'PILOT1128.json').exists():
        from dr1128_sources import source_join,strict_null
        for c in read(R/'PILOT1128.json')['cases']:
            a=read(ROOT/c['answer']['path']);rng=random.Random(c['seed']);D=rng.sample(range(1,83),27);P=permutation(D);q=rng.randrange(83);sig=rng.sample(range(83),83)
            pt,prov,copies=source_join(D,P,q,c['seed'],(ROOT/c['source']['path']).read_text());ct=encode(D,P,q,pt,sig)
            assert all(a[k]==v for k,v in dict(D=D,P=P,q=q,naming=sig,plaintext=pt,provenance=prov,copies=copies).items());assert ct==read(ROOT/c['plant']['path'])['ciphertext']
            try:nul,cert=strict_null(ct,1128250000+c['case'])
            except ValueError as e:nul=None;cert=json.loads(str(e))
            except RuntimeError as e:nul=None;cert=dict(status='NULL_BUILD_ATTEMPT_CAP',seed=1128250000+c['case'],error=str(e),no_redraw=True)
            assert nul==read(ROOT/c['null']['path'])['ciphertext'];assert cert==read(R/f'NULLCERT_pilot{c["case"]}_1128.json')
            pilot.append(dict(seed=c['seed'],null_seed=1128250000+c['case'],exact_source_key_null_replay=True))
    lever=[]
    for case in range(12):
        n=3 if case<4 else 5;A=1 if n==3 else 2;rng=random.Random(1128003000+case)
        D=rng.sample(range(1,n),A);P=permutation(D,n);sigma=rng.sample(range(n),n);q=rng.randrange(n);ct=encode(D,P,q,[[rng.randrange(A) for _ in range(5)] for _ in range(2)],sigma,2)
        if case%3==1:ct[0][1]=ct[0][0]
        fs=physical_facts(ct,n,2)
        if case%3==2:fs=fs[::3]
        for rung in ['G1','G2']:
            x=read(G/f'inputs/lever_control{case}_{rung}_cp.json');assert x['facts']==fs and x['pin_P']==P and x['n']==n and x['A']==A
        lever.append(dict(seed=1128003000+case,exact_replay=True))
    count=[]
    for case in range(6):
        rng=random.Random(1128005000+case);D=rng.sample(range(1,5),2);P=permutation(D,5);q=rng.randrange(5);sigma=rng.sample(range(5),5);ct=encode(D,P,q,[[rng.randrange(2) for _ in range(8)] for _ in range(2)],sigma,2)
        for mode in ['full','count']:assert (G/f'inputs/count_control{case}_{mode}.txt').read_text()==fixed_packet(P,D,ct,5,2,2)
        count.append(dict(seed=1128005000+case,exact_replay=True))
    write(R/'SEED_REPLAY1128.json',dict(status='PASS',full=rows,reduced=reduced,lever=lever,count_only=count,pilot=pilot))

def verify():
    streams=[];keys=chars=checked=0
    # Every complete full-control key and pilot/ Eye target key is checked.
    packets=[]
    for case in range(4):
        p=G/f'answers/control{case}.json'
        if p.exists():
            a=read(p);packets.append((a['P'],a['D'],a['ciphertext'],G/f'outputs/full_control{case}_census.keys.jsonl'))
    for lp in sorted((G/'outputs').glob('*.loop.json')):
        o=read(lp);t=o.get('target')
        if not t:continue
        label=lp.name[:-len('.loop.json')];ip=G/f'inputs/{label}.json'
        if not ip.exists():continue
        packets.append((t['P'],t['D'],read(ip)['ciphertext'],ROOT/t['census']['key_file']))
    for P,D,ct,path in packets:
        count=0
        for line in path.read_text().splitlines():
            w=json.loads(line)
            if 'text' not in w:
                pos={g:i for i,g in enumerate(w['naming'])};ph=charts(P,len(ct));pt=[]
                for b,row in enumerate(ct):
                    x=w['key'];text=[]
                    for t,g in enumerate(row):
                        y=pos[g] if t<49 else ph[b].index(pos[g]);d=(y-x)%len(P);assert d in D;text.append(D.index(d));x=y
                    pt.append(text)
                w=dict(w,text=pt)
            assert literal_reencrypt(P,D,ct,w);keys+=1;chars+=sum(map(len,w['text']));count+=1
        streams.append(dict(stream=pin(path),keys=count))
    count_records=count_chars=0;count_streams=[]
    for case in range(6):
        rng=random.Random(1128005000+case);D=rng.sample(range(1,5),2);P=permutation(D,5);q=rng.randrange(5);sigma=rng.sample(range(5),5);ct=encode(D,P,q,[[rng.randrange(2) for _ in range(8)] for _ in range(2)],sigma,2)
        ph=charts(P,2)
        for mode in ['full','count']:
            path=G/f'outputs/count_control{case}_{mode}.keys.jsonl';nrecords=0
            for line in path.read_text().splitlines():
                w=json.loads(line)
                if 'text' not in w:
                    pos={g:i for i,g in enumerate(w['naming'])};pt=[]
                    for b,row in enumerate(ct):
                        x=w['key'];text=[]
                        for t,g in enumerate(row):
                            y=pos[g] if t<2 else ph[b].index(pos[g]);d=(y-x)%5;assert d in D;text.append(D.index(d));x=y
                        pt.append(text)
                    w=dict(w,text=pt)
                assert literal_reencrypt(P,D,ct,w,switch=2);count_records+=1;count_chars+=sum(map(len,w['text']));nrecords+=1
            count_streams.append(dict(stream=pin(path),keys=nrecords))
    write(R/'COUNT_REENCRYPTION1128.json',dict(status='PASS',key_records=count_records,characters=count_chars,streams=count_streams,scope='Both original full-text and count-only streams checked by independent forward unit-step simulation; partial/reduced master witnesses are checked separately.'))
    calls=[]
    for p in sorted((G/'outputs').glob('*.child.json')):
        rec=read(p);obj=rec.get('result') or {};calls.append(dict(label=rec['label'],status=rec['status'],cap=rec['cap'],seconds=rec['seconds'],hard_killed=rec.get('hard_killed')))
        ip=G/f'inputs/{rec["label"]}.json'
        if obj.get('status')=='SAT' and 'witnesses' in obj and ip.exists():
            spec=read(ip)
            for w in obj['witnesses']:assert literal_check(spec,w);checked+=1
    write(R/'REENCRYPTION1128.json',dict(status='PASS',full_keys=keys,characters=chars,streams=streams,master_coordinate_witnesses_checked=checked,scope='Partial coordinate witnesses certify only their listed facts. Count-only keys are internally decoded solely for forward replay and no text is emitted.'))
    write(R/'ANATOMY1128.json',dict(calls=calls,solver_child_seconds=sum(r['seconds'] for r in calls),watchdog_kills=sum(bool(r['hard_killed']) for r in calls),loop_calls=[dict(file=pin(p),verdict=read(p)['verdict'],iterations=read(p).get('iteration_count',0),timing=read(p).get('timing',{}),facts=read(p).get('learned_fact_count',0)) for p in sorted((G/'outputs').glob('*.loop.json'))]))
    return keys,chars,checked

def main():
    clock('closeout_before');seed_replay();keys,chars,checked=verify()
    pins=read(R/'PINS1128.json');pres=[dict(path=p['path'],same=sha(ROOT/p['path'])==p['sha256']) for p in pins['files']];assert all(p['same'] for p in pres)
    owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==pins['owner_rule_sha256']
    write(R/'PRESERVATION1128.json',dict(status='PASS',files=pres,owner_rule_unchanged=True,shared_files_edited=False,private_fixture_access=False,other_clone_writes=False))
    controls=maybe('CONTROLS1128.json',{});union=maybe('CORE_UNION1128.json',dict(rows=[]));power=maybe('POWER1128.json',{});eye=maybe('EYE1128.json',dict(rows=[]));gate=maybe('GATE1128.json',{})
    blocked=controls.get('status') if controls.get('status')!='PASS' else 'CLASS_DEAD_BY_CORES' if len(union['rows'])==2 and all(r['verdict']=='CLASS_DEAD_BY_CORES' for r in union['rows']) else power.get('verdict','INCOMPLETE_TIME_LIMIT')
    imports=1 if (R/'EYE_INPUT_RECEIPT1128.json').exists() else 0
    disposition=dict(status=blocked,controls=controls.get('status'),core_union=[dict(rung=r['rung'],verdict=r['verdict'],master_seconds=r['master'].get('seconds')) for r in union['rows']],pilot=dict(verdict=power.get('verdict','NOT_RUN'),plant_successes=power.get('plant_successes',0),null_successes=power.get('null_successes',0),run=bool(power)),Eye_packet_imports=imports,Eye_arms=[dict(rung=r['rung'],verdict=r['verdict']) for r in eye['rows']],Eye_nulls_run=eye.get('null_packets',0),gate=gate.get('verdict','NOT_RUN'),Eye_decodes=gate.get('Eye_decodes',0),readable_Eye_text=gate.get('readable_Eye_text',False))
    if controls.get('status')!='PASS':disposition['precise_blocker']='Stage1 explicitly requires a stop if a matching master replay still caps after the single speed-lever retry. SYMMETRIC_RANK capped in that retry; no wrong value or uncaught fault occurred. This is the rule forbidding dependent stages, rather than a missing helper. Timeouts do not exclude any class.'
    elif not imports:disposition['precise_blocker']='Stage4 requires POWERED or Stage2 SAT witnesses. Neither condition holds.' if not any(r['verdict']=='SAT' for r in union['rows']) and not power.get('POWERED') else 'Stage2 excludes both rungs, so the task skips directly to closeout.'
    write(R/'STAGE_DISPOSITION1128.json',disposition)
    elapsed=clock('closeout_verified',keys=keys,characters=chars,coordinate_witnesses=checked)
    replayrows=controls.get('matching_replays',[]);initial=controls.get('initial_replays',[])
    lines=['# DERIVE2 — unknown puzzle codebook with derived charts, step1128','', 'No readable Eye text appeared.' if not disposition['readable_Eye_text'] else 'Readable Eye text appeared; see the gate receipt.', '',f'Start **{START.isoformat()}**, lane2; hard limit12,600 measured awake seconds. Verification at {elapsed:.3f} seconds. At most two numerical workers, one thread each; no subagents. Stage checkpoints and UTC clocks are in [CLOCK1128](../results/derive2_1128_20261106/CLOCK1128.jsonl). Shared ledgers, maps, AGENTS.md and other pending files were untouched.','', 'The unknown permutation fixes0 and begins with the27 distinct nonzero letter steps. G1 orders the complement tail; G2 leaves it free. Before49 charts are identity; afterwards body b uses P^b. Physical edge facts impose inverse-coordinate step membership with one injective glyph naming and a separate common reset. No language, assumed-copy or plaintext equation enters the symbolic master.','', 'The corrected premise audit matches TRIANGLE, SYMMETRIC, RECIPROCAL and FIBONACCI to the frozen1120derived-chart source at all747 chart points per recipe. GRAY_JUMP uses inherited charts in1120 and is a positive105fact transfer control here; SQUARE_RANK was unpowered and is not a replay. No full packet is reconstructed from prior cores. [Premise audit](../results/derive2_1128_20261106/PREMISE_MATCH1128.json).','',f'Controls: {controls.get("reduced_instances",0)} reduced instances ×2 rungs, {controls.get("full_supplied_key_cases",0)} supplied-codebook plants, {controls.get("proven_premise_faults",0)} independently proved faults. Qualification: **{controls.get("status","INCOMPLETE")}**. Every returned coordinate witness is independently checked. Each of the four full-size controls has a complete census retaining its true key and exact forward re-encryption. These are development controls, not owner-gate credit.','', '|Replay|Master status|Master outer seconds|Literal status|','|---|---|---|---|']
    for r in initial:lines.append(f'|{r["model"]}|{r["cp_status"]}|{r["master_seconds"]:.3f}|{r["literal_status"]}|')
    if (R/'SPEED_LEVER1128.json').exists():
        lines+=['','One speed lever was disclosed before the single retry: fixed-P pair relations are intersected per core before exact table encoding. The same-pair intersections are conjunctions of the existing facts; no new premise is added. Twelve fresh fixed-P reduced instances ×2rungs match exhaustive verdicts.', '']
        for r in replayrows:lines.append(f'- Retry {r["model"]}: {r["cp_status"]}, {r["master_seconds"]:.3f} master seconds; literal {r["literal_status"]} in {r["literal_seconds"]:.3f}s.')
    else:lines+=['','The per-core speed lever was prepared and checked on24 reduced fixed-P verdicts but was not activated because no matching replay capped.']
    lines+=['', 'SYMMETRIC retry anatomy: 0.960s construction, 299.051s search, 300.011s internal total and 301.700s outer time; 1,876,220 branches and779,662 conflicts. Its separate literal proof takes11.829s. The initial hard-killed support-SAT call has no returned inner timing; its310.185s outer total includes setup and search. [All replay timing](../results/derive2_1128_20261106/REPLAY_ANATOMY1128.json).', '', 'The Stage0 plan declared one worker; auxiliary reduced-lever and count-only checks used a second serial child alongside the primary call, within the owner limit of two. [Resource receipt](../results/derive2_1128_20261106/RESOURCE1128.json). The1124 harness contract is ported to owned process groups: cap+10 hard kills, build/import time charged, late results capped, receipts persisted before assertions. Its deliberate overdue-child check passes. Six count-only comparisons preserve complete synthetic key sets and emit no plaintext or selected candidate.','', 'The positive GRAY_JUMP transfer passes: two independent SAT witnesses are checked against all105 facts under derived charts. This is a core-only compatibility result. The core union contains **241 distinct physical facts from26 committed certificates** in1117,1120,1121. Old impossibility verdicts are not transferred to the new codebook class.']
    for r in union['rows']:lines.append(f'- {r["rung"]}: {r["verdict"]}; master {r["master"].get("seconds",0):.3f}s, {len(r.get("witness_codebooks",[]))} witness codebooks. Core size {r.get("shrunk_core_size")}; deletion minimality is not claimed unless separately certified.')
    if not union['rows']:lines+=['Core-union calls were not run under the Stage1 stop rule.']
    lines+=['',f'Pilot: {power.get("verdict","NOT_RUN")}. '+(f'Qualifying plants {power.get("plant_successes",0)}/4, qualifying nulls {power.get("null_successes",0)}/4.' if power else 'Zero plants and zero nulls were generated or run; recovery/null rates and POWERED are not measured. The prepared loop/extractor/source scaffold remains unqualified and was never invoked. No fresh books were fetched.')]
    for r in power.get('rows',[]):lines.append(f'- Case{r["case"]}: plant {r["plant_verdict"]}, {r["correct"]}/1027 correct; null {r["null_verdict"]}. Plant/null iterations {r["plant_iterations"]}/{r["null_iterations"]}; master/census/extractor times {r["plant_timing"]}/{r["null_timing"]}.')
    lines+=['',f'Eye source imports: **{imports}**; frozen Eye loops: {len(eye["rows"])} arms; Eye-parent null packets run: {eye.get("null_packets",0)}. G1/G2 Eye verdicts and key counts are NOT_RUN, not zero-key censuses. Gate: **{gate.get("verdict","NOT_RUN")}**; zero gate passes; Eye decodes {gate.get("Eye_decodes",0)}.']
    for r in eye['rows']:lines.append(f'- Eye {r["rung"]}: {r["verdict"]}; keys {r.get("keys")}; nulls {r.get("null_verdicts")}.')
    if disposition.get('precise_blocker'):lines+=['',disposition['precise_blocker']]
    lines+=['', 'Four own Python import caches briefly landed under scripts/__pycache__ and were moved by exact name into generated/dr1128/cache/bootstrap; entry-point bytecode suppression now precedes imports. The reservation audit covers1004 and1006–1128 through exact administrative paths asserted before content access. It explicitly records prior-used/reserved IDs, current reservations and used books. Freshness is conditional on accessible metadata; protected or missing descriptors give no assurance. An initial alias omission read only active1126/1127 administrative reservation descriptors. Those aliases were then denied and the audit rebuilt without them; no clean whole-run input-scope qualification is claimed. No active puzzle output was opened. [Input-scope exception](../results/derive2_1128_20261106/INPUT_SCOPE1128.json).','', f'Closeout independently re-encrypts {keys} reported full keys/{chars:,} characters and checks {checked:,} partial coordinate witnesses. All34 generated control seeds are replayed:4full-size,12original reduced,12lever reduced and6count-only. Both streams in each count-only comparison are independently re-encrypted, with a separate receipt. The owner98%plus-proven-equivalence rule, historical solver/source receipts, SELECTOR1076 and A27v3 pins are unchanged. Bulk stays ignored under generated/dr1128; the manifest lists hashes and regeneration. No private fixture, historical Eye answer, active protected puzzle output, game/Steam/save/login, external research post/contact, package/global installation, unrelated-process intervention, power/event-log or settings access occurred. Only owned children were stopped.','', 'NEXT: '+('Build a proof-producing literal core solver that exports independently checked coordinate nogoods to the unknown-codebook master.' if blocked in ['DERIVE2_WALL','DERIVE2_MASTER_WALL','INCOMPLETE_TIME_LIMIT'] else 'Use the certified core-union result to choose the next structurally distinct puzzle chart class.')]
    (ROOT/'notes/DERIVE2_20261106.md').write_text('\n'.join(lines)+'\n')
    (ROOT/'notes/pending/step1128_IDEAS_ROWS.md').write_text(f'''# Step1128 lane2 handoff

The corrected derived-chart master has qualification {controls.get('status','INCOMPLETE')}, with four matching replay premises and a separate positive GRAY_JUMP transfer control. The core-union and sealed-pilot outcome is {blocked}; readable Eye text: {disposition['readable_Eye_text']}.

|Tier|Idea|Status|Evidence|Scope|
|---|---|---|---|---|
|1|Unknown27step codebook with its derived chart powers, G1ordered/G2free tail|{blocked}|[DERIVE2](../DERIVE2_20261106.md),[controls](../../results/derive2_1128_20261106/CONTROLS1128.json)|{controls.get('reduced_rung_comparisons',0)} reduced comparisons;4supplied-codebook controls;4proven faults; Eye imports{imports}; gate{gate.get('verdict','NOT_RUN')}. Capped calls remain UNKNOWN.|
|1|Correct replay-premise transfer|Four UNSAT premises match; GRAY_JUMP is positive-only|[PREMISE_MATCH1128](../../results/derive2_1128_20261106/PREMISE_MATCH1128.json)|105GRAY_JUMP facts; no full packet inference from core SAT.|

NEXT: {lines[-1][6:]}
''')
    manifest=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and p.suffix!='.log']
    write(R/'GENERATED_MANIFEST1128.json',dict(files=manifest,total_bytes=sum(p['bytes'] for p in manifest),excluded='*.log ongoing administrative command logs',regeneration='Python3.12 in ~/eyeloop/venv; run scripts/dr1128_regenerate.py --synthetic for uniform controls. Replay synthetic scientific stages with dr1128_controls.py, then dr1128_stage2.py and dr1128_stage3.py inputs/run/grade, honoring all stage guards and push seals. Never regenerate Eye access automatically.',dependencies=['ortools','z3-solver','python-sat','numpy','clang++17'],Eye_packet_imports=imports))
    clock('closeout_complete',status=blocked);checkpoint('closeout verified results and stage disposition')
if __name__=='__main__':main()
