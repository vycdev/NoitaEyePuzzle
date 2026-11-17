"""Compact BANK2 closeout; shared research ledgers remain lane1-owned."""
from b2_1358_common import *
def finish():
    priority();elapsed=clock('closeout_before',True)
    s0=read(R/'STAGE0.json');s1=read(R/'STAGE1.json');s2=read(R/'STAGE2.json')
    s3=read(R/'STAGE3.json') if (R/'STAGE3.json').exists() else None
    assert read(R/'BANK_AUDIT.json')['status']=='PASS' and read(R/'OUTPUT_AUDIT.json')['status']=='PASS'
    rows=s3['rows'] if s3 else [s2['plant']]
    bytag={r['tag']:r for r in rows};null=s2['null'];f=read(R/'RUN_FREEZE.json')
    status=s3['status'] if s3 else s2['status']
    assert status=='STOP','GO requires authorized fresh handoff before this closeout'
    result=[]
    for tag in TAGS:
        b=s1['banks'][tag];r=bytag.get(tag)
        result.append(dict(tag=tag,one_coverage=b['one_coverage']['coverage'],base_two_coverage=b['base_coverage']['coverage'],two_coverage=b['two_coverage']['coverage'],one_bank_counts=b['one']['counts'],two_bank_counts=b['two']['counts'],one_random_equivalent_coverage=b['one_coverage']['random_expected_equivalent_coverage'],two_random_equivalent_coverage=b['two_coverage']['random_expected_equivalent_coverage'],one=r['one'] if r else None,two=r['two'] if r else None))
    events=[json.loads(x) for x in (R/'CLOCK.jsonl').read_text().splitlines()]
    minimum=min(x['free_bytes'] for x in events)
    dump('VERDICT',dict(status='STOP',stopped_after='Stage3' if s3 else 'Stage2',rows=result,null=null,synthetic_only=True,Eye_access=False,owner_gate_credit=0,p83_credit=0,tracked=dict(cards=29,law='L1249',names='unknown',readers='supplied',known='385/1027 (3/8)',scope='dev',additional_worker_seconds_per_arm=f['additional_worker_seconds_per_arm'],full_pipeline_worker_seconds_per_case=f['full_pipeline_worker_seconds']),unrun_main=[] if s3 else TAGS[1:],fresh_handoff='NOT_AUTHORIZED_BY_DEV_GO',sealed_1351_cases_untouched=['EN_b','FI_b','null'],minimum_free_bytes=minimum,awake_seconds=elapsed))
    files=[]
    for path in sorted(G.rglob('*')):
        if path.is_file():files.append(pin(path))
    dump('BULK_MANIFEST',dict(files=files,bytes=sum(x['bytes'] for x in files),commands=[f'{PY} -B scripts/b2_1358_stages.py stage0',f'{PY} -B scripts/b2_1358_stages.py stage0_finish',f'{PY} -B scripts/b2_1358_stages.py stage1',f'{PY} -B scripts/b2_1358_run.py stage2',f'{PY} -B scripts/b2_1358_evaluate.py pilot',f'{PY} -B scripts/b2_1358_audit.py audit_banks',f'{PY} -B scripts/b2_1358_audit.py audit_outputs'],dependencies='Python3.12 numpy scipy; clang++ AppleClang C++17; frozen1348/1298 sources, LM and named synthetic packet/pool pins in STAGE0/RUN_FREEZE.',regeneration='Historical execution commands; preserve receipts and bulk. Use a new task namespace for independent regeneration. Timed search fixes settings and seeds but not machine-dependent iteration counts. All seeds and row-bank rules are in BANK_FREEZE.json.'))
    table=[]
    for v in result:
        def cell(arm):
            x=v[arm]
            return f'{x["correct"]} / '+('yes' if x['certified'] else 'no') if x else 'not run'
        table.append(f'|{v["tag"]}|{v["one_coverage"]}|{v["base_two_coverage"]} / {v["two_coverage"]}|{min(v["two_bank_counts"][1:])}–{max(v["two_bank_counts"][1:])}|{cell("one")}|{cell("two")}|')
    en=s2['plant'];counts=lambda arm:' / '.join(str(en[arm]['components'][f'EN_a_{arm}_{s}']['correct']) for s in ('top0','top1','polish0','polish1'))
    maintext='Stage 3 STOP; the main comparison did not meet its two-certificate rule.' if s3 else 'Stage 3 is unrun under the prescribed pilot STOP. These are not measured 0/4 main results.'
    nexttask='Test a bank-aware restart deadline allowing one complete two-step coordinate pass, with matched one-step worker-seconds.'
    note=f'''# BANK2 — step1358, lane2

**STOP: widening the bank did not clear the frozen {'main' if s3 else 'EN_a pilot'} rule.** EN_a selected accuracy is {en['two']['correct']}/1,027 for two-step versus {en['one']['correct']}/1,027 for one-step, a {s2['correct_character_advantage']:+d}-character difference; certification is {en['two']['certified']} versus {en['one']['certified']}. The newly generated shuffled-suffix null is uncertified and {'passes' if null['readable'] else 'fails'} frozen A27v3 readability. Readable synthetic text appears only in the historical FI1 replay. No Eye input was read, hashed or fitted.

|Plant|One coverage /26|Base two / repaired two /26|Two-bank rows per letter|One: correct / certified|Two: correct / certified|
|---|---:|---:|---:|---|---|
{chr(10).join(table)}

Stage0 PASS: all five1348 source pins and both1348/1351 binary pairs agree. Four known-key round trips pass36 messages/4,108 characters. Both180s one-step replay arms reproduce the two historical FI1 certificate payloads (key, text, score, LM and hits) byte for byte after canonical serialization; full candidate-count vectors agree. Clock-dependent receipt counters differ, as expected for timed search. An insertion-order-only serialization check was repaired with zero solver recalls; its receipt is retained.

Stage1 PASS: the base rule reproduces1355's26/25/25/26 coverage. The historical13/18 counts are raw pool unions; the actual EN_a/FI_a one-step banks cover18/19 rows. Freeze precedes current grading. Banks union pooled rows and every legal one/two position-transposition conjugate. Only FI_a letter14 triggers the frozen <20-row rule: add the first1,000 lexicographic legal rows within one even generator of an original pooled row. It leaves coverage25/26. Coverage is answer-only substitution into the remaining planted key, not a joint-solver guarantee.

There are756 legal rows for each ordinary nonfixed letter,68,356 for letter14, and one fixed row0 (78,562 unrestricted defect0/2 permutations). Across the26 nonfixed letters, random banks with the observed per-letter sizes have expected equivalent-row coverage: '''+', '.join(f'{v["tag"]} {v["one_random_equivalent_coverage"]:.2f} → {v["two_random_equivalent_coverage"]:.2f}' for v in result)+f'''. Exact per-letter bank/denominator fractions and hypergeometric probabilities are retained in STAGE1. Independent pointwise conjugation, legality, combinatorial-count and probability checks pass.

The EN_a complete pass takes {s1['scaling']['one']['seconds']:.3f}s one-step versus {s1['scaling']['two']['seconds']:.3f}s two-step ({s2['larger_bank_pass_ratio']:.2f}×). This is below60s, so both retain180s ascent plus two300s polishes:780 additional worker-seconds/arm, sharing the historical5,400s pool. The15s restart deadline is unchanged. Ascent records {en['one']['ascent']['names_calls']:,} / {en['two']['ascent']['names_calls']:,} naming calls and {en['one']['ascent']['passes']} / {en['two']['ascent']['passes']} passes. Top0/top1/polish0/polish1 accuracy curves are one {counts('one')}; two {counts('two')}. Selected-arm walls are {en['one']['pipeline_seconds']:.3f}s / {en['two']['pipeline_seconds']:.3f}s. Accuracy is measured only after all pilot outputs are sealed.

The new null preserves prefixes, shuffles suffixes with seed135800901, and gets its own six unchanged restarts (1,200/1,200/1,200/600/600/600s), bank and780s recombination, total6,180 worker-seconds. Its A27v3 four-gram score is {null['features']['score']:.3f}; scalar replay agrees. {maintext} Stage4 is not entered; EN_b, FI_b and the1351 null remain unopened/unrun, and no fresh handoff is claimed. The post-seal evaluator supplies a missing NumPy namespace import to independent projection replay; no frozen search source, setting or sealed output changes.

|Cards|Law|Names / readers|Known|Scope|Budget per case|
|---|---|---|---|---|---|
|29|L1249|unknown / supplied|385/1,027 (3/8)|dev|5,400s reused pool +780s/arm; null6,180s|

Start2026-11-17T05:55:18Z; closeout checkpoint {elapsed:.1f}/14,400 awake seconds. Peak two single-thread numerical workers; all recorded children/helpers reaped. Minimum disk {minimum/1024**3:.2f}GiB;6GiB launch floor. New bulk/temp/cache only generated/b2_1358; compact receipts results/bank2_1358_20261117. Historical pins and shared lane1 ledgers preserved; no owner-gate/p83 credit. The validated frontier remains511/1,027 (50%),1298/1326. Initial filename-only listing was broader than intended; no forbidden task or private content was opened.

NEXT: {nexttask}
'''
    (ROOT/'notes/BANK2_20261117.md').write_text(note)
    pending=f'''# Step1358 pending Tier1 rows

Two legal-conjugation banks reproduce26/25/25/26 conditional row coverage, but the frozen matched EN_a pilot stops at {en['two']['correct']} versus {en['one']['correct']} correct characters with no certificate. The new independently pooled shuffled-suffix null is uncertified and unreadable; the larger bank costs {s2['larger_bank_pass_ratio']:.2f} times as much per complete pass.

|Date|Step|Tier|Idea / scope|Result|Budget|Receipt|
|---|---|---|---|---|---|---|
|2026-11-17|1358|1|BANK2,29-card L1249, names unknown/readers supplied,385/1027 (3/8),dev|STOP; EN_a one {en['one']['correct']}/1027, two {en['two']['correct']}/1027; neither certified; base coverage26/25/25/26; fresh unrun|5,400s shared pool +780s/arm; new null6,180s|notes/BANK2_20261117.md; results/bank2_1358_20261117/VERDICT.json|

NEXT: {nexttask}
'''
    (ROOT/'notes/pending/step1358_IDEAS_ROWS.md').write_text(pending)
    dump('CLOSE',dict(utc=utc(),awake_seconds=clock('closeout_complete'),verdict=pin(R/'VERDICT.json'),report=pin(ROOT/'notes/BANK2_20261117.md'),workers_reaped=True))
    checkpoint('Final STOP, independent audit, compact report and pending Tier1 row')
if __name__=='__main__':finish()
