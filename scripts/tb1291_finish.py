"""Close the owner-mandated Stage0 stop, preserving all historical evidence."""
from tb1291_run import *

NEXT = 'Carry exact action domains for letter14 instead of branching over68,356 whole moves, then repeat the same Finnish50% positive control before any ladder.'

def finish():
    clock('stage0_closeout_before');stage=read(R/'STAGE0.json');assert stage['status']=='FAIL'
    row=read(R/'POSITIVE.json');out=read(G/'outputs/p29_fi_known50.json');replay=read(R/'REPLAY.json');assert replay['status']=='PASS'
    call_seconds=row['seconds'] if row['seconds'] is not None else read(R/'SEAL_positive.json')['child']['seconds']
    readable=row['readable_complete_output']
    readable_sentence='Readable Finnish practice text appeared, although the stricter exact1027 positive control failed.' if readable else 'No complete readable text appeared.'
    if not row['certified']:
        diagnosis='The planted legal key witnesses feasibility; the beam did not return a complete legal decode, so this is search failure rather than a ranking test.'
    elif row['selected_LM']>row['true_LM']:
        diagnosis='The legal selected alternative beats the planted full-text LM; the strict exact-control failure is a ranking ambiguity on this case.'
    else:
        diagnosis='A legal selected alternative scores below the planted full text; the exact-control failure is a search failure.'
    passes=out.get('passes',[])
    progress=[]
    for pp in sorted((G/'outputs').glob('*.progress.json')):
        progress.append(dict(path=str(pp.relative_to(ROOT)),**read(pp)))
    by_width={int(re.search(r'\.w(\d+)\.',p['path'])[1]):p for p in progress}
    branches=sum(max(p.get('branches',0),by_width.get(p['width'],{}).get('branches',0)) for p in passes)
    rejects=sum(max(p.get('rejected',0),by_width.get(p['width'],{}).get('rejected',0)) for p in passes)
    observed_only=any('branches' not in p for p in passes)
    dump('PROGRESS_CHECKPOINTS',dict(rows=progress,branch_count_is_lower_bound=observed_only))
    count_prefix='at least ' if observed_only else ''
    selected='none' if row['selected_LM'] is None else f"{row['selected_LM']:.1f} (incomplete prefix)"
    key_state='legal' if row['legal_key'] else 'none returned' if 'key' not in out else 'illegal'
    score_explanation='No selected text or prefix was returned, so there is no true-versus-selected ranking comparison.' if row['selected_LM'] is None else f"The true text on the same emitted prefix scores {row['true_matched_prefix_LM']:.1f}; partial and full scores cannot form a ranking test."
    folded=[];ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text()
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        blob=p.read_bytes();sha=hashlib.sha256(blob).hexdigest();relative=str(p.relative_to(ROOT));mark=f'<!-- FOLDED1291 {relative} {sha} -->'
        if mark not in text:text+='\n\n'+mark+'\n'+blob.decode().strip()+'\n'
        folded.append(dict(path=relative,sha256=sha,bytes=len(blob)));p.unlink()
    dump('LEDGER_FOLD',dict(rows=folded,count=len(folded)))
    daily=("<!-- BEGIN_DAILY_STEP1291 -->\n## Daily summary — November 11, 2026, step1291\n\n"
           "We built a search that keeps legal card moves and exact card-name constraints while reading practice messages from the beginning.\n"
           "It matched every possible answer in three small tests and passed six complete-key checks covering 6,162 letters.\n"
           "The required Finnish test with half the letters supplied did not recover the whole message, so the task's stop rule prevented the development ladder and fresh tests.\n"
           f"A complete readable practice message {'appeared' if readable else 'did not appear'}, and the real puzzle and the eighty-three-card recovery result remain untouched.\n"
           "The next task is to keep ambiguous card moves open longer before repeating this same Finnish check.\n<!-- END_DAILY_STEP1291 -->\n\n")
    block=f'''\n\n<!-- BEGIN_TCBEAM1291 -->
### TCBEAM — step1291

|Tier|Hypothesis / expected observation|Test / control|Result / numerical line|
|---|---|---|---|
|1|Exact legal-prefix beam lowers the supplied-text requirement for L1249/A27 practice puzzles at p29.|Unchanged1283 LM/readers/law/geometry; unlimited toy at0/1/2 known;6 full-key controls; required FI50 exact1027 positive control; stop on failure.|UNCLEAR — prerequisite failed. Toy legal sets83520/20880/5400 exactly match all14515200 enumerated key/text tuples;6/6 controls,6162chars. FI50 {row['characters_correct']}/1027 correct across {row['covered_characters']} emitted characters; full certificate {int(row['certified'])}/1; {count_prefix}{branches:,} branches, {count_prefix}{rejects:,} exact rejects; {call_seconds:.3f}s inclusive. EN dev0/0, fresh0/0, null0/0. Full true LM {row['true_LM']:.1f}; selected {selected}. No Eye access, owner-gate credit or family exclusion. [Report](TCBEAM_20261111.md).|

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-11|1291|Exact-prefix beam; widths2048/8192/32768, diversity64|L1249 **p=29 proxy**, A27, names unknown|No passing beam rung; FI511-letter positive fails; EN50/25/10/0 and FI25/10/0 not run under mandatory stop|1200s inclusive positive; planned1200/1800s ladder; at most2 numerical workers|

Historical1283 results remain: p29 dev50% ENfail/FIpass, dev75% bothpass, fresh50%2/4. **p83 tracked number unchanged**; the two supplied-key p41 round trips are correctness controls, not Stage3 recovery. Nulls untested, not passed; fresh0/0, not0/4. {readable_sentence}

NEXT: {NEXT}
<!-- END_TCBEAM1291 -->
'''
    assert '<!-- BEGIN_TCBEAM1291 -->' not in text
    ledger.write_text(daily+text+block)
    rungrows='''|Language|50% /511 known|25% /253 known|10% /98 known|0 known|
|---|---|---|---|---|
|EN|Not run|Not run|Not run|Not run|
|FI|Required control failed|Not run|Not run|Not run|'''
    note=f'''# TCBEAM — step1291, lane1

**The exact-prefix beam does not clear its required Finnish50% positive control.** No lower known-letter rung is established. The owner-directed stop rule ends the experiment at Stage0; EN development, fresh plants, matched nulls and optional p41 recovery are **not run**, not failed. {readable_sentence} Synthetic only: no Eye read, hash or fit; zero owner-gate credit; **p83 unchanged**.

{rungrows}

The FI control supplies 511/1027 letters. It returns **{row['characters_correct']}/1027 correct**, covering {row['covered_characters']} emitted characters, names **{row['names_correct'] if row['names_correct'] is not None else 'none'}/29**, candidate key **{key_state}**, all-nine exact re-encryption **{row['certified']}**, in **{call_seconds:.3f}s** inclusive. Full true LM **{row['true_LM']:.1f} nats**; selected score **{selected}**. {score_explanation} {diagnosis} No passing rung is established; the English ladder was barred by Stage 0, not measured.

Primary results use **v2** after correcting an undersized move index: letter14 has68,356 legal choices, exceeding a signed16-bit index. All-domain index checks, toy sets and full-key checks were repeated before the new positive control. The original bounded run is preserved as uncredited implementation preflight; its stop signal was sandbox-denied, so its own timeout/reap completed. Model, scoring and beam policy did not change.

The unchanged1283 four-gram float64 tables were rebuilt bitwise from their pinned public works; EN/FI dev plants were regenerated to their original input and answer hashes. Original source/model/geometry pins match. No prior fitted1283 output was used. Law: reset shared deck, emitD(r_a), advance+1 and identity/3-cycle/two swaps, letter0 identity, all729 no-double constraints, readers floor(29a/27). Same public S3 copy geometry and nine lengths, totaling1027.

Each beam node holds exact physical decks, an injective partial reset naming, and a complete legal action chosen when its letter is first used; unused actions retain their full legal domain. Exact replay of supplied prefixes forces further names, including singleton bijection completion. Every retained prefix therefore has a legal key completion for its emitted observations. Groups with identical ciphertext prefixes advance together, by position. Primary ranking is the unchanged1283 LM; the unchanged known-prefix smoother only orders LM ties in key space. Recent-three-letter suffix diversity cap64 applies at unknown events. Frozen widening widths2048,8192,32768 share1200s; a capped earlier width can consume the call. Committing an entire move on first use leaves substantial unobserved branching; finite beam pruning can lose a true path.

Checks pass: **14,515,200** toy key/text pairs (four letters, seven cards, one variable action); full legal solution sets **83,520 /20,880 /5,400** at 0/1/2 supplied letters, exactly equal to independent permutation enumeration. Six known-key round trips independently replay **6,162 characters**, with six wrong-glyph certificates rejected. Two p41 cases are supplied-key checks only. Positive search: **{count_prefix}{branches:,} branches /{count_prefix}{rejects:,} exact rejects**. Only width 2048 ran; 8192/32768 were not reached. Twenty groups completed through position 7; the next group reads letter 14 at position 8, with 68,356 move choices. The native timeout killed and reaped the child before a candidate dump. Independent push replay, seals, grades, pins and all child reaps pass.

Fresh: **0/0**; nulls: **0/0**, no readable-null or false-positive claim. Historical1283 dev50% EN691/FI1027, dev75% both1027, fresh50%2/4 remain separate. The frozen bilingual readability limitation remains; no new readability threshold was selected.

Start **2026-11-11T01:24:14+00:00**, hard12600s awake cap, UTC checkpoints and final charge inCLOSE.json. At most2 single-thread numerical workers; background QoS; every solver child timed/reaped; disk≥6GiB before launch. Bulk/cache/temp:generated/tb1291; compact primary receipts:{R.relative_to(ROOT)}. No installs, accounts, external posts/contact, game access, other-process intervention, settings changes or writes in other lanes. Historical receipts andAGENTS preserved.

|Date|Step|Solver / law|Known letters needed|Budget|
|---|---|---|---|---|
|2026-11-11|1291|Exact-prefix beam / L1249 **p29 proxy**, A27, names unknown|None established; FI511-letter control fails, EN untested|1200s inclusive, widths2048/8192/32768; at most2 workers|

NEXT: {NEXT}
'''
    (ROOT/'notes/TCBEAM_20261111.md').write_text(note)
    # Update the existing recovery nodes, with no new family-exclusion node.
    mp=ROOT/'data/research-map.json';data=read(mp);updated=[]
    for node in data['nodes']:
        if any(e['path']=='notes/TCLADDER_20261110.md' for e in node.get('evidence',[])):
            node['evidence'].append(dict(label='TCBEAM1291 exact-prefix beam and failed FI50 prerequisite',path='notes/TCBEAM_20261111.md'))
            node['observed']+=f" Step1291 exact legal-prefix beam: toy83520/20880/5400 solution sets match;6/6 full-key controls6162chars; FI50 prerequisite0/1 exact complete recoveries. EN ladder/fresh/nulls not run under mandatory stop; no p83 or owner-gate credit."
            node['limits']+=' Step1291 finite-width pruning is heuristic even though retained prefixes satisfy exact physical constraints. No complete returned text cannot diagnose LM ranking; nulls0/0 are untested.'
            node['next']=NEXT
            updated.append(node['id'])
    write(mp,data)
    dump('STAGES',dict(stage0='FAIL: mandatory FI50 exact1027 prerequisite',stage1='NOT_RUN: Stage0 stop rule',stage2='NOT_RUN: Stage0 stop rule',stage3='NOT_RUN: Stage0 stop rule',fresh_certified=0,fresh_tested=0,nulls_tested=0,readable_complete_outputs=int(readable),p83_tracked_number='UNCHANGED',research_map_nodes_updated=updated))
    dump('SUMMARY',dict(answer='Required FI50 positive control failed; mandatory early close.',positive=row,branches=branches,rejected=rejects,branch_count_is_lower_bound=observed_only,width_calls=passes,fresh='0/0',nulls='0/0 untested',p83='UNCHANGED',next=NEXT))
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    dump('BULK_MANIFEST',dict(files=files,regeneration='Restore the exact public1283 v2 bodies/inputs with python -B scripts/tq1283_restore.py if absent; rebuild tables and plants with python -B scripts/tb1291_v2_restore.py; clang++ -std=c++17 -O3 -DNDEBUG scripts/tb1291_v2_beam.cpp -o generated/tb1291/v2/beam; timed beam --selftest; positive: python -B scripts/tb1291_v2_run.py solve p29_fi_known50 1200. Seeds are pinned in the1283 v2 PROTOCOL stage1 and1291 known-key control source. Historical wall clocks are not reset.',dependencies='Python3.12,numpy,scipy,clang++; no new install',bytes=sum(p['bytes'] for p in files)))
    clock('stage0_closeout_checkpoint');print(json.dumps(dict(status='PASS',note_words=len(note.split()),folded=len(folded),map_nodes=updated)))

if __name__=='__main__':finish()
