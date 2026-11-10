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
    largest=max((r['p'] for r in passed),default=None)
    if largest:answer=f'Largest development deck cracked from ciphertext alone: **p={largest}**.'
    elif knownpassed:answer=f'No ciphertext-only deck passed. At p=29, the lowest passing supplied-prefix rung was **{min(r["known_letters"] for r in knownpassed)}/1027 letters**.'
    else:answer='**No ciphertext-only frontier was established: p=29 failed both languages, and neither the 50% nor 75% supplied-prefix rung produced a complete legal decode.**'
    validread=sum(r.get('readable_valid_output',False) for r in nulls)
    accepts=sum(r.get('EN_readability_v3',{}).get('accepted_v3',False) for r in nulls)
    lm=read(R/'LM.json')['models'];elapsed=clock('report_clock')
    table='|Case / p|Letters supplied|Characters correct /1027|Names correct|Reader hits /1027|Certificate|Seconds|\n|---|---:|---:|---:|---:|---|---:|\n'
    for r in plants:
        table+=f'|{r["tag"]} /{r["p"]}|{r["known_letters"]}|{r.get("characters_correct","—")}|{r.get("names_correct","—")}/{r["p"]}|{r.get("reader_hits","—")}|{"YES" if r["certified"] else "CAPPED"}|{r["seconds"]:.2f}|\n'
    oracle='; '.join(f'{r["tag"]}: {r["oracle_LM"]:.1f}/{r["selected_LM"]:.1f}' for r in plants if 'oracle_LM' in r)
    nexttask='Build a constraint-guided hidden-letter prefix beam at p=29, with exact deferred completion of card names and moves, and validate it against finite toy puzzles before a fresh ciphertext-only pilot.'
    note=f'''# TCLADDER — step1283, lane1

{answer} No new readable text was recovered; no Eye input was read, hashed or fitted. These are finite search failures, **UNKNOWN for family exclusion**, with zero owner-gate credit.

{table}
Character totals at the known-letter rungs include the supplied letters. Name/character counts on CAPPED rows describe the selected **invalid projection**, not recovered text or a legal decode. The success rule requires at least1007/1027 correct plus a legal key independently re-encrypting all nine messages, certifying any residual differences as ciphertext-equivalent.

Nulls: {len(nulls)} tested, {sum(r['certified'] for r in nulls)} complete legal decodes, {validread} valid readable outputs; {accepts}/{len(nulls)} projected outputs pass the unchanged English A27v3 rule. Per-null characters/names and full feature values are in SUMMARY. Requested Finnish v4 is explicitly `ready:false` and selected no deployable threshold; English A27v3 on folded Finnish is **diagnostic only**. Thus no validated bilingual readable-null or owner-gate pass is claimed. Larger p and the fresh four-case check are {stages.get('stage2')}; {stages.get('stage3')}. Their stop rule failed; they were not silently counted as completed failures.

The new decoder searches legal reset decks, names and fixed letter actions, physically locates each ciphertext glyph, and scores the resulting letters with an interpolated four-gram model. At a non-reader position it proposes a continuation letter and charges12 nats; this is explicitly a projection. Proposals swap names or conjugate/resample legal sparse moves; conditional Hungarian name proposals and fixed-temperature reheating are heuristic. Complete legal candidates, if any, take priority over projections. The optional known-prefix smoother uses only supplied letters/observations, then exhaustively rounds to a legal move per letter; it has at most120s inside the same1200s call. All alphabet27 readers remain distinct; readers are floor(pa/27), with the pinned3a bank at83. Each law is +1 followed by identity, one3-cycle or two disjoint swaps, identity letter0, and all729 no-double constraints. Decks reset between messages. This is a new A27/L1249 ladder, distinct from historical reduced-alphabet N7/N9/N11 experiments.

Training, held-out and plant works are distinct by exact provider ID, normalized whole title and visible linked PG/Runeberg aliases, audited at the recorded origin revision. Held-out bits/letter: **EN {lm[0]['heldout_bits_per_letter']:.6f}; FI {lm[1]['heldout_bits_per_letter']:.6f}**. Plants use independent public prose suffixes on the exact opening tree, then the public1279 S3 copy projection and two edits; this is artificial copied prose. Solver packets expose ciphertext, fixed reader positions, language and only the explicitly authorized prefix letters. No sealed1279 dev answers are read. Outputs are hash-sealed before each batch's answers are opened; separation is procedural, not OS blinding.

Post-seal true-key/selected-text LM log scores (higher is better): {oracle}. Invalid projections cannot demonstrate a language-model ranking failure; the recorded physical and penalized-oracle gaps diagnose search/constraint failure where the true objective is higher. No alternative complete text is certified.

Correctness:60/60 keys, **61,620 characters, zero mismatches**, twelve native supplied-key controls, six wrong-reset faults rejected; reduced4-letter/7-card one-variable-action check exhausts **14,515,200 key/text pairs**, all45 legal values, all7! names and all4³ texts, with zero consistency discrepancies at0/1/2 known letters. Three independent exhaustive soft-rounding/name-assignment maxima agree. Independent replay regenerates every input from public sources/seeds, physically re-encrypts plants, replays every selected projection and count, and checks seals, frozen code and reaped children.

Start **{START.isoformat()}**, pin `aeb471ade2932f11dfe26310195ba98d62f34aba`; report checkpoint {elapsed:.1f} conservatively charged awake seconds under four hours. At most two single-thread numerical workers, own background QoS, each call1200s inclusive, all children timed/reaped, disk checked>=6GiB before each solver child. Sandbox denies changing nice; background QoS succeeds. All bulk/temp/cache writes stay under ignored generated/tq1283; no installs, game/account access, external post/contact, other-process intervention or settings change. AGENTS and historical receipts stay unchanged.

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-10|1283|Physical key annealing + letter LM; optional prefix smoother|L1249, **p=29**, A27, names unknown|No passing rung established;0/511/766 tested|1200s inclusive/case;≤2 numerical workers|

**Tracked p=83 number unchanged / UNESTABLISHED:** p=83 is not tested and small-deck results supply no full-size known-letter reduction. Compact receipts: results/tcladder_1283_20261110/. Regeneration instructions and ignored-file hashes: BULK_MANIFEST.json; audit with `python -B scripts/tq1283_replay.py` after restoring bulk.

NEXT: {nexttask}
'''
    (ROOT/'notes/TCLADDER_20261110.md').write_text(note)
    folds=[];pending=ROOT/'notes/pending';ledger=(ROOT/'notes/IDEAS.md').read_text()
    if pending.exists():
        for p in sorted(pending.glob('*_IDEAS_ROWS.md')):
            rec=pin(p);body=p.read_text()
            # A pending file lived one directory deeper than IDEAS.md.
            body=re.sub(r'\]\(\.\./([^/)]+\.md)([#)][^\n]*)',r'](\1\2',body)
            marker=f'<!-- FOLDED1283 {rec["path"]} {rec["sha256"]} -->'
            if marker not in ledger:ledger+='\n\n'+marker+'\n'+body.rstrip()+'\n'
            p.unlink();folds.append(rec)
    dump('LEDGER_FOLD',dict(rows=folds,only_relative_note_links_adjusted=True))
    p29=[r for r in base if r['p']==29]
    desc='; '.join(f'{r["tag"]} {r.get("characters_correct","unavailable")}/1027 chars,{r.get("names_correct","unavailable")}/{r["p"]} names,{r["status"]}' for r in plants)
    daily=f'''<!-- BEGIN_DAILY_STEP1283 -->
## Daily summary — November 10, 2026, step1283

We built a program to solve practice messages made with a deck of cards while every letter and card name was hidden.
It passed the small exhaustive checks and all sixty tests where the correct key was supplied.
Neither language produced a complete solution at twenty-nine cards, and supplying half or three quarters of each message also left the searches unfinished.
The comparison messages produced no valid readable text, and no real Eye message was read or fitted.
The next task is to build a prefix search that keeps exact card constraints while proposing likely letters.
<!-- END_DAILY_STEP1283 -->

'''
    block=f'''\n\n<!-- BEGIN_TCLADDER1283 -->
### TCLADDER — step1283

|Tier|Hypothesis / expected observation|Test/control|Result / scope|
|---|---|---|---|
|1|Ciphertext and a letter model identify a legal narrow-law key/text on some A27 deck p≥29.|Frozen p29 EN/FI,1200s inclusive each, no known letters/names; shuffled EN and free-move FI nulls.|UNCLEAR / no passing frontier: {desc}. Caps are UNKNOWN for family exclusion; no Eye access, readable recovered text, owner-gate or p83 tracked-number credit. [Report](TCLADDER_20261110.md).|
|1|Exact physical checks and source separation make the small-deck test interpretable.|60 keys/61620chars;12 native controls;14515200 toy key/text tuples;3 exhaustive rounding controls;public provider/title/linked-alias audit.|PASS;0 roundtrip/consistency mismatches. Heldout EN{lm[0]['heldout_bits_per_letter']:.6f}/FI{lm[1]['heldout_bits_per_letter']:.6f} bits/letter. FI v4 has no selected usable rule; ENv3 FI scoring diagnostic only. Nulls {validread}/{len(nulls)} valid/readable, {accepts}/{len(nulls)} projected ENv3 accepts.|

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-10|1283|Physical key annealing + four-gram LM; optional prefix soft proposal|L1249 **p=29**, A27, names unknown|UNESTABLISHED;0/511/766 supplied tested|1200s inclusive/case;2 workers; p83 not tested|

The p83 tracked number is unchanged. Bigger decks and fresh four-case ciphertext-only testing fail the entry rule; this is not an exclusion or a readable-null calibration pass.

NEXT: {nexttask}
<!-- END_TCLADDER1283 -->\n'''
    if '<!-- BEGIN_TCLADDER1283 -->' not in ledger:ledger+=block
    if '<!-- BEGIN_DAILY_STEP1283 -->' not in ledger:ledger=daily+ledger
    (ROOT/'notes/IDEAS.md').write_text(ledger)
    (ROOT/'README.md').write_text('''# Noita Eye Messages

**No new readable text was recovered.** TCLADDER solved neither ciphertext-only practice puzzle at29 cards; neither the50% nor75% supplied-prefix rung returned a full legal decode. Larger decks and the fresh four-case test were not eligible. The83-card tracked number is unchanged.

[Report](notes/TCLADDER_20261110.md) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-10|1283|Physical key annealing + letter LM|L1249 **p=29**, A27; card names unknown|No passing rung;0/511/766 supplied tested; p83 not tested|1200s inclusive/case;≤2 numerical workers|

Lane2's TCFIX witnessed-row completion also capped without a complete suffix; its handoff is folded into the ledger with no passing known-letter rung or recovery credit.

NEXT: Build a constraint-guided hidden-letter prefix beam at29 cards, with exact deferred completion of names and moves, before a fresh ciphertext-only pilot.
''')
    path=ROOT/'data/research-map.json';data=read(path);node=next(n for n in data['nodes'] if n['id']=='tc-k0-unpowered-1234')
    if not any(e['path']=='notes/TCLADDER_20261110.md' for e in node['evidence']):
        node['evidence'].append(dict(label='TCLADDER1283 frozen A27 p29 ciphertext-only and known-prefix rungs',path='notes/TCLADDER_20261110.md'))
        node['observed']+=' Step1283 L1249/A27 p29 ciphertext-only0/2;50%0/2;75%0/2 complete legal decodes. '+desc+'. Larger p/fresh check not eligible; p83 tracked number unchanged.'
        node['limits']+=' Step1283 counts on CAPPED rows are invalid projected text/key diagnostics, not recoveries. English A27v3 on FI is unvalidated; requested FIv4 ready:false. No owner-gate credit or Eye read/hash/fit.'
        node['next']=nexttask
        node['title']='TC/K0 recovery: ciphertext-only p29 and supplied-prefix rungs remain unpowered'
        node['description']=node['title']
        node['entryCondition']+=' Separate step1283 A27/L1249 p29 branch: all names hidden, ciphertext-only then50/75% known prefixes; independent-prose P source plus public S3 copy geometry.'
    if any('1281' in f['path'] for f in folds) and not any(e['path']=='notes/TCFIX_20261110.md' for e in node['evidence']):
        node['evidence'].append(dict(label='TCFIX1281 witnessed-row suffix completion caps; partial-text branch closed',path='notes/TCFIX_20261110.md'))
        node['observed']+=' Step1281 TCFIX keeps1522 witnessed rows,0 releases,196 SAT calls,0 full suffixes at900s; later rungs not run.'
    deck=next(n for n in data['nodes'] if n['id']=='deck-shuffles')
    if not any(e['path']=='notes/TCLADDER_20261110.md' for e in deck['evidence']):
        deck['evidence'].append(dict(label='Step1283 A27 small-deck ciphertext-only and supplied-prefix ladder',path='notes/TCLADDER_20261110.md'))
        deck['observed']+=' Step1283, separate L1249/A27 p29 ciphertext-only ladder:0/2 full decodes,50%0/2,75%0/2; larger decks/fresh check not eligible. Invalid projections are not recovered text; no p83 credit.'
        deck['limits']+=' Step1283 failure is bounded search failure on small synthetic decks, not exclusion of larger decks or the family. FIv4 has no usable frozen threshold.'
        deck['next']=nexttask+' Keep the full83 names-unknown line and the closed TCFIX witnessed-row continuation paused.'
    if any('1281' in f['path'] for f in folds) and not any(e['path']=='notes/TCFIX_20261110.md' for e in deck['evidence']):
        deck['evidence'].append(dict(label='Step1281 TCFIX closes the proposed conditional FI witnessed-row continuation as capped',path='notes/TCFIX_20261110.md'))
        deck['observed']+=' Step1281 TCFIX continuation caps with1522 witnessed rows,196 SAT calls,0 complete suffixes; that partial-text route is closed, not NEXT.'
    write(path,data)
    # Inventory only this task-owned ignored tree, after its answer seals.
    bulk=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    dump('BULK_MANIFEST',dict(files=bulk,total_bytes=sum(p['bytes'] for p in bulk),dependencies='Python3.12,numpy,scipy;clang++ C++17; public HTTPS sources; no new install',regenerate=['python -B scripts/tq1283_sources.py # live reservation may choose different books; use SOURCES pinned captures for exact restoration','python -B scripts/tq1283_model.py','TMPDIR="$PWD/generated/tq1283/tmp" CLANG_MODULE_CACHE_PATH="$PWD/generated/tq1283/cache/clang" clang++ -O3 -std=c++17 -fno-fast-math scripts/tq1283_search.cpp -o generated/tq1283/search','python -B scripts/tq1283_readability.py','python -B scripts/tq1283_checks.py','python -B scripts/tq1283_run.py freeze # historical execution uses its recorded start and commits; do not overwrite old receipts','python -B scripts/tq1283_run.py','python -B scripts/tq1283_replay.py'],seeds='PROTOCOL stage1/stage2/stage3 and INPUTS.jsonl; known-letter rungs reuse the same sealed dev ciphertexts',time_limit='Historical start is fixed. Reproduction requires a separate checkout/new owned task start, preserving these receipts. Timed heuristic outputs may vary; original seals remain immutable.'))
    clock('stage4_report_and_ledger_after',pending_folded=len(folds))
    for cmd in ([PY,'scripts/build_research_map.py'],['node','tests/test_research_map.cjs']):subprocess.run(cmd,check=True)
    dump('CLOSE',dict(utc=utc(),charged_awake_seconds=clock('close'),children_reaped=True,AGENTS_unchanged=subprocess.check_output(['git','diff','aeb471ade2932f11dfe26310195ba98d62f34aba','--','AGENTS.md'],text=True)=='',readable_recovered_text=False,largest_p_ciphertext_only=largest,owner_gate_credit=0,next=nexttask))
if __name__=='__main__':finish()
