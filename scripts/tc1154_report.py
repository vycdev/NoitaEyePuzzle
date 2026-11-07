"""Render compact factual closeout and lane1 ledger/map updates from receipts."""
from tc1154_common import *

NEXT='Replace full path expansion with lazy TC4 action constraints, first on fresh full-plaintext plants with naming supplied.'

def report():
    count=read(R/'RECOUNT1154.json');ctl=read(R/'CONTROLS1154.json');lad=read(R/'LADDER1154.json');gate=read(R/'OWNER_GATE1154.json');eye=read(R/'EYE_VERDICT1154.json');rep=read(R/'REPLAY1154.json')
    assert lad['rows'][0]['status']=='WALL' and eye['eye']['status']=='CAPPED' and not eye['readable'],'RENDER_THIS_CLOSEOUT_ONLY_FOR_THE_RECORDED_WALL_BRANCH'
    t4,t6=count['full'];lines=['\n## Frozen fresh crib ladder\n',f"The final decoder freeze and all implementation hashes were pushed before seeds1154100000–1 were generated. The source builder and endpoint/naming priors were fixed in advance; strict null seeds are1154150000–1. Only ciphertext, the stated crib and public model domains enter the child solver. Outputs are sealed before their grades are read. This is single-executor procedural sealing, not independent or operating-system blindness. There is no language-model guidance.\n",'| Rung | Supplied plaintext | Correct per plant /1027 | Search seconds | Decisions | Verdict |','|---|---|---|---|---|---|']
    for row in lad['rows']:
        rung=row['rung'];plants=row.get('plants',[]);grades=row.get('grades',[])
        correct=', '.join([str(g['correct']) if g['correct'] is not None else 'unselected' for g in grades]+['not run']*(2-len(grades)))
        times=', '.join(f"{p['seconds']:.3f}" for p in plants) or '—';nodes=', '.join(str(p['nodes']) if p['nodes'] is not None else 'unavailable' for p in plants) or '—'
        lines.append(f"| {rung['id']} | {rung['length']} | {correct} | {times} | {nodes} | {row['status']} |")
    lines += [f"\nL* is **{lad['Lstar'] if lad['Lstar'] is not None else 'not established'}**. A capped call has no selected text and therefore no correct-character count; it is not0/1027. Full supplied plaintext is an action/naming recovery control, not unknown-plaintext recovery. Every harder skipped rung remains unmeasured.\n"]
    for row in lad['rows']:
        for i,p in enumerate(row.get('plants',[])):
            pr=p.get('progress',{});lines.append(f"{row['rung']['id']} plant{i} stopped in phase `{pr.get('phase','not reported')}` after {p['seconds']:.3f}s. Certified whole-value facts: at least {pr.get('names_fixed_certified','unavailable')}/83 names and {pr.get('actions_fixed_certified','unavailable')}/27 actions, including the fixed T0. These are lower bounds from explicit reset facts and inferred whole-value units, not a claim to count every entailed or bit-level fact. Native decisions: {p['nodes'] if p['nodes'] is not None else 'unavailable because preprocessing reached its cap before a search decision counter was reported'}.\n")
        for i,p in enumerate(row.get('nulls',[])):lines.append(f"{row['rung']['id']} matched null{i}: **{p['status']}**, {p['seconds']:.3f}s, decisions {p['nodes'] if p['nodes'] is not None else 'unavailable'}.\n")
    lines += [f"\n## Conditional owner gate\n\n**{gate['status']}**. "+('No eligible ciphertext-only or shared-opening-only rung is FULL_POWERED. No gate plants were generated, no48hour R2forecast can be supported from the skipped rung, and no long-job request was submitted. The form-with-blanks track has no established crib length to consume.' if gate['status']=='NOT_RUN' else 'See OWNER_GATE1154 for per-case sealed grades and exact legal equivalence receipts.')+'\n', '\n## FREEZE1154 and the one Eye import\n',f"The separately pushed FREEZE1154 records this stage's explicit owner/orchestrator permission for exact legality without recovery-gate credit. It fixes the full free-naming TC4 language, input path/hash, all1027cells, every random/null seed, selection and common cap before access. The original `data/derived/messages.json` was read exactly once, c0dropped, and each of the nine bodies reset at0. Previously published opening/copy/no-double facts and the counting result are acknowledged prior information.\n",f"**Eye: {eye['eye']['status']}**, {eye['eye']['seconds']:.3f}s wall time, decisions {eye['eye']['nodes'] if eye['eye']['nodes'] is not None else 'unavailable'}. Mode: `{eye['mode']}`. Complete witnesses: {eye['eye']['witnesses']}. Readable Eye text: **{eye['readable']}**. "+('A27v3 was not invoked because there was no complete legal text.' if not eye['eye']['witnesses'] else 'Every complete text received the unchanged report-only A27v3 check and independent scalar agreement.')+'\n','| Frozen law, full1027cells | SAT | UNSAT | CAPPED | N |','|---|---:|---:|---:|---:|']
    for law in eye['random']:
        c=law['counts'];lines.append(f"| {law['kind']} | {c.get('SAT',0)} | {c.get('UNSAT',0)} | {c.get('CAPPED',0)} | {law['denominator']} |")
    nc=collections.Counter(r['status'] for r in eye['nulls']);lines.append(f"| Strict Eye-parent nulls | {nc.get('SAT',0)} | {nc.get('UNSAT',0)} | {nc.get('CAPPED',0)} | {len(eye['nulls'])} |")
    lines += [f"\nEvery call uses the same20s foreground-child cap and18s internal solver/model-building budget. The whole stage takes{eye['stage_seconds']:.3f}s, below1500s. Ordinary iid packets can settle by the independently proved adjacent-double contradiction. Opening-conditioned and strict-null calls retain UNKNOWN legality whenever capped; zero returned SAT witnesses is not a measured zero acceptance rate. For each random law, true legal samples lie between returned SAT and SAT+CAPPED. These finite correlated comparisons supply no Eye rarity claim. A cap excludes no TC4key and no broader family.\n",f"\n## Replay, preservation and delivery\n\nReplay checks **{len(rep['source_packets'])} source/key packets /{rep['source_characters']} characters**, **{rep['complete_witness_keys']} complete witness keys /{rep['complete_witness_characters']} re-encrypted characters**, **{rep['random_inputs_replayed']} random seeds**, and **{len(rep['strict_nulls'])} strict null seeds**. Eight book hashes and every historical scientific pin are preserved. No extra original Eye import or Eye solver call occurs in replay. All bounded solver/native children are confirmed reaped. The brief setup overlap is disclosed above and in RESOURCE_DISCLOSURE1154; it earns no scientific credit.\n",'No package was installed. All new bulk/temp/cache writes stay under generated/tc1154; scripts, compact receipts, a size/SHA256manifest, the ledger and maps are committed. No private fixture, scratch search, historical Eye answer, other-clone write, game/Steam/save/login, system or power setting/log, other-process intervention, contact or external research post occurred. AGENTS.md receives no new Completed section and its owner98%plusproven-equivalence rule is unchanged.\n',f'NEXT: {NEXT}\n']
    account=read(R/'CONDITIONING_ACCOUNT1154.json');history=read(R/'FRESHNESS_HISTORY1154.json')
    conditional=['\n## Separate accounting for the opening-conditioned law\n',f"This post-run diagnostic changes no frozen trial and does not regrade COUNTGATE1141's original iid definition. The declared opening trie has **{account['trie_cells']} distinct cells**, so **{account['duplicate_body_cells']}** of the 1,027 body cells repeat constraints. For any fixed legal key, a new no-double edge is accepted with probability 27/82; at a fork with k previously accepted siblings it is (27−k)/(82−k). Thus the exact fixed-key acceptance probability is:\n",'```text\n'+account['fixed_key_probability']+'\n```\n','| Radius | log10 expected global map classes, iid | Opening-conditioned |','|---|---:|---:|']
    for row in account['full']:conditional.append(f"| {row['radius']} | {row['log10_iid_expected_classes1027']:.6f} | {row['log10_opening_conditioned_expected_global_map_classes']:.6f} |")
    conditional += ["\nThe large conditional expectation does **not** prove a high SAT rate, a number of distinct plaintexts, or ambiguity in the actual Eye packet. It shows why the tiny iid expectation cannot be transferred to this conditional law. Six separate reduced ciphertext-law censuses agree on 8,352 packets and 24 crib-match counts; these are not extra recovery plants or gate credit.\n",'| Compatible supplied crib | Body cells supplied | Distinct trie cells | TC4 log10 expected classes |','|---|---:|---:|---:|']
    for row in account['crib_prices']:conditional.append(f"| {row['label']} | {row['supplied_body_cells']} | {row['unique_trie_cells']} | {row['TC4_log10_expected_classes']:.6f} |")
    conditional += ["\nThese prices assume specified, compatible crib letters: a fixed nonfork source cell costs 1/27 and c specified distinct children at a fork cost 1/(27)_c. Unknown guesses or template menus need their own price. The counting-only L12 results are **not powered L*** values; the actual ladder stopped at R0. This accounting adds no cipher SIGNAL or family exclusion.\n",f"\nThe supplementary, post-run reservation audit checks **{history['unique_safe_metadata_blobs']}** safe historical metadata blobs reachable from the original origin pin: **{history['status']}**, with {len(history['collisions'])} selected-book ID/hash overlaps. It supplements rather than backdates the 158-record pre-plant current-tree audit. Missing namespaces and unavailable/uncommitted reservations retain their original limitations.\n"]
    where=next(i for i,x in enumerate(lines) if x.startswith('\n## Replay,'));lines[where:where]=conditional
    p=ROOT/'notes/TCDEC_20261106.md';text=p.read_text().split('\n## Frozen fresh crib ladder')[0].replace('-46.326728','-46.326721')
    text=text.replace('TC4 construction and synthetic controls are in progress. No recovery gate or Eye access has occurred.','Final outcome: controls PASS; fresh full-plaintext R0 WALL; shorter rungs skipped; no owner gate. The one frozen TC4 Eye legality call is CAPPED. L* is not established and no readable Eye text appeared.')
    text=text.replace('A full-size supplied-key control is SAT in5.914seconds','An initial array-formulation full-size supplied-key control is SAT in5.914seconds').replace('No Eye file has been read or hashed.','At that Stage 1 checkpoint, no Eye file had been read or hashed.')
    text=text.replace('# TCDEC — step 1154, lane 1\n','# TCDEC — step 1154, lane 1\n\n**No readable Eye text appeared. TC4 recovery remains unresolved after the full-plaintext wall and one capped legality call.**\n',1)
    p.write_text(text+'\n'.join(lines))
    summary='''<!-- BEGIN_DAILY_STEP1154 -->
## Daily summary — November 7, 2026, step 1154

We built a search for a four-swap version of the leading card puzzle and folded an earlier survey into the shared record.
Independent small examples reproduced the counts and confirmed the search's rules.
The search reached its memory limit with a whole practice message supplied, so it did not establish a shorter useful opening.
The real-message test also ran out of time, and the comparison searches keep all unfinished cases unresolved.
No readable Eye text appeared, and the next task is to improve the search for card moves when all starting positions are supplied.
<!-- END_DAILY_STEP1154 -->

'''
    ledger=ROOT/'notes/IDEAS.md';body=ledger.read_text();assert 'BEGIN_DAILY_STEP1154' not in body
    rows='''\n\n<!-- BEGIN_STEP1154 -->
## Step1154 — Exact TC4 decoder, crib ladder and one frozen legality call

| Date / Tier1 / ID | Hypothesis, expected observation and test | Result and scope |
|---|---|---|
'''
    rows+=f"|2026-11-07 / Tier1 /1154-COUNT|Independently recount the TC4 endpoint language and TC4/TC6 boundary.|UNCLEAR for decoding; control PASS: 12/12 radius comparisons, 46,230 permutations; {t4['paid_bits']:.6f} paid bits, log10 Eclasses1027 {t4['log10_Eclasses1027']:.6f}; TC6 PAD_LIKE. [Report](TCDEC_20261106.md).|\n"
    rows+=f"|2026-11-07 / Tier1 /1154-CONTROL|Exact canonical-action SAT search matches exhaustive keys and independently proved faults.|UNCLEAR for full recovery; control PASS: six complete key sets / {ctl['exhaustive_key_tuples']} tuples, 2 faults UNSAT, disabled-rule mutant SAT. Provisional cap, repaired hint crash and setup overlap disclosed.|\n"
    rows+=f"|2026-11-07 / Tier1 /1154-LADDER|Fresh unknown actions/naming recover full texts as cribs shrink.|UNCLEAR / {lad['status']}; first R0 plant unselected, second not run; shorter rungs skipped; L* not established. Caps UNKNOWN, no false zero-character grades.|\n"
    rows+=f"|2026-11-07 / Tier1 /1154-GATE|Fresh owner 98% plus proven equivalence test after an eligible powered rung.|UNCLEAR / {gate['status']}; zero gate plants or gate nulls; no transferred gate credit; R2 unpriced and no request submitted.|\n"
    rows+=f"|2026-11-07 / Tier1 /1154-EYE|One separately frozen exact full TC4 legality call and same-cap null/random controls.|UNCLEAR / Eye {eye['eye']['status']}, {eye['eye']['seconds']:.3f}s, {eye['eye']['witnesses']} witnesses; no readable Eye text; strict nulls {dict(nc)}. Exact random rates in report; no family exclusion.|\n"
    rows+=f"|2026-11-07 / Tier1 /1154-CONDITIONING|Count fixed-key acceptance under the frozen shared-opening/no-double null separately from raw iid.|UNCLEAR for plaintext; exact posthoc accounting PASS: 918 distinct cells, 109 repeats; TC4 conditional log10 expected global map classes +11.538041 versus iid −46.326721. Six tiny censuses / 8,352 strings agree; this is not an actual ambiguity or high-SAT-rate proof. Supplied OPEN_L12 has22 unique cells and counting-only log10 E −19.935571; no powered L*.|\n"
    rows+=f"|2026-11-07 / Tier1 /1154-REPLAY|Source/key/null/random seed replay and independent physical cards.|NOTHING new; control PASS: {rep['source_characters']} source characters / {rep['complete_witness_characters']} witness characters, 128 random seeds, all children reaped, historical pins preserved.|\n\nNEXT: {NEXT}\n<!-- END_STEP1154 -->\n"
    ledger.write_text(summary+body+rows)
    d=read(ROOT/'data/research-map.json');node=next(x for x in d['nodes'] if x['id']=='k0count-structured-naming-1152')
    node['observed']+=f" Step1154:independentTC4/TC6count agrees12/12;46,230endpointcensus. ExactSATdecoder6exhaustive sets,2faults,mutantpass. FreshfullplaintextR0WALL;shorterrungsskipped;L*unknown;nogate. OnefullTC4Eyelegality{eye['eye']['status']};noreadabletext;random/null capsremainunknown."
    node['limits']+=' TC4solverwall supplies no key-space or family exclusion. Root-unit fixed-component counters are certified lower bounds, not total implied values. Brief setup source/solver overlap disclosed.'
    node['limits']+=' Separate post-run opening-null accounting gives TC4 log10 expected global map classes +11.538041, rather than iid −46.326721; neither value proves actual plaintext uniqueness or ambiguity. Known-crib count prices are not power results.'
    node['next']=NEXT;node['title']='Leading-family counts: structured A4 exclusion; TC4 recovery wall'
    node['evidence'].extend([dict(label='TC4decoder, frozen ladder and legality scope',path='notes/TCDEC_20261106.md'),dict(label='TC4fresh ladder receipts',path='results/tcdec_1154_20261106/LADDER1154.json'),dict(label='One frozen TC4Eye legality verdict',path='results/tcdec_1154_20261106/EYE_VERDICT1154.json')])
    root=next(x for x in d['nodes'] if x['parent'] is None);root['observed']+=f" Step1154TC4freshfullplaintextrecoveryWALL;onefrozenEyelegality{eye['eye']['status']};noreadabletext."
    root['next']=NEXT;write(ROOT/'data/research-map.json',d)
    (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**Step 1154: no readable Eye text. TC4 recovery reaches a supplied-plaintext wall; its Eye legality remains unknown.**

An independent recount agrees on all 12 reduced radius comparisons and 46,230 permutations. TC4 retains 1,510.002 paid bits and log10 expected full-packet classes of −46.327; TC6 fails the counting window. The exact decoder passes six complete exhaustive key-set checks, two proved faults and a disabled-rule mutant.

The fresh full-plaintext rung is WALL, so shorter cribs and ciphertext-only recovery are skipped and no owner gate runs. L* is not established. One separately frozen full TC4 Eye legality call is {eye['eye']['status']}; matched/random capped calls remain unresolved. This excludes no TC4 key or wider family. The brief setup resource overlap is disclosed, and all solver children are reaped.

Step 1150 is folded with its exact numeric Trifid scope and incomplete compression limits. The earlier structured A4 Eye exclusion remains historical and does not transfer to free naming or TC4.

[TC4 report](notes/TCDEC_20261106.md) · [Ladder](results/tcdec_1154_20261106/LADDER1154.json) · [Eye verdict](results/tcdec_1154_20261106/EYE_VERDICT1154.json) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

NEXT: {NEXT}
''')

if __name__=='__main__':report()
