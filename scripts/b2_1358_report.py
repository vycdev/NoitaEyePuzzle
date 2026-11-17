"""Final compact BANK2 report after the authorized main/fresh stages."""
from b2_1358_common import *
def report():
    priority();elapsed=clock('final_report_before',True)
    s0=read(R/'STAGE0.json');s1=read(R/'STAGE1.json');s2=read(R/'STAGE2.json');s3=read(R/'STAGE3.json')
    assert read(R/'BANK_AUDIT.json')['status']=='PASS' and read(R/'OUTPUT_AUDIT.json')['status']=='PASS' and read(R/'OUTPUT_AUDIT_EXTRA.json')['status']=='PASS'
    fresh=read(R/'FRESH_HANDOFF.json') if (R/'FRESH_HANDOFF.json').exists() else None
    enb=read(R/'EN_b_SCHEDULING.json') if (R/'EN_b_SCHEDULING.json').exists() else None
    if s3['status']=='GO':assert fresh is not None
    null=s2['null'];wins=s3['certified'];rows=s3['rows'];result=[]
    for row in rows:
        tag=row['tag'];b=s1['banks'][tag]
        result.append(dict(tag=tag,one_coverage=b['one_coverage']['coverage'],base_two_coverage=b['base_coverage']['coverage'],two_coverage=b['two_coverage']['coverage'],one_bank_counts=b['one']['counts'],two_bank_counts=b['two']['counts'],one_random_equivalent_coverage=b['one_coverage']['random_expected_equivalent_coverage'],two_random_equivalent_coverage=b['two_coverage']['random_expected_equivalent_coverage'],one=row['one'],two=row['two']))
    minimum=min(json.loads(x)['free_bytes'] for x in (R/'CLOCK.jsonl').read_text().splitlines())
    nominal=read(R/'RUN_FREEZE.json')['additional_worker_seconds_per_arm']
    nexttask=('Run the five sealed fresh cases in FRESH_HANDOFF.json on lane 3, then apply the frozen 98% plus equivalence gate.' if fresh else 'Test a bank-aware restart deadline allowing a complete two-step coordinate pass, with matched one-step worker-seconds.')
    dump('VERDICT',dict(status=s3['status'],dev_certified=wins,rows=result,null=null,fresh_handoff=pin(R/'FRESH_HANDOFF.json') if fresh else None,EN_b=enb,synthetic_only=True,Eye_ciphertext_access=False,owner_gate_credit=0,p83_credit=0,tracked=dict(cards=29,law='L1249',names='unknown',readers='supplied',known='385/1027 (3/8)',scope='dev; fresh pending' if fresh else 'dev',additional_worker_seconds_per_arm=nominal,shared_pool_worker_seconds=5400,full_pipeline_worker_seconds=5400+nominal,validated_frontier='511/1027 (50%), 1298/1326 unchanged'),minimum_free_bytes=minimum,awake_seconds=elapsed))
    def cell(v):return f'{v["correct"]} / '+('yes' if v['certified'] else 'no')
    table='\n'.join(f'|{v["tag"]}|{v["one_coverage"]} → {v["base_two_coverage"]} / {v["two_coverage"]}|{min(v["one_bank_counts"][1:])}–{max(v["one_bank_counts"][1:])} → {min(v["two_bank_counts"][1:])}–{max(v["two_bank_counts"][1:])}|{cell(v["one"])}|{cell(v["two"])}|{v["one"]["pipeline_seconds"]:.2f} / {v["two"]["pipeline_seconds"]:.2f}|' for v in result)
    chance='; '.join(f'{v["tag"]} {v["one_random_equivalent_coverage"]:.2f} → {v["two_random_equivalent_coverage"]:.2f}' for v in result)
    curves='; '.join(v['tag']+': '+ ' versus '.join('/'.join(str(v[arm]['components'][f'{v["tag"]}_{arm}_{c}']['correct']) for c in ('top0','top1','polish0','polish1')) for arm in ('one','two')) for v in result)
    freshtext='Stage 4 was not entered because the main GO rule failed. EN_b, FI_b and the 1351 null remain unopened/unrun.'
    if fresh:
        new=[v for v in fresh['cases'] if v['tag'] in ('EN_c','FI_c')]
        selected=', '.join(f'{v["tag"]} [{v["source"]["id"]}]({v["source"].get("catalog_url",v["source"]["url"])})' for v in new)
        freshtext=f'Stage 4 freezes four plants plus the 1351 null at 6,180 nominal solver worker-seconds/case. New works {selected} pass the recorded 1351-lineage ID/title/provider-alias/normalized-body checks and were reserved before generation; all inputs/answers are sealed before a fresh solver call. Full commands, binaries, budgets and seals are in FRESH_HANDOFF.json. FI_b and the 1351 null stay opaque here. '
        if enb and enb['status']=='RUN_SEALED_UNGRADED':freshtext+=f'EN_b ran for{enb["actual_worker_seconds"]:.2f}s and is sealed, physical certificate={enb["physical_certificate"]}; its answer remains unopened for aggregate fresh evaluation. '
        else:freshtext+=f'EN_b was handed off unrun: {enb["remaining_awake_seconds"]:.0f}s remained at scheduling, below its 6,180 s nominal pipeline before closeout. '
        freshtext+='A catalog-only source adapter handles stripped mirror headers; it was frozen before generation and preserves the normalized bodies, worker, seeds and budgets. '
        freshtext+='The fresh gate is pending, not passed; no frontier or owner-gate credit.'
    lead=(f'**GO: two-step banks certify {wins["two"]}/4 hard practice plants versus {wins["one"]}/4 one-step controls.**' if s3['status']=='GO' else f'**STOP: two-step banks certify {wins["two"]}/4 hard practice plants versus {wins["one"]}/4 one-step controls, below the main GO rule.**')
    text=f'''# BANK2 — step 1358, lane 2

{lead} EN_a and FI0 recover readable synthetic text; the historical FI1 replay also reproduces readable text. The new shuffled-suffix null is uncertified and rejected by frozen A27v3. No Eye ciphertext was read, hashed or fitted.

|Plant|Coverage one → base/repaired two /26|Rows/letter one → two|One correct / cert|Two correct / cert|Wall one / two, s|
|---|---:|---:|---|---|---:|
{table}

Counts include 385 supplied positions; uncertified text is a projection. Both arms receive 780 additional worker-seconds/case, sharing the same historical 5,400 s pool. All main outputs were sealed before grading. Exact legality, all-nine forward encryption, inverse decoding and every known prefix are independently checked. Correct characters never feed search or selection.

Stage 0 PASS: all five 1348 source pins and both 1348/1351 binary pairs agree. Four known-key round trips pass 36 messages/4,108 characters. Original and file-bank 180 s controls reproduce both historical FI1 certificate payloads byte for byte after canonical serialization, including key/text/score/LM/hits; complete candidate counts agree. Runtime-dependent receipt counters are reported separately. An insertion-order-only comparison bug was repaired with zero solver recalls.

Stage 1 PASS: base two-step coverage reproduces 1355's 26/25/25/26. The 13/18 historical EN_a/FI_a figures are raw pool unions; the corresponding one-step banks cover 18/19. The frozen rule unions pooled rows and every legal one/two position-transposition conjugate. A bank under 20 rows additionally receives the first 1,000 lexicographic legal rows within one even generator of an original pooled row. Only FI_a letter 14 triggers it, and its coverage stays 25/26. Coverage is conditional on the remaining planted key, not a joint-key guarantee.

Legal-row denominators are 756 for ordinary nonfixed letters, 68,356 for letter 14, and one fixed identity row 0; unrestricted defect 0/2 permutations total 78,562. Same-size random banks' expected equivalent-row coverage /26 is {chance}. STAGE1 retains every bank-size/denominator fraction and hypergeometric probability. Independent pointwise conjugation, row legality, combinatorial counts and probability replay pass.

EN_a complete-pass scaling is {s1['scaling']['one']['seconds']:.3f}s → {s1['scaling']['two']['seconds']:.3f}s ({s2['larger_bank_pass_ratio']:.2f}×). Below 60 s, so ascent stays 180 s/arm; 15 s restart deadlines, naming, objective, starts and two 300 s 1298 polishes are unchanged. Pilot GO: EN_a {s2['plant']['one']['correct']} → {s2['plant']['two']['correct']} correct, gain {s2['correct_character_advantage']}; only two-step certifies. Top0/top1/polish0/polish1 curves (one versus two): {curves}.

The new null gets six own restarts (1,200/1,200/1,200/600/600/600s), its own frozen bank and 780 s recombination: 6,180 nominal worker-seconds. Seed 135800901 preserves all prefixes, lengths and suffix multisets; independent shuffle replay passes. It is uncertified/unreadable, A27v3 score {null['features']['score']:.3f}; independent scalar features agree. Stage 3 {s3['status']}. {freshtext}

|Cards|Law|Names / readers|Known|Scope|Budget per case|
|---|---|---|---|---|---|
|29|L1249|unknown / supplied|385/1,027 (3/8)|dev; fresh pending|5,400s shared pool +780s/arm; fresh/null6,180s|

Start 2026-11-17T05:55:18Z; closeout checkpoint {elapsed:.1f}/14,400 awake seconds. Peak two single-thread numerical workers; all recorded children/helpers reaped. Disk minimum {minimum/1024**3:.2f} GiB, 6 GiB launch floor. New bulk/temp/cache only generated/b2_1358; compact receipts results/bank2_1358_20261117. Post-seal NumPy namespace repair affects independent replay only; no frozen search or output changed. Historical pins/shared lane1 ledgers preserved; validated frontier 511/1,027 (50%), 1298/1326 unchanged. Initial filename-only discovery was broader than intended; no forbidden/private content opened.

NEXT: {nexttask}
'''
    (ROOT/'notes/BANK2_20261117.md').write_text(text)
    summary=f'Two-step row banks certify {wins["two"]}/4 hard 29-card development plants against {wins["one"]}/4 matched one-step controls, with readable synthetic recovery and independent re-encryption on EN_a and FI0. The new independently pooled shuffled-suffix null is uncertified and unreadable, and '+('a frozen five-case lane3 fresh handoff is prepared.' if fresh else 'the main GO rule stops further work.')
    pending=f'''# Step1358 pending Tier1 rows

{summary}

|Date|Step|Tier|Idea / scope|Result|Budget|Receipt|
|---|---|---|---|---|---|---|
|2026-11-17|1358|1|BANK2,29-card L1249,names unknown/readers supplied,385/1027 (3/8),dev|{s3['status']}; two {wins['two']}/4 versus one {wins['one']}/4; null uncertified/unreadable; fresh pending|5,400s shared pool +780s/arm; fresh/null6,180s|notes/BANK2_20261117.md; results/bank2_1358_20261117/VERDICT.json|

NEXT: {nexttask}
'''
    (ROOT/'notes/pending/step1358_IDEAS_ROWS.md').write_text(pending)
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    dump('BULK_MANIFEST',dict(files=files,bytes=sum(v['bytes'] for v in files),commands=[f'{PY} -B scripts/b2_1358_stages.py stage0',f'{PY} -B scripts/b2_1358_stages.py stage0_finish',f'{PY} -B scripts/b2_1358_stages.py stage1',f'{PY} -B scripts/b2_1358_run.py stage2',f'{PY} -B scripts/b2_1358_evaluate.py pilot',f'{PY} -B scripts/b2_1358_evaluate.py launch_main',f'{PY} -B scripts/b2_1358_audit.py audit_banks',f'{PY} -B scripts/b2_1358_nullcheck.py',f'{PY} -B scripts/b2_1358_audit.py audit_outputs',f'{PY} -B scripts/b2_1358_audit_extra.py',f'{PY} -B scripts/b2_1358_fresh.py freeze',f'{PY} -B scripts/b2_1358_prepare_adapter.py',f'{PY} -B scripts/b2_1358_fresh.py launch_EN_b'],fresh_handoff=pin(R/'FRESH_HANDOFF.json') if fresh else None,dependencies='Python3.12 numpy scipy,AppleClang C++17; pinned1348/1298 sources/LM and named synthetic packet/pool pins. Seeds/rules in BANK_FREEZE/RUN_FREEZE/FRESH_FREEZE; catalog fallback in SOURCE_LOADER_ADAPTER_FREEZE.',regeneration='Historical commands; use a new task namespace and preserve prior receipts. Time-capped settings/seeds reproduce the experiment, not machine-dependent iteration counts.'))
    dump('CLOSE',dict(utc=utc(),awake_seconds=clock('final_report_complete'),verdict=pin(R/'VERDICT.json'),report=pin(ROOT/'notes/BANK2_20261117.md'),all_recorded_children_reaped=True))
    checkpoint('Final main verdict, fresh status, independent audit and pending Tier1 row')
if __name__=='__main__':report()
