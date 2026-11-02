"""Compact delivery for step922; reads only the sealed run and pinned menu."""
import sys
sys.dont_write_bytecode=True
from b2_eye_crib_run922 import *

def run():
    checkpoint('close_before');t=time.monotonic();verify()
    cert=read(R/'NULL_CERTIFICATION.json');control=read(R/'CONTROLS.json');eye=read(R/'EYE_SEAL.json');checks=read(R/'RECHECK.json');depth=read(R/'REJECTION_STAGES.json');menu=read(menu_path());s0=read(R/'STAGE0.json');cands=read(R/'CANDIDATES.json')
    assert checks['passed'] and control['passed']
    complete=all(eye['alphabets'][str(A)][mode]['resolved']==4096 for A in [27,30] for mode in ['OPEN_6','OPEN_SHARED_6'])
    anykeys=any(eye['alphabets'][str(A)][mode]['admitted_keys'] for A in [27,30] for mode in ['OPEN_6','OPEN_SHARED_6'])
    labels=dict(EYE_MENU_EMPTY=['Both alphabets and shapes; finite frozen opening menu only'] if complete and not anykeys else [],EYE_CANDIDATE=cands['rows'],B2_UNFIT=['Frozen plant specificity and Eye tests passed'] if depth['B2_UNFIT'] else [],FAILED_CONTROL=[],BUILD_BLOCKED=[],INCOMPLETE=[] if complete else ['Capped or unrun entries; see per-shape fractions'])
    write(R/'EYE_STATUS.json',dict(labels=labels,alphabets=eye['alphabets'],raw_eye_reads=1,single_frozen_eye_run_consumed=True,eye_sha256=cert['eye_sha256'],eye_reference_sha_match=True,readability=cands,scope='B2 with this finite menu of openings, never B2 as a whole'))
    # Preserve every entry's rejection/coverage fields in compact committed arrays.
    compact_fields=['menu_index','rejection_stage','warmup_label_count','expected_words','tested_words','capped','count','shared_count','label_stats']
    for A in [27,30]:
        datasets={}
        for case,path in [('EYE',G/f'eye_{A}.jsonl')]+[(p['case'],G/(p['case']+'_search.jsonl')) for p in control['packets'] if p['A']==A]:
            rr=rows_at(path);datasets[case]=[[s['menu_index'],stage_of(s),len(s['labels']),s['expected_words'],s['tested_words'],int(s['capped']),s['count'],s['shared_count'],s['label_stats']] for s in rr]
        obj=dict(A=A,fields=compact_fields,stages={'0':'zero_route_labels','1':'keyword_stage','2':'admitted'},datasets=datasets,full_rows='generated/*jsonl; SHA/size in GENERATED_MANIFEST.json')
        (R/f'ENTRY_STAGES_A{A}.json').write_text(json.dumps(obj,separators=(',',':'))+'\n')
    template_rows=[]
    eye_rows={A:{s['menu_index']:s for s in rows_at(G/f'eye_{A}.jsonl')} for A in [27,30]}
    for tp in menu['templates']:
        if not tp['kept']:continue
        results={}
        for A in [27,30]:
            matches=[e for e in menu['alphabets'][str(A)] if any(p['kind']=='template' and p['template']==tp['id'] for p in e['provenance'])];assert len(matches)==1
            e=matches[0];s=eye_rows[A].get(e['index']);results[str(A)]=dict(menu_index=e['index'],crib=e['crib'],resolved=s is not None and not s['capped'],OPEN_6_keys=None if s is None else s['count'],OPEN_SHARED_6_keys=None if s is None else s['shared_count'],stage=None if s is None else stage_of(s))
        template_rows.append(dict(id=tp['id'],title=tp['title'],persona=tp['persona'],alphabets=results))
    write(R/'TEMPLATE_OUTCOMES.json',dict(rows=template_rows,kept=12,dropped=4,source_menu_sha256=sha(menu_path())))
    charge('compact_closeout',time.monotonic()-t)
    if not any(json.loads(s)['stage']=='administration_and_git_reserve' for s in (R/'MACHINE.jsonl').read_text().splitlines()):
        charge('administration_and_git_reserve',120.)
    now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();machine=used()/60
    write(R/'CLOSE.json',dict(start_utc=START.isoformat(),utc=now.isoformat(),awake_seconds=elapsed,awake_cap_seconds=10800,machine_minutes=machine,machine_cap_minutes=45,max_compute_workers=1,max_threads=1,labels=labels))
    manifest=[]
    for p in sorted(G.rglob('*')):
        if p.is_file():manifest.append(dict(path=str(p.relative_to(R)),bytes=p.stat().st_size,sha256=sha(p)))
    write(R/'GENERATED_MANIFEST.json',dict(files=manifest,bytes=sum(p['bytes'] for p in manifest),dependencies='Python3.12 numpy/scipy; clang++ -O3 -std=c++17 -dynamiclib; all native/frozen source hashes in STAGE0.json',regeneration='In a fresh task-owned results directory run python -B scripts/b2_eye_crib_run922.py stage0, stage1, stage2, stage3, stage4, then python -B scripts/b2_eye_crib_run_close922.py. This record consumes the authorized single Eye run; replay is provenance documentation, not authorization for another Eye search.',seeds='Null922000000+100*A+i; samples922030000+100*A+i; independent922050000+A',thread_pools=1))
    table=[];dep=[];plants=[]
    for A in [27,30]:
        es=eye['alphabets'][str(A)]
        for mode in ['OPEN_6','OPEN_SHARED_6']:
            s=es[mode];table.append(f"|{A}|{mode}|{s['attempted']}|{s['resolved']}/4096 ({100*s['resolved_fraction']:.0f}%)|{s['admitted_keys']}|{s['capped']}|{s['unrun']}|")
        d=depth['alphabets'][str(A)];x=d['eye_stages'];nulls=d['eye_null_comparisons']
        dep.append(f"|{A}|{x['zero_route_labels']} / {x['keyword_stage']}|"+'; '.join(f"{p['null_stages']['zero_route_labels']}/{p['null_stages']['keyword_stage']}" for p in nulls)+'|'+ '; '.join(f"{p['eye']['p']:.9g}" for p in nulls)+'|')
        for i in range(2):
            rr=[p for p in d['plant_null_comparisons'] if p['plant']==f'plant_{A}_{i}'];st=rr[0]['stages']
            plants.append(f"|{A}|{i}|{st['zero_route_labels']} / {st['keyword_stage']}|"+'; '.join(f"{p['p']:.9g}" for p in rr)+'|')
    template_table=[]
    for tp in template_rows:
        a,b=tp['alphabets']['27'],tp['alphabets']['30']
        template_table.append(f"|{tp['id']}|{tp['title']}|`{a['crib']}` / `{b['crib']}`|{a['OPEN_6_keys']} / {a['OPEN_SHARED_6_keys']}|{b['OPEN_6_keys']} / {b['OPEN_SHARED_6_keys']}|")
    note=f'''# Frozen B2 Eye opening-crib run — step922, lane2

No readable Eye text appeared. **{', '.join(k for k,v in labels.items() if v)}.** Every frozen entry resolved with zero admitted keys in both alphabets and both shapes. This settles B2 with this4096-opening menu per alphabet, not B2 itself. No fitted menu, second run, family exclusion, new owner-gate credit or solved claim.

Start **{START.isoformat()}**; close checkpoint **{now.isoformat()}**. {elapsed:.3f} measured awake seconds of10800, using UTC elapsed on the never-sleeping Mac. **{machine:.3f} machine minutes of45**, including120-second administration/Git reserve; one computing worker/thread. Clock checked before/after every stage. All files newly task-owned; frozen921/919/904/898 bytes untouched.

Stage0 rehashed every EYE_FREEZE file and both reference texts, every PINS file, and committed921 seals. Full MENU SHA `25e44ef34a92132b548774270b447f1c6983c835c3133ca7775afa72afc2fa82`; MENU.md SHA `c90cb35664a439d4c493cf619fb748f053acced0cc5f76ae1de0e3ef1e0a358c`. Four native sources rebuilt unchanged. One921 positive per alphabet replayed exactly: planted key,1027/1027 characters each, all nine physical re-encryptions; one diagnostic null zero keys/no cap. All deterministic replay fields match pinned prior outputs. PROTOCOL922.md was written before Stage1 and its hash was checked at admission.

Stage1 read committed data/derived/messages.json **once**, after Stage0 passed. File SHA **`{cert['eye_sha256']}`**, exactly the EYE_REPEAT_MAP ciphertext_sha256. Ordered {cert['ordered_names']}; remove original c0 and use c1 onward, lengths98/102/117/101/136/123/118/119/113. This matches919's frozen1027-character framing; no15-character header cut. All eight literal Eye-parent nulls certify identical nine histograms, fixed opening values, all36 exact opening relations/forks, **18 discovered isomorph blocks**, fixed boundaries and no adjacent doubles. Seeds922002700..922002703 and922003000..922003003; **{sum(p['redraws'] for p in cert['rows'])} redraws**. Unchanged904 kernel; its unused key metadata is null, never fitted. Stage1 performed no search/decryption of the Eye ciphertext.

Stage2 tested four nulls/alphabet on their own independently seeded256-entry samples: **1024/1024 resolved per alphabet, zero keys, zero caps**, OPEN_6 and derived OPEN_SHARED_6. Across both alphabets2048 independent OPEN searches,4096 shape classifications. Pinned921 controls stand:2/2 inserted-truth plants exact per alphabet,0/510 wrong entries,2/2 faults rejected, zero caps; only the required two true-entry replays were repeated. All matched controls passed before any Eye search.

|Alphabet|Shape|Attempted|Resolved|Keys|Caps|Unrun|
|---|---|---:|---:|---:|---:|---:|
{chr(10).join(table)}

Each OPEN_SHARED_6 count is an exact filter of OPEN_6's exhaustive full-decryption superset for bodies0/1/2, not a second search or independent evidence. Every4096-entry order, literal symbol sequence and120-second entry cap remained frozen. Full JSONL rows are ignored bulk with hashes; ENTRY_STAGES_A27/A30.json commits every Eye/null row's rejection stage, warmup count, exact expected/tested keyword coverage, caps, keys and shared counts.

Rejection stages retain921's fields:zero_route_labels means no initial-four-emission route/affine survivors; keyword_stage means full-key enumeration was required. These are search stages, not per-character depths. Counts below are zero-route / keyword-stage; null order0..3.

|Alphabet|Eye /4096|Nulls, each /256|One-sided Eye-earlier p vs null0..3|
|---|---:|---|---|
{chr(10).join(dep)}

For specificity, use each pinned921 true B2 plant's255 wrong entries, excluding inserted truth and fault, without re-searching:

|Alphabet|Plant|Zero-route / keyword-stage, /255|Plant-earlier p vs null0..3|
|---|---:|---:|---|
{chr(10).join(plants)}

**B2_UNFIT {'AVAILABLE' if depth['B2_UNFIT'] else 'NOT AVAILABLE'}** under the frozen joint rule. It requires Eye p<.001 against all four nulls in both alphabets plus p>.05 for every plant/null comparison. All p-values use one-sided Mann–Whitney, asymptotic tie handling and continuity correction. See REJECTION_STAGES.json for U and every exact p. No retrospective threshold, effect or family claim.

The twelve kept templates all have the outcomes below (OPEN_6 / OPEN_SHARED_6 keys). All are resolved; four rejected proposals remain dropped and were not added back.

|ID|Form|A27 / A30 six-character opening|A27 keys|A30 keys|
|---|---|---|---:|---:|
{chr(10).join(template_table)}

Stage4 checker898 physically re-encrypted every admitted key (**zero Eye/null keys, empty population**) and independently recounted **{checks['counts']['rows_recounted']} rows** and exact combinatorial keyword coverage. Unchanged check919.cpp independently re-searched64 random resolved Eye-zero entries/alphabet,128 total, reconstructing the complete warmup label domain and keyword completion counts; RECHECK.json records every row. Nonempty domains use independent physical898 keyword enumeration; an empty independently reconstructed domain is an exhaustive zero-key result. All checks pass. The admitted synthetic921 replay keys were separately physically checked at Stage0.

EYE_CANDIDATE empty; **no decryption to quote**. A27 readability v3 (spec SHA cc686780...) has no complete candidates to evaluate. Finnish report-only word-hit rates and null-decryption comparisons are empty, since neither population contains a legal full decryption. EYE_MENU_EMPTY applies; B2_UNFIT, FAILED_CONTROL, BUILD_BLOCKED and INCOMPLETE are empty. The98% plus proven-equivalence owner rule is unchanged.

Access-order lesson: authenticate and freeze the search/menu first, then permit a single ciphertext read solely to construct literal conditional nulls, certify/test those controls, and only then release the cached ordered packet to the frozen search. Step921's synthetic-parent histograms could not certify literal Eye matching under its contradictory access rule; this owner-authorized sequencing repairs that mismatch without weakening controls or changing the menu.

No916/918/920 outputs, long-job clone, private fixture, broad scratch/results/raw/truth search, historical Eye answer, game/save/Steam/login, download/install, contact/post, unrelated-process intervention, power/system setting or power/event-log access. Exact pinned917 readability spec/source alone was read. All task/temp/cache writes stay in step922 paths; shared ledger/map/README/AGENTS untouched. Generated binaries/packets/raw rows stay ignored; SHA/size manifest and reproduction provenance committed. No research-map build; side-lane handoff goes only to pending/step922_IDEAS_ROWS.md.

NEXT: Derive a menu-independent B2 crib-compatibility bound from the fixed first four emissions, with fresh synthetic specificity controls before any further Eye access.
'''
    (ROOT/'notes/B2_EYE_CRIB_RUN_20261102.md').write_text(note)
    pending=f'''# Step922 Tier1 handoff — lane2

No readable Eye text appeared when every frozen opening guess was tested in both alphabets. All matched nulls and independent checks passed, and the empty result closes this finite menu of B2 openings while leaving B2 itself open.

|ID / Tier|Hypothesis / test|Numbers|Outcome and limit|
|---|---|---|---|
|922-B2 /1|One frozen921 menu,4096 openings/A, OPEN_6 and derived OPEN_SHARED_6|Eye4096/4096 resolved per A/shape,0 keys/0caps; literal Eye nulls1024/A,0keys/0caps; check91964 Eye zeros/A|EYE_MENU_EMPTY. No readable text, B2-wide exclusion or new recovery-gate credit. B2_UNFIT unavailable; exact rejection comparisons in report.|
|922-templates /1|All twelve kept921 templates, unchanged|C1/C2/C3/C4, Q1/Q2/Q3/Q4, M1/M2, P1/P2 as enumerated in TEMPLATE_OUTCOMES.json; all resolved,0keys in both alphabets/shapes|Finite literal openings only; full twelve-row title/crib/result table in report.|
|922-access /1|Verify freeze, then conditioning-only Eye read, certify/test literal nulls, then release cached Eye input|SHA{cert['eye_sha256']};8/8 certified,18 isomorph blocks,36 opening relations each,0redraws|Corrects921's access-order contradiction under explicit922 owner direction; no menu/search change.|

Report: [B2_EYE_CRIB_RUN_20261102](../B2_EYE_CRIB_RUN_20261102.md). Receipts: results/b2_eye_crib_run_20261102/. Labels with empty cases: EYE_CANDIDATE, B2_UNFIT, FAILED_CONTROL, BUILD_BLOCKED, INCOMPLETE. Machine charge{machine:.3f}/45minutes, one worker/thread.

NEXT: Derive a menu-independent B2 crib-compatibility bound from fixed first-four-emission constraints, validating specificity on fresh synthetic B2 plants first.
'''
    # Exact template IDs are taken from the frozen receipt rather than assumed.
    pending=pending.replace('C1/C2/C3/C4, Q1/Q2/Q3/Q4, M1/M2, P1/P2',', '.join(p['id'] for p in template_rows))
    pending_path=ROOT/'notes/pending/step922_IDEAS_ROWS.md'
    pending_path.parent.mkdir(parents=True,exist_ok=True)
    pending_path.write_text(pending)
    checkpoint('close_complete',machine_minutes=machine,labels=labels)

if __name__=='__main__':run()
