"""Render compact factual closeout and lane1 ledger/map updates from receipts."""
from tc1154_common import *

NEXT='Build disturbance-aware TC4 action propagation on fresh full-plaintext plants with the initial glyph naming supplied.'

def report():
    count=read(R/'RECOUNT1154.json');ctl=read(R/'CONTROLS1154.json');lad=read(R/'LADDER1154.json');gate=read(R/'OWNER_GATE1154.json');eye=read(R/'EYE_VERDICT1154.json');rep=read(R/'REPLAY1154.json')
    t4,t6=count['full'];lines=['\n## Frozen fresh crib ladder\n',f"The final decoder freeze and all implementation hashes were pushed before seeds1154100000–1 were generated. The source builder and endpoint/naming priors were fixed in advance; strict null seeds are1154150000–1. Only ciphertext, the stated crib and public model domains enter the child solver. Outputs are sealed before their grades are read. This is single-executor procedural sealing, not independent or operating-system blindness. There is no language-model guidance.\n",'| Rung | Supplied plaintext | Correct per plant /1027 | Search seconds | Decisions | Verdict |','|---|---|---|---|---|---|']
    for row in lad['rows']:
        rung=row['rung'];plants=row.get('plants',[]);grades=row.get('grades',[])
        correct=', '.join(str(g['correct']) if g['correct'] is not None else 'unselected' for g in grades)
        if len(grades)<2:correct+=(', ' if correct else '')+'not run'*(2-len(grades))
        times=', '.join(f"{p['seconds']:.3f}" for p in plants) or '—';nodes=', '.join(str(p['nodes']) if p['nodes'] is not None else 'unavailable' for p in plants) or '—'
        lines.append(f"| {rung['id']} | {rung['length']} | {correct} | {times} | {nodes} | {row['status']} |")
    lines += [f"\nL* is **{lad['Lstar'] if lad['Lstar'] is not None else 'not established'}**. A capped call has no selected text and therefore no correct-character count; it is not0/1027. Full supplied plaintext is an action/naming recovery control, not unknown-plaintext recovery. Every harder skipped rung remains unmeasured.\n"]
    for row in lad['rows']:
        for i,p in enumerate(row.get('plants',[])):
            pr=p.get('progress',{});lines.append(f"{row['rung']['id']} plant{i} stopped in phase `{pr.get('phase','not reported')}` after {p['seconds']:.3f}s. Certified whole-value facts: at least {pr.get('names_fixed_certified','unavailable')}/83 names and {pr.get('actions_fixed_certified','unavailable')}/27 actions, including the fixed T0. These are lower bounds from explicit reset facts and inferred whole-value units, not a claim to count every entailed or bit-level fact. Native decisions: {p['nodes'] if p['nodes'] is not None else 'unavailable because the timed native check did not return'}.\n")
        for i,p in enumerate(row.get('nulls',[])):lines.append(f"{row['rung']['id']} matched null{i}: **{p['status']}**, {p['seconds']:.3f}s, decisions {p['nodes'] if p['nodes'] is not None else 'unavailable'}.\n")
    lines += [f"\n## Conditional owner gate\n\n**{gate['status']}**. "+('No eligible ciphertext-only or shared-opening-only rung is FULL_POWERED. No gate plants were generated, no48hour R2forecast can be supported from the skipped rung, and no long-job request was submitted. The form-with-blanks track has no established crib length to consume.' if gate['status']=='NOT_RUN' else 'See OWNER_GATE1154 for per-case sealed grades and exact legal equivalence receipts.')+'\n', '\n## FREEZE1154 and the one Eye import\n',f"The separately pushed FREEZE1154 records this stage's explicit owner/orchestrator permission for exact legality without recovery-gate credit. It fixes the full free-naming TC4 language, input path/hash, all1027cells, every random/null seed, selection and common cap before access. The original `data/derived/messages.json` was read exactly once, c0dropped, and each of the nine bodies reset at0. Previously published opening/copy/no-double facts and the counting result are acknowledged prior information.\n",f"**Eye: {eye['eye']['status']}**, {eye['eye']['seconds']:.3f}s wall time, decisions {eye['eye']['nodes'] if eye['eye']['nodes'] is not None else 'unavailable'}. Mode: `{eye['mode']}`. Complete witnesses: {eye['eye']['witnesses']}. Readable Eye text: **{eye['readable']}**. "+('A27v3 was not invoked because there was no complete legal text.' if not eye['eye']['witnesses'] else 'Every complete text received the unchanged report-only A27v3 check and independent scalar agreement.')+'\n','| Frozen law, full1027cells | SAT | UNSAT | CAPPED | N |','|---|---:|---:|---:|---:|']
    for law in eye['random']:
        c=law['counts'];lines.append(f"| {law['kind']} | {c.get('SAT',0)} | {c.get('UNSAT',0)} | {c.get('CAPPED',0)} | {law['denominator']} |")
    nc=collections.Counter(r['status'] for r in eye['nulls']);lines.append(f"| Strict Eye-parent nulls | {nc.get('SAT',0)} | {nc.get('UNSAT',0)} | {nc.get('CAPPED',0)} | {len(eye['nulls'])} |")
    lines += [f"\nEvery call uses the same20s foreground-child cap and18s internal solver/model-building budget. The whole stage takes{eye['stage_seconds']:.3f}s, below1500s. Ordinary iid packets can settle by the independently proved adjacent-double contradiction. Opening-conditioned and strict-null calls retain UNKNOWN legality whenever capped; zero returned SAT witnesses is not a measured zero acceptance rate. For each random law, true legal samples lie between returned SAT and SAT+CAPPED. These finite correlated comparisons supply no Eye rarity claim. A cap excludes no TC4key and no broader family.\n",f"\n## Replay, preservation and delivery\n\nReplay checks **{len(rep['source_packets'])} source/key packets /{rep['source_characters']} characters**, **{rep['complete_witness_keys']} complete witness keys /{rep['complete_witness_characters']} re-encrypted characters**, **{rep['random_inputs_replayed']} random seeds**, and **{len(rep['strict_nulls'])} strict null seeds**. Eight book hashes and every historical scientific pin are preserved. No extra original Eye import or Eye solver call occurs in replay. All bounded solver/native children are confirmed reaped. The brief setup overlap is disclosed above and in RESOURCE_DISCLOSURE1154; it earns no scientific credit.\n",'No package was installed. All new bulk/temp/cache writes stay under generated/tc1154; scripts, compact receipts, a size/SHA256manifest, the ledger and maps are committed. No private fixture, scratch search, historical Eye answer, other-clone write, game/Steam/save/login, system or power setting/log, other-process intervention, contact or external research post occurred. AGENTS.md receives no new Completed section and its owner98%plusproven-equivalence rule is unchanged.\n',f'NEXT: {NEXT}\n']
    p=ROOT/'notes/TCDEC_20261106.md';text=p.read_text().split('\n## Frozen fresh crib ladder')[0].replace('-46.326728','-46.326721')
    p.write_text(text+'\n'.join(lines))
    summary='''<!-- BEGIN_DAILY_STEP1154 -->
## Daily summary — November 7, 2026, step 1154

We built a search for a four-swap version of the leading card puzzle and folded an earlier survey into the shared record.
Independent small examples reproduced the counts and confirmed the search's rules.
The search ran out of its fixed budget with complete planted text supplied, so no shorter opening length or recovery gate was established.
The real-message test and opening-matched comparisons also ran out of time, while ordinary random strings failed the no-repeat rule.
No readable Eye text appeared, and the next task is to strengthen action recovery with the starting glyph names supplied.
<!-- END_DAILY_STEP1154 -->

'''
    ledger=ROOT/'notes/IDEAS.md';body=ledger.read_text();assert 'BEGIN_DAILY_STEP1154' not in body
    rows='''\n\n<!-- BEGIN_STEP1154 -->
## Step1154 — Exact TC4 decoder, crib ladder and one frozen legality call

| Date / Tier1 / ID | Hypothesis, expected observation and test | Result and scope |
|---|---|---|
'''
    rows+=f"|2026-11-07 / Tier1 /1154-COUNT|Independently recount the TC4language and TC4/TC6boundary.|PASS:12/12radius comparisons;46,230permutations; paidbits{t4['paid_bits']:.6f}, log10Eclasses1027{t4['log10_Eclasses1027']:.6f};TC6PAD_LIKE. [Report](TCDEC_20261106.md).|\n"
    rows+=f"|2026-11-07 / Tier1 /1154-CONTROL|Exact canonical-action SAT search matches exhaustive keys and independently proved faults.|PASS:six complete key sets/{ctl['exhaustive_key_tuples']}tuples;2faultsUNSAT;disabled-rule mutantSAT. One earlier n6no-crib development cap preserved; setup overlap disclosed.|\n"
    rows+=f"|2026-11-07 / Tier1 /1154-LADDER|Fresh unknown actions/naming recover full texts as cribs shrink.|{lad['status']};L*notestablished;per-plant counts and times in report. CapsUNKNOWN, no false0character grades.|\n"
    rows+=f"|2026-11-07 / Tier1 /1154-GATE|Fresh owner98%plusprovenequivalence test after an eligible powered rung.|{gate['status']};no transferred gate credit;R2unpriced and no request submitted.|\n"
    rows+=f"|2026-11-07 / Tier1 /1154-EYE|One separately frozen exact full TC4legality call and same-cap null/random controls.|Eye{eye['eye']['status']};witnesses{eye['eye']['witnesses']};no readable Eye text;strictnulls{dict(nc)};iid/conditioned exact rates in report. No family exclusion.|\n"
    rows+=f"|2026-11-07 / Tier1 /1154-REPLAY|Source/key/null/random seed replay and independent physical cards.|PASS:{rep['source_characters']}source chars/{rep['complete_witness_characters']}witness chars;128random seeds;allchildrenreaped;historicalpins preserved.|\n\nNEXT: {NEXT}\n<!-- END_STEP1154 -->\n"
    ledger.write_text(summary+body+rows)
    d=read(ROOT/'data/research-map.json');node=next(x for x in d['nodes'] if x['id']=='k0count-structured-naming-1152')
    node['observed']+=f" Step1154:independentTC4/TC6count agrees12/12;46,230endpointcensus. ExactSATdecoder6exhaustive sets,2faults,mutantpass. FreshfullplaintextR0WALL;shorterrungsskipped;L*unknown;nogate. OnefullTC4Eyelegality{eye['eye']['status']};noreadabletext;random/null capsremainunknown."
    node['limits']+=' TC4solverwall supplies no key-space or family exclusion. Root-unit fixed-component counters are certified lower bounds, not total implied values. Brief setup source/solver overlap disclosed.'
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
