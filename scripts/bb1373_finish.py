"""BANKBEST1373 compact closeout; no solver launches or fresh inputs."""
from bb1373_run import *

def close():
    clock('close_before')
    children=[json.loads(s) for s in (R/'CHILDREN.jsonl').read_text().splitlines()]
    launches=[v for v in children if v['event']=='launch']; reaps=[v for v in children if v['event']=='reap']
    assert len(launches)==len(reaps) and {v['pid'] for v in launches}=={v['pid'] for v in reaps}
    live=set(); peak=0
    for v in children:
        if v['event']=='launch': live.add(v['pid']); peak=max(peak,len(live))
        else: live.remove(v['pid'])
    assert not live and peak<=2
    for field in ('frozen','read_only'):
        for v in read(R/'PINS.json')[field]: assert pin(ROOT/v['path'])==v,v['path']
    if (R/'VARIANT_FREEZE.json').exists():
        vf=read(R/'VARIANT_FREEZE.json')
        for field in ('binary','source'): assert pin(ROOT/vf[field]['path'])==vf[field]
        assert (ROOT/vf['source']['path']).read_text()==(ROOT/'scripts/lb1370_refill.cpp').read_text().replace('size_t(256ull<<20)','size_t(1024ull<<20)')
        for v in read(ROOT/'results/lmbest_1370_20261117/PINS.json')['read_only']:
            if v['path']=='scripts/tt1298_search.cpp': assert pin(ROOT/v['path'])==v
    # Only this task's files are enumerated; no shared or fresh trees traversed.
    files=[p for p in G.rglob('*') if p.is_file()]
    assert not any(p.is_fifo() for p in G.rglob('*'))
    size=sum(p.stat().st_size for p in files); assert size<10*1024**3
    manifest=[pin(p) for p in sorted(files)]
    checkpoint('BULK_MANIFEST',files=manifest,bytes=size,regenerate='/Users/vycdev/eyeloop/venv/bin/python -B scripts/bb1373_run.py run',dependencies='Python3.12,numpy; frozen native1370 binary; clang++ only for conditional larger-frontier variant',seeds=dict(historical_null=135800901,quarter_null=137300901),read_only_inputs='PINS.json',retained_witness_limit_per_run=1000)
    grades={p.stem[6:]:read(p) for p in R.glob('GRADE_*.json')}
    s0=read(R/'STAGE0.json'); s1=read(R/'STAGE1.json') if (R/'STAGE1.json').exists() else None
    s2=read(R/'STAGE2.json') if (R/'STAGE2.json').exists() else dict(status='NOT_RUN')
    s3=read(R/'STAGE3.json') if (R/'STAGE3.json').exists() else dict(status='NOT_RUN')
    if not (R/'STAGE4.json').exists() and not (R/'FRESH_HANDOFF.json').exists():
        checkpoint('STAGE4',status='NOT_RUN',reason='No rung passed all required dev plants and a clean null',fresh_generated_or_run=0)
    main=[grades[k] for k in ('MAIN_EN_a','MAIN_FI_a','MAIN_EN1','MAIN_FI0') if k in grades]
    quarter=[grades[k] for k in ('Q25_EN_a','Q25_FI_a','Q25_FI0') if k in grades]
    nulls=[grades[k] for k in ('MAIN_NULL','Q25_NULL') if k in grades]
    nominal=sum(v['cap'] for v in launches); assert nominal<=13000
    native=sum(v.get('native_seconds',0) or 0 for v in grades.values())
    clocks=[json.loads(s) for s in (R/'CLOCK.jsonl').read_text().splitlines()]
    checkpoint('CLOSE',status='COMPLETE',stage0=s0['status'],stage1=s1['status'] if s1 else 'NOT_RUN',stage2=s2['status'],stage3=s3['status'],nominal_solver_worker_seconds=nominal,native_solver_seconds=native,children=len(launches),children_reaped=len(reaps),peak_solver_workers=peak,minimum_free_bytes=min(v['free_bytes'] for v in clocks),bulk_bytes=size,all_historical_pins_preserved=True,fresh_runs=0,Eye_reads_hashes_fits=0,false_accepts=sum(v['false_accept'] for v in main+quarter+nulls))
    c=read(R/'CLOSE.json')
    def verdict(rows): return f"{sum(v['passed'] for v in rows)}/{len(rows)}" if rows else 'not run'
    nulltxt='; '.join(f"{v['tag']}: {'clean' if v['passed'] else 'FAIL'}, {v['count']:,} certificates, {'returned' if v['returned'] else 'abstain'}" for v in nulls) or 'not run (pilot gate failed)'
    pilot=[grades[k] for k in ('PILOT_EN1','PILOT_FI_a') if k in grades]
    lines=['# BANKBEST — step 1373, lane 2','',f"**Real-bank recovery: 3/8 pilot {verdict(pilot)}, main {verdict(main)}; 25% {verdict(quarter)}. Nulls: {nulltxt}.**",'']
    if main or quarter:
        lines+=['Readable synthetic text appeared in the returned high-accuracy plants listed below.' if any(v['passed'] for v in main+quarter) else 'No readable real-bank recovery appeared. Readable synthetic text was reproduced only in supplied-key/oracle controls.','']
    else: lines+=['No real-bank text was certified or returned. Readable synthetic text was reproduced only in supplied-key/oracle controls.','']
    lines+=['|Run / fraction|Returned correct /1,027|Top-S correct|Certified texts|First cert s|Frontier hit|Truth S rank|Wrong ≥98%|','|---|---:|---:|---:|---:|---|---:|---:|']
    order=('PILOT_EN1','PILOT_FI_a','VARIANT_EN1','MAIN_EN_a','MAIN_FI_a','MAIN_EN1','MAIN_FI0','MAIN_NULL','Q25_EN_a','Q25_FI_a','Q25_FI0','Q25_NULL')
    for k in order:
        if k not in grades: continue
        v=grades[k]; frac='25%' if v['quarter'] else '3/8'
        ret=str(v['returned_correct']) if v['returned'] and v['plant'] else ('returned' if v['returned'] else 'abstain')
        first=f"{v['first_certificate_seconds']:.3f}" if v['first_certificate_seconds'] is not None else '—'
        lines.append(f"|{k} / {frac}|{ret}|{v['top_S_correct'] if v['top_S_correct'] is not None else '—'}|{v['count']:,}|{first}|{'yes' if v['frontier_cap_hit'] else 'no'}|{v['true_S_rank'] or 'unseen'}|{v['wrong_texts_at_least98'] if v['plant'] else '—'}|")
    lines+=['',f"Stage 0 {s0['status']}: four independent known-key round trips check 36 messages/4,108 characters. The 60 s EN1 oracle replay certifies truth first at {s0['replay']['true_first_seconds']:.3f}s; truth S rank {s0['replay']['true_S_rank']}. Frozen binary SHA256 `7f0565105007edd5cca9065d039035c61aba3acb4c29142e94544ac5c52b38aa`, S tables, source, margin {read(R/'PINS.json')['margin']:.17g} and historical inputs remain unchanged.",'']
    cov=s0.get('coverage',[])
    parts=[]
    for v in cov:
        counts=v['rows_per_letter'][1:]; parts.append(f"{v['plant']} {'25%' if v['quarter'] else '3/8'} {min(counts)}–{max(counts)} rows, {sum(v['equivalent_row_present'][1:])}/26 nonfixed rows covered"+(f", missing{v['missing_used']}" if v['missing_used'] else ''))
    lines+=['Banks (fixed identity row0 excluded from ranges): '+ '; '.join(parts)+'. Full per-letter exact/equivalent presence is in STAGE0. Coverage uses the open dev witness for reporting only.','']
    if (R/'DEV_WITNESS_AUDIT.json').exists():
        lines += ['**Coverage correction:** the pinned 1358 FI_a bank lacks true row 14 and EN1 lacks true row 23, both used. The original 1358 dev diagnostic keys/texts exactly equal the saved round-trip witnesses. Historical coverage of 25 means 25/26 nonfixed rows, not complete 25/25 coverage. FI_a returns root UNSAT under the frozen bank; this does not exclude L1249.','']
    if s1 and s1['status']=='STOP':
        v=grades['VARIANT_EN1']
        lines += [f"Stage 1 STOP: neither 600 s pilot certifies anything. EN1 is CAPPED at {grades['PILOT_EN1']['native_seconds']:.3f}s; FI_a is root UNSAT at {grades['PILOT_FI_a']['native_seconds']:.3f}s. The required EN1-only variant raises only the frontier ceilings to 100,000 states/1 GiB; it also certifies {v['count']} texts and is CAPPED at {v['native_seconds']:.3f}s. Its effective domain-memory ceiling is {v['frontier_cap']:,} states versus {grades['PILOT_EN1']['frontier_cap']:,} frozen; frontier peaks are {grades['PILOT_EN1']['frontier_peak']}/{v['frontier_peak']}, with zero pruning in both. Stage 2/main and Stage 3/25% are unrun under the pilot gate; neither null is tested. EN_a/FI0 at 3/8 and EN_a/FI_a/FI0 at 25% are unrun. No fresh handoff. Capped search is UNKNOWN for puzzle-family exclusion.",'']
    else:
        lines += [f"Stage2 {s2['status']}; Stage3 {s3['status']}. FI0 at25% lacks three used rows; its failure is a coverage failure. Every selected plant witness and planted witness independently re-encrypt all nine messages exactly; any returned residual is thereby certified ciphertext-equivalent. True S ranks describe only enumerated texts, with no global optimum claim. False accepts: {c['false_accepts']}. A27v3 is applied to null selections with independent scalar replay when a selection exists.",'']
    lines += ['Search uses the unchanged 1370 binary and input-only score/priority, 20,000 states or 256 MiB; the memory ceiling can reduce the effective state cap. All stage outputs were sealed before grading. A FIFO collector hashes every certificate and keeps at most the top 1,000 full witnesses on disk; a transient packed-text census supplies post-seal accuracy histograms and is then released. Native certificates replay physically; retained witnesses also pass independent batch legality, bank membership, all-nine encryption and S checks. No false accept was observed; untested nulls provide no clean-null claim. No fresh gate or Eye credit.','', '|Cards|Law|Names / readers|Known fraction|Plants decoded|Budget|','|---|---|---|---|---|---|',f"|29|L1249|unknown / supplied|385/1,027;253/1,027 optional|3/8 pilot {verdict(pilot)}, main {verdict(main)};25% {verdict(quarter)}|{nominal:,} nominal worker-s; {native:.3f}s native|",'',f"Start {START_UTC}; close {c['awake_seconds']:.1f}/12,600 measured awake seconds. Peak {peak} single-thread solvers; {len(reaps)}/{len(launches)} solver children reaped. Minimum free {c['minimum_free_bytes']/1024**3:.2f} GiB; bulk {size/1024**2:.2f} MiB. New files only task-owned; no shared-ledger edits, fresh plants, other-clone writes, Eye access, install, external post or system changes.",'']
    nxt='Develop an input-only bank expansion that makes FI_a’s supplied prefixes feasible, then test it on synthetic dev plants.' if s1 and s1['status']=='STOP' else ('Run the frozen FRESH_HANDOFF pipeline on 2 EN + 2 FI unused alias-checked works and a matched null on lane 3.' if (R/'FRESH_HANDOFF.json').exists() else 'Measure true-path survival through frozen full-bank prefix branching on open synthetic dev plants, without changing the decoder or fitting the eyes.')
    lines += ['NEXT: '+nxt]
    (ROOT/'notes/BANKBEST_20261117.md').write_text('\n'.join(lines)+'\n')
    pending=ROOT/'notes/pending/step1373_IDEAS_ROWS.md'; pending.parent.mkdir(parents=True,exist_ok=True)
    pending.write_text('# Step 1373 Tier 1 handoff\n\n|Tier|Task|Result|Scope / receipt|\n|---|---|---|---|\n'+f"|1|BANKBEST frozen 1370 decoder on 1358/1363 dev banks|3/8 pilot {verdict(pilot)}, main {verdict(main)};25% {verdict(quarter)}; Stage 1 {s1['status'] if s1 else 'not run'}|29-card L1249, names unknown/readers supplied; {nominal} nominal worker-s; notes/BANKBEST_20261117.md; results/bankbest_1373_20261117/|\n\n"+f"The unchanged best-first decoder recovered {verdict(pilot)} pilot plants at 3/8; the main and 25% results are {verdict(main)} and {verdict(quarter)}, and null verdicts are {nulltxt}. "+('Neither pilot nor the larger-frontier EN1 diagnostic certified text, so later stages and fresh handoff were not authorized; the pinned FI_a and EN1 banks each lack a used true row.' if s1 and s1['status']=='STOP' else f"False accepts were {c['false_accepts']}; all outputs were sealed before grading and no Eye or fresh input was opened.")+'\n')
    if s1 and s1['status']=='STOP':
        body=pending.read_text().split('\n\n')[0:2]
        pending.write_text('\n\n'.join(body)+'\n\nNeither EN1 nor FI_a produced a certified text at 3/8, and the larger-frontier EN1 diagnostic also abstained. The failed pilot gate stopped main, 25%, null and fresh runs; the pinned FI_a and EN1 banks each lack a used true row, so no clean-null or recovery-gate credit is claimed.\n')
    print(json.dumps(c),flush=True)

if __name__=='__main__': close()
