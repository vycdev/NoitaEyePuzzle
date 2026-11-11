"""Compact report, lane1 ledger folding, and shared map closeout."""
from tq1283_common import *
def fnum(v,d=1):return '—' if v is None else f'{v:.{d}f}'
def finish():
    clock('stage4_before');summary=read(R/'SUMMARY.json');rows=summary['rows'];stages=read(R/'STAGES.json')
    assert stages['stage1'].startswith('COMPLETE')
    from tq1283_replay import run
    run()
    plants=[r for r in rows if not any(k in r['tag'] for k in ('shuffle','free'))]
    base=[r for r in plants if r['known_letters']==0]
    nulls=[r for r in rows if any(k in r['tag'] for k in ('shuffle','free'))]
    passed=[r for r in base if r['success']];knownpassed=[r for r in plants if r['known_letters'] and r['success']]
    k50=sum(r['success'] for r in plants if r['tag'].endswith('_known50'))
    k75=sum(r['success'] for r in plants if r['tag'].endswith('_known75'))
    fresh=[r for r in plants if r['tag'].startswith('knownfresh') or r['tag'].startswith('fresh')]
    fresh_status=f"Fresh {stages.get('known_prefix_percent',0)}% supplied-prefix check: **{sum(r['success'] for r in fresh)}/4**." if fresh else 'Fresh check: NOT_ELIGIBLE;0 plants drawn.'
    rung_status=f"{min(r['known_letters'] for r in knownpassed)}/1027: lowest passing dev grid rung; fresh{sum(r['success'] for r in fresh)}/4" if knownpassed else 'UNESTABLISHED;0/511/766 supplied tested'
    recovery_status='Supplied-prefix practice plaintext was recovered.' if knownpassed else 'No practice plaintext passed recovery.'
    compact_status=f'Ciphertext-only0/2;50%{k50}/2;75%{k75}/2; '+fresh_status
    largest=max((r['p'] for r in passed),default=None)
    if largest:answer=f'Largest development deck cracked from ciphertext alone: **p={largest}**.'
    elif knownpassed:answer=f'No ciphertext-only deck passed. At p=29, the lowest passing development rung supplied **{min(r["known_letters"] for r in knownpassed)}/1027 letters**.'
    else:answer='**No ciphertext-only frontier was established: p=29 failed both languages, and neither the 50% nor 75% supplied-prefix rung produced a complete legal decode.**'
    validread=sum(r.get('readable_valid_output',False) for r in nulls)
    accepts=sum(r.get('EN_readability_v3',{}).get('accepted_v3',False) for r in nulls)
    lm=read(R/'LM.json')['models'];elapsed=clock('report_clock')
    primary_path=str(R.relative_to(ROOT));variant='v2_' if R.name=='v2' else ''
    restart_note='Primary results use the source-disjoint **v2** restart. Three original training works appeared in concurrent1282 plants; v1 remains diagnostic only, with known50% calls interrupted. Replacement sources and unchanged decoder mathematics were refrozen before fresh seeds (SOURCE_RESTART.json).' if variant else ''
    table='|Case (p=29)|Known letters|Correct /1027|Names /29|Legal /≥98%|Seconds|\n|---|---:|---:|---:|---|---:|\n'
    for r in plants:
        label=r['tag'].replace('p29_','').replace('_known','/').replace('knownfresh29_','fresh ')
        if r['tag'].startswith('knownfresh'):label+=' '+r['language']
        table+=f'|{label}|{r["known_letters"]}|{r.get("characters_correct","—")}|{r.get("names_correct","—")}|{"YES" if r["certified"] else "NO"}/{"YES" if r["success"] else "NO"}|{r["seconds"]:.1f}|\n'
    oracle='; '.join(f'{r["tag"].replace("p29_","")}: {r["oracle_LM"]:.1f}/{r["selected_LM"]:.1f}' for r in plants if 'oracle_LM' in r and not r['tag'].startswith(('knownfresh','fresh')))
    equiv_note=' '.join(f'{r["tag"]} has {1027-r["characters_correct"]} certified ciphertext-equivalent difference(s), with selected-minus-true LM {(-r["oracle_minus_selected_LM"]):.3f} nats.' for r in plants if r['success'] and r['characters_correct']<1027)
    nexttask='Build and validate a ciphertext-only prefix beam at p=29 with exact completion of partial names and moves, using the successful Finnish50% case as a positive control.'
    note=f'''# TCLADDER — step1283, lane1

{answer} {fresh_status} {recovery_status} No Eye input was read, hashed or fitted; **zero owner-gate or p83 credit**. Larger decks are untested by the failed ciphertext-only entry rule, not excluded.

{restart_note}

{table}
{equiv_note} Counts include supplied letters. Uncertified rows are **invalid projections**, not recovered text. Success requires≥1007/1027 correct and independent exact all-nine-message re-encryption under a legal key, certifying every residual difference as ciphertext-equivalent. Seconds are inclusive call/certificate-release times; native selection times remain in receipts.

Nulls: {len(nulls)} tested, {sum(r['certified'] for r in nulls)} legal decodes, **{validread} valid readable outputs**;{accepts}/{len(nulls)} projections pass frozen English A27v3. Per-null counts/features are in SUMMARY. Finnish v4 is `ready:false`; ENv3 on folded Finnish is **diagnostic only**, so no validated bilingual readable-null pass is claimed. Shuffle nulls scramble corpus letters before the same geometry; C0nd nulls use free no-double moves. Conditional known-prefix fresh checks supply the same fraction to nulls. The English rule also rejects the certified English plant, so readability power on this artificial source is unestablished.

The decoder anneals legal names/moves with four-gram scoring, physical glyph-location decoding, Hungarian proposals and reheating. Non-readers cost12 nats; projections never certify. Complete candidates take priority. Known-prefix calls include≤120s of the pinned1266 prefix smoother and exhaustive legal rounding within1200s. A27 readers: floor(pj/27), except3j at83. Law: advance+1, then identity/3-cycle/two swaps; identity letter0,729 no-double constraints, shared reset deck. Historical reduced-alphabet N7/N9/N11 tests are a separate branch.

Held-out bits/letter: **EN {lm[0]['heldout_bits_per_letter']:.6f}; FI {lm[1]['heldout_bits_per_letter']:.6f}**. Provider/title/visible PG–Runeberg aliases separate training, held-out and planted works. Plants use independent prose on the opening tree, public1279 S3 copy projection and two edits. Inputs expose ciphertext, readers, language and authorized prefixes only. No1279 dev answers were read. All six fresh outputs were sealed before grading; separation is procedural, not OS blinding.

True/selected LM log scores, higher better: {oracle}. Invalid outputs diagnose constraint/search failure, not model exclusion. A valid output below98% that beats the true LM is instead a model-ranking failure; per-case diagnoses and fresh scores are in SUMMARY.

Correctness:60/60 keys, **61,620 characters, zero mismatches**;12 native controls,6 rejected faults. Toy4-letter/7-card exhaustive comparison: **14,515,200 key/text pairs**,45 legal actions,7! names,4³ texts; zero discrepancies at0/1/2 known letters. Three exhaustive rounding/assignment maxima agree. Independent replay verifies source/key/input regeneration, physical certificates, projections, grades, pins, seals and reaped children.

Start **{START.isoformat()}**, pin `aeb471ade2932f11dfe26310195ba98d62f34aba`; report {elapsed:.1f} awake seconds under4h. At most2 single-thread workers; background QoS;1200s inclusive/call; all children timed/reaped; disk≥6GiB before each child. Bulk/temp/cache: generated/tq1283. No installs, game/accounts, external posting/contact, other-process intervention or settings changes. AGENTS/history preserved.

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-10|1283|Key annealing/LM + prefix smoother|L1249 **p=29**, A27, names unknown|{rung_status}|1200s inclusive;2 workers|

**p83 tracked number unchanged:** p83 untested; no full-size known-letter reduction. Primary receipts: {primary_path}/; BULK_MANIFEST.json has regeneration/hashes. Audit: `python -B scripts/tq1283_{variant}replay.py` after bulk restoration.

NEXT: {nexttask}
'''
    (ROOT/'notes/TCLADDER_20261110.md').write_text(note)
    folds=[];pending=ROOT/'notes/pending';ledger=(ROOT/'notes/IDEAS.md').read_text()
    if pending.exists():
        for p in sorted(pending.glob('*_IDEAS_ROWS.md')):
            rec=pin(p);body=p.read_text()
            # A pending file lived one directory deeper than IDEAS.md.
            def rebase_link(match):
                target=match[2]
                if not target.startswith('../'):return match[0]
                path,sep,anchor=target.partition('#');resolved=(p.parent/path).resolve()
                if not resolved.is_relative_to(ROOT):return match[0]
                return match[1]+os.path.relpath(resolved,ROOT/'notes')+(sep+anchor if sep else '')+match[3]
            body=re.sub(r'(\[[^\]\n]*\]\()([^\s)]+)(\))',rebase_link,body)
            marker=f'<!-- FOLDED1283 {rec["path"]} {rec["sha256"]} -->'
            if marker not in ledger:ledger+='\n\n'+marker+'\n'+body.rstrip()+'\n'
            p.unlink();folds.append(rec)
    priorfold=read(R/'LEDGER_FOLD.json')['rows'] if (R/'LEDGER_FOLD.json').exists() else []
    merged=priorfold+[f for f in folds if (f['path'],f['sha256']) not in {(p['path'],p['sha256']) for p in priorfold}]
    dump('LEDGER_FOLD',dict(rows=merged,relative_markdown_links_rebased=True))
    p29=[r for r in base if r['p']==29]
    desc='; '.join(f'{r["tag"]} {r.get("characters_correct","unavailable")}/1027 chars,{r.get("names_correct","unavailable")}/{r["p"]} names,{r["status"]}' for r in plants)
    daily=f'''<!-- BEGIN_DAILY_STEP1283 -->
## Daily summary — November 10, 2026, step1283

We tested nine practice messages with every letter and card name hidden, but neither language was recovered on the smallest deck of twenty-nine cards.
The program passed every small exhaustive check and all sixty tests with the correct key supplied, so the larger decks remain untested because the first recovery level failed.
The other lanes found a limit on a simple rule for repeated passages and stopped a naming helper when its required Finnish test could not finish.
Supplying half of each message recovered {k50} of two development texts and {sum(r['success'] for r in fresh)} of four fresh texts, while supplying three quarters recovered {k75} of two development texts; no real puzzle text was read or fitted.
The next task is to build a prefix search that keeps exact card constraints while proposing likely letters.
<!-- END_DAILY_STEP1283 -->

'''
    block=f'''\n\n<!-- BEGIN_TCLADDER1283 -->
### TCLADDER — step1283

|Tier|Hypothesis / expected observation|Test/control|Result / scope|
|---|---|---|---|
|1|Ciphertext and a letter model identify a legal narrow-law key/text on some A27 deck p≥29.|Frozen p29 EN/FI,1200s inclusive each, no known letters/names; shuffled EN and free-move FI nulls; conditional prefix/fresh rungs.|UNCLEAR for ciphertext-only frontier; {compact_status} {desc}. Caps are UNKNOWN for family exclusion; no Eye access, owner-gate or p83 tracked-number credit. [Report](TCLADDER_20261110.md).|
|1|Exact physical checks and source separation make the small-deck test interpretable.|60 keys/61620chars;12 native controls;14515200 toy key/text tuples;3 exhaustive rounding controls;public provider/title/linked-alias audit.|PASS;0 roundtrip/consistency mismatches. Heldout EN{lm[0]['heldout_bits_per_letter']:.6f}/FI{lm[1]['heldout_bits_per_letter']:.6f} bits/letter. FI v4 has no selected usable rule; ENv3 FI scoring diagnostic only. Nulls {validread}/{len(nulls)} valid/readable, {accepts}/{len(nulls)} projected ENv3 accepts.|

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-10|1283|Physical key annealing + four-gram LM; optional prefix soft proposal|L1249 **p=29**, A27, names unknown|{rung_status}|1200s inclusive/case;2 workers; p83 not tested|

The p83 tracked number is unchanged. Bigger decks and fresh four-case ciphertext-only testing fail the entry rule; this is not an exclusion or a readable-null calibration pass. {restart_note} Primary receipts: `{primary_path}/`.

NEXT: {nexttask}
<!-- END_TCLADDER1283 -->\n'''
    if '<!-- BEGIN_TCLADDER1283 -->' not in ledger:ledger+=block
    if '<!-- BEGIN_DAILY_STEP1283 -->' not in ledger:ledger=daily+ledger
    (ROOT/'notes/IDEAS.md').write_text(ledger)
    (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**No readable Eye text appeared.** TCLADDER ciphertext-only p29:0/2;50% supplied prefixes:{k50}/2;75%:{k75}/2. {fresh_status} {recovery_status} Larger decks were not eligible; the83-card tracked number is unchanged.

Primary results use the source-disjoint v2 restart; the initial source-overlap runs remain diagnostic only.

[Report](notes/TCLADDER_20261110.md) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-10|1273|Exact modular consensus; hand-off not reached|L1249 **p=83**, names unknown, k26 diagnostic|1,027 supplied; no lower rung established|120s inclusive/case; later 600s paths not eligible|
|2026-11-10|1283|Physical key annealing + letter LM|L1249 **p=29**, A27; card names unknown|{rung_status}; p83 not tested|1200s inclusive/case;≤2 numerical workers|

Folded handoffs: [TCFIX](notes/TCFIX_20261110.md) capped without a full suffix; [TCHYBRID](notes/TCHYBRID_20261110.md) was not tested after its Finnish prerequisite capped; [AFFINEREP](notes/AFFINEREP_20261110.md) proves selected literal-copy branches non-affine, while its subset-power pilot remains unresolved.

[TCSTALL](notes/TCSTALL_20261110.md) still stalls with every name supplied; [EDITDRIFT](notes/EDITDRIFT_20261111.md) and [EDITLINK](notes/EDITLINK_20261111.md) miss mandatory detector power; [TCPOOL](notes/TCPOOL_20261110.md) pool growth fails its development gate in the separate W(6) law.

NEXT: Build a constraint-guided hidden-letter prefix beam at29 cards, with exact deferred completion of names and moves, before a fresh ciphertext-only pilot.
''')
    path=ROOT/'data/research-map.json';data=read(path);node=next(n for n in data['nodes'] if n['id']=='tc-k0-unpowered-1234')
    if not any(e['path']=='notes/TCLADDER_20261110.md' for e in node['evidence']):
        node['evidence'].append(dict(label='TCLADDER1283 frozen A27 p29 ciphertext-only and known-prefix rungs',path='notes/TCLADDER_20261110.md'))
        node['observed']+=' Step1283 L1249/A27 p29: '+compact_status+' Larger p not eligible; p83 tracked number unchanged.'
        node['limits']+=' Step1283 counts on CAPPED rows are invalid projected text/key diagnostics, not recoveries. English A27v3 on FI is unvalidated; requested FIv4 ready:false. No owner-gate credit or Eye read/hash/fit.'
        node['next']=nexttask
        node['title']='TC/K0 recovery: ciphertext-only p29 fails; supplied-prefix frontier measured'
        node['description']=node['title']
        node['entryCondition']+=' Separate step1283 A27/L1249 p29 branch: all names hidden, ciphertext-only then50/75% known prefixes; independent-prose P source plus public S3 copy geometry.'
    if any('1281' in f['path'] for f in folds) and not any(e['path']=='notes/TCFIX_20261110.md' for e in node['evidence']):
        node['evidence'].append(dict(label='TCFIX1281 witnessed-row suffix completion caps; partial-text branch closed',path='notes/TCFIX_20261110.md'))
        node['observed']+=' Step1281 TCFIX keeps1522 witnessed rows,0 releases,196 SAT calls,0 full suffixes at900s; later rungs not run.'
    deck=next(n for n in data['nodes'] if n['id']=='deck-shuffles')
    if not any(e['path']=='notes/TCLADDER_20261110.md' for e in deck['evidence']):
        deck['evidence'].append(dict(label='Step1283 A27 small-deck ciphertext-only and supplied-prefix ladder',path='notes/TCLADDER_20261110.md'))
        deck['observed']+=' Step1283 separate L1249/A27 p29 ladder: '+compact_status+' Invalid projections are not recovered text; no p83 credit.'
        deck['limits']+=' Step1283 failure is bounded search failure on small synthetic decks, not exclusion of larger decks or the family. FIv4 has no usable frozen threshold.'
        deck['next']=nexttask+' Keep the full83 names-unknown line and the closed TCFIX witnessed-row continuation paused.'
    if any('1281' in f['path'] for f in folds) and not any(e['path']=='notes/TCFIX_20261110.md' for e in deck['evidence']):
        deck['evidence'].append(dict(label='Step1281 TCFIX closes the proposed conditional FI witnessed-row continuation as capped',path='notes/TCFIX_20261110.md'))
        deck['observed']+=' Step1281 TCFIX continuation caps with1522 witnessed rows,196 SAT calls,0 complete suffixes; that partial-text route is closed, not NEXT.'
    if any('1284' in f['path'] for f in folds):
        for target in (node,deck):
            if not any(e['path']=='notes/TCHYBRID_20261110.md' for e in target['evidence']):
                target['evidence'].append(dict(label='Step1284 true62-name prerequisite1/2; hybrid/development/fresh not run',path='notes/TCHYBRID_20261110.md'))
                target['observed']+=' Step1284 TCHYBRID full-size p83 whole-text true62-name prerequisite1/2: EN SAT276.581s;FI CAPPED587.441s,depth12/20,15 retractions. Five known-key controls/5135chars pass; hybrid/dev/fresh/null not run, zero recovery-gate credit.'
    if any('1285' in f['path'] for f in folds):
        for target in (node,deck):
            if not any(e['path']=='notes/TCSTALL_20261110.md' for e in target['evidence']):
                target['evidence'].append(dict(label='Step1285 all83-name FI control also stalls;0/10 depth20 diagnostics',path='notes/TCSTALL_20261110.md'))
                target['observed']+=' Step1285 TCSTALL: names62 EN1/1,FI0/1; all83 FI0/1. Ten diagnostic variants0/10 depth20 completions/certificates; unused six FI moves prove>=2^120.854 equivalent keys. Partial-key duplication rate unmeasured; names-unknown/dev/fresh/null not run. Replays5 full certificates/74 prefixes/3960chars; all17 children reaped.'
    if any('1286' in f['path'] for f in folds):
        detector=next(n for n in data['nodes'] if n['id']=='isomorph-selection-matched')
        if not any(e['path']=='notes/EDITDRIFT_20261111.md' for e in detector['evidence']):
            detector['evidence'].append(dict(label='Step1286 short-edit detector loses oracle separation; mandatory power fails',path='notes/EDITDRIFT_20261111.md'))
            detector['observed']+=' Step1286 EDITDRIFT: algebra200/200;80 bilingual pilot plants and400 C0nd references; strict wins EN0/10 FI0/10, only1/10 and3/10 L1249 packets have12 primary cards. S3 direct agreement7/12,U10/27; all940/all6216 branch endpoints descriptive;480 exact repairs,0 caps.'
            detector['limits']+=' Step1286 mandatory detector power fails: no width ceiling, free-move rejection, authenticated copies, named letters or Eye recovery permission. Keep fact48 closure-enriched2/3 separate from its zero primary cards; largest tested unrejected W(s) remainsW16.'
            detector['next']='Build and power-test a repeat detector linking runs across one or two aligned edits on fresh synthetic plants.'
    if any('1287' in f['path'] for f in folds):
        detector=next(n for n in data['nodes'] if n['id']=='isomorph-selection-matched')
        if not any(e['path']=='notes/EDITLINK_20261111.md' for e in detector['evidence']):
            detector['evidence'].append(dict(label='Step1287 edit-link finite checks pass; fresh bilingual power fails',path='notes/EDITLINK_20261111.md'))
            detector['observed']+=' Step1287 EDITLINK:24 tiny enumerations/50 known-key split witnesses pass;80 fresh law plants/400 C0nd references yield EN7/10,FI5/10 strict count wins versus95th-percentile1, below8/10 in each. Old-dev recall11/18,12/18; S3 target12 and U27 sample cards remain unpowered.'
            detector['limits']+=' Step1287 mandatory stop leaves the Eye measurement unrun and optional extension empty; no extra width rejection or readable Eye text.'
            detector['next']='Keep EDITLINK target comparisons parked until a materially changed detector passes both-language count and minimum-sample power on fresh synthetic plants.'
    if any('1288' in f['path'] for f in folds):
        for target in (node,deck):
            if not any(e['path']=='notes/TCPOOL_20261110.md' for e in target['evidence']):
                target['evidence'].append(dict(label='Step1288 separate W(6) support-pool growth1/4; fresh W6/W8 not run',path='notes/TCPOOL_20261110.md'))
                target['observed']+=' Step1288 TCPOOL, separate W(6) law with whole1027-character text and all83 names supplied: true-support supersets+16 certify4/4,+32 1/4,+64 0/4,full0/4; contradiction growth1/4. Stage0 known-key3/3, finite set/superset/fault checks pass. Fresh W6/W8 each0/0 after development failure; no width>=6 fresh pass, no owner-gate or Eye credit.'
    if any('1282' in f['path'] for f in folds):
        affine=next(n for n in data['nodes'] if n['id']=='idea-marathon-five-passage-groupoid')
        if not any(e['path']=='notes/AFFINEREP_20261110.md' for e in affine['evidence']):
            affine['evidence'].append(dict(label='Step1282 selected repaired S3/U branches jointly non-affine; subset power unresolved',path='notes/AFFINEREP_20261110.md'))
            affine['observed']+=' Step1282 AFFINEREP: both full selected repaired branches non-affine under every naming. S3 deletion-minimal fixed-map core runs6/7;U run38. Conditional on literal full-branch copies and transitive G, G contains A83. Run bounds4–17/26 and4–30/44;window bounds2–10/18 and1–15/29 remain capped. All1530 exhaustive naming checks agree; AFF oracle20/20 SAT; only1/60 matched-pilot maxima exact, so power unresolved and no powered Eye comparison.'
            affine['limits']+=' Step1282 map-core minimality is not source-window minimality; closure-enriched maps depend on the full selected branch. No copies authenticated. G contains A83, not necessarily equals A83 without further parity assumptions. Conditional representation obstruction identifies no cipher key or readable text; capped maxima are not exact statistics.'
            affine['next']='Check all940 repaired S3 branches and trace every affine obstruction to source-equality provenance before introducing guarded solver clauses.'
            affine['title']='Selected repaired copy branches are non-affine; subset power remains unresolved'
    write(path,data)
    # Inventory only this task-owned ignored tree, after its answer seals.
    bulkroot=G.parent if variant else G
    bulk=[pin(p) for p in sorted(bulkroot.rglob('*')) if p.is_file()]
    dump('BULK_MANIFEST',dict(files=bulk,total_bytes=sum(p['bytes'] for p in bulk),dependencies='Python3.12,numpy,scipy;clang++ C++17; public HTTPS sources; no new install',restore_primary=['python -B scripts/tq1283_restore.py # public bodies plus exact inputs/answers; verifies captured SHA256s',f'python -B scripts/tq1283_{variant}model.py # deterministic frozen LM tables',f'python -B scripts/tq1283_{variant}replay.py # requires original fitted outputs from the ignored bulk inventory'],regenerate=[f'python -B scripts/tq1283_{variant}sources.py # live reservation may choose different books; exact restoration uses the helper above',f'python -B scripts/tq1283_{variant}model.py',f'TMPDIR="{G}/tmp" CLANG_MODULE_CACHE_PATH="{G}/cache/clang" clang++ -O3 -std=c++17 -fno-fast-math scripts/tq1283_search.cpp -o {G}/search','python -B scripts/tq1283_readability.py',f'python -B scripts/tq1283_{variant}checks.py',f'python -B scripts/tq1283_{variant}run.py freeze # historical start fixed; do not overwrite old receipts',f'python -B scripts/tq1283_{variant}run.py',f'python -B scripts/tq1283_{variant}known_fresh.py',f'python -B scripts/tq1283_{variant}replay.py'],seeds='Primary PROTOCOL stage1/stage2/stage3 and INPUTS.jsonl; known-letter rungs reuse dev ciphertexts; original source-overlap diagnostics retained separately.',time_limit='Historical start is fixed. Fresh-fit reproduction requires a separate checkout/new owned task start, preserving these receipts. Timed heuristic outputs may vary; original seals remain immutable. Public body changes fail the restoration hash check explicitly.'))
    clock('stage4_report_and_ledger_after',pending_folded=len(folds))
    for cmd in ([PY,'scripts/build_research_map.py'],['node','tests/test_research_map.cjs']):subprocess.run(cmd,check=True)
    stages['stage4']='COMPLETE; note/ledger/map checks; artifact budget checked at final staging';dump('STAGES',stages)
    dump('CLOSE',dict(utc=utc(),charged_awake_seconds=clock('close'),children_reaped=True,AGENTS_unchanged=subprocess.check_output(['git','diff','aeb471ade2932f11dfe26310195ba98d62f34aba','--','AGENTS.md'],text=True)=='',practice_recovery_successes=len(knownpassed),largest_p_ciphertext_only=largest,owner_gate_credit=0,next=nexttask))
    if variant:
        write(R.parent/'PRIMARY.json',dict(primary=str(R.relative_to(ROOT)),summary=pin(R/'SUMMARY.json'),protocol=pin(R/'PROTOCOL.json'),source_correction=pin(R.parent/'SOURCE_RESTART.json'),legacy='Original root receipts are source-overlap diagnostics only; primary measurements and fresh checks are v2.',owner_gate_credit=0))
if __name__=='__main__':finish()
