"""Build compact receipts, report and lane1 ledger from sealed saved rows."""
from common916 import *
import csv,io

NEXT='Test CR_ALL with the reader bank supplied and labels and actions hidden, to locate the remaining I_ARC key wall.'

def table(headers,rows):
    return '\n'.join(['|'+'|'.join(headers)+'|','|'+'|'.join(['---']*len(headers))+'|']+['|'+'|'.join(map(str,row))+'|' for row in rows])

def main():
    clock('closeout_report_before')
    pilot=read(D/'PILOT.json');diag=read(D/'LABELS_DIAG.json');kp=read(D/'KP_ALL.json');full=read(D/'FULL_CONTEXT_PROBE.json');fault=read(D/'FAULTS.json');r0=read(D/'R0.json');commit=read(D/'PILOT_INPUT_COMMITMENT.json')
    assert (D/'PILOT_SEAL.json').exists()
    label='KP_WALL' if full['status']!='SAT' else 'INCOMPLETE'
    if pilot['Lstar'] is not None:raise RuntimeError('Lstar found: stage4 must be completed before closeout')
    write(D/'STAGE4_NOT_RUN.json',dict(stage='gate dry run',status='NOT_RUN',reason='No L*: fully unknown all-text probe capped, and the fresh pilot cannot establish a complete passing level within its hard40-minute numerical budget.',owner_gate_unchanged=True,no_actual_eye_run=True))
    rows=pilot['rows'];matrix=[]
    for level in LEVELS:
        for regime in ['KP_LABELS','KP_FULL']:
            for kind in ['TRUE','WRONG','NULL']:
                found=[r for r in rows if r['level']==level and r['regime']==regime and r['kind']==kind]
                for i in range(4):
                    r=next((r for r in found if r['index']==i),None)
                    matrix.append(dict(level=level,regime=regime,kind=kind,index=i,status=r['status'] if r else 'NOT_RUN',cap_seconds=r['cap_seconds'] if r else '',seconds=r['wall_seconds'] if r else '',reason=('GLOBAL_BUDGET' if r['global_censored'] else '') if r else ('4/4 power stop or global40-minute budget; no inferred result')))
    fields=list(matrix[0]);f=io.StringIO();w=csv.DictWriter(f,fieldnames=fields,lineterminator="\n");w.writeheader();w.writerows(matrix);(D/'MATRIX.csv').write_text(f.getvalue())
    sumrows=[]
    for level in LEVELS:
        for regime in ['KP_LABELS','KP_FULL']:
            cells=[]
            for kind in ['TRUE','WRONG','NULL']:
                rr=[r for r in rows if r['level']==level and r['regime']==regime and r['kind']==kind]
                if not rr:cells.append('NOT RUN');continue
                if kind=='TRUE':cells.append(f"{sum(bool(r['exact_plaintext']) and bool(r['exact_reencryption']) for r in rr)}/{len(rr)} exact; "+','.join(r['status'] for r in rr))
                else:cells.append(f"{sum(r['status']=='UNSAT' for r in rr)}/{len(rr)} refuted; "+','.join(r['status'] for r in rr))
            sumrows.append([level,regime,*cells])
    used=sum(json.loads(line)['seconds'] for line in (D/'MACHINE.jsonl').read_text().splitlines())
    halfrows=[[x['index'],'EN' if x['index']%2==0 else 'FI',','.join(map(str,x['counts']['CR_HALF']['per_body'])),x['counts']['CR_HALF']['characters'],x['counts']['CR_HALF']['distinct_observation_nodes']] for x in commit['cases']]
    diagrows=[[r['level'],r['status'],r.get('correct_characters') if r['status']=='SAT' else 'no complete text',r['max_prefix'],f"{r['seconds']:.3f}",r['nodes']] for r in diag['rows']]
    diagrows.append(['CR_ALL','2/2 SAT','1027 each','1027 each',','.join(f"{r['seconds']:.3f}" for r in kp['rows']),','.join(str(r['nodes']) for r in kp['rows'])])
    known_correct=sum(bool(r['exact_plaintext']) for r in kp['rows']);null_witnesses=sum(r['kind']=='NULL' and r['status']=='SAT' for r in rows);wrong_witnesses=sum(r['kind']=='WRONG' and r['status']=='SAT' for r in rows)
    write(D/'FINAL.json',dict(label=label,Lstar=None,pilot_matrix_complete=len(rows)==96,pilot_cases=len(rows),pilot_numerical_seconds=pilot['numerical_seconds'],total_charged_numerical_seconds=used,KP_LABELS_CR_ALL_legal_keys=kp['complete_witnesses'],KP_LABELS_CR_ALL_original_keys=kp['exact_keys'],KP_FULL_CR_ALL_status=full['status'],wrong_witnesses=wrong_witnesses,null_witnesses=null_witnesses,gate='NOT_RUN_NO_LSTAR',unknown_readable_eye_text=False,next=NEXT))
    report=f'''# I_ARC template crib rung — step916, lane1

Result: **{label}**, with **no L***. Readable text appeared only in synthetic planted controls. No Eye message was decoded. With every plaintext character supplied, the repaired-source KP_LABELS controls produce complete legal keys in 2/2 cases; the fully unknown-key CR_ALL probe produces no witness at its600-second cap. The fresh pilot is **INCOMPLETE at its stipulated40-minute numerical limit**, not at a missing implementation or data dependency. Unrun cells are not failures or rejections.

Start **2026-11-02T15:36:22Z**; hard cap3.5 hours, with UTC elapsed charged awake. The study uses at most two single-thread numerical workers, no subagents, and a conservative100-minute aggregate numerical wall budget. At report construction, charged numerical time is **{used:.3f}s**; the pilot used **{pilot['numerical_seconds']:.3f}s**. CLOCK.jsonl records stage checks/checkpoints; closeout time is added before delivery.

## Frozen form and source

[FORM.md](../results/crib_rung_20261102/FORM.md) and FORM.json were written before the first current plant. The header crib has151 supplied characters at42 distinct observations. Adding the18 passage endpoints gives514 characters at405 observations. CR_ALL supplies1,027 characters at918 observations. Shared opening characters per body are24,24,24,5,9,5,20,20,20; header-plus-map counts are49,79,84,5,37,5,71,96,88. Observation nodes merge common reset prefixes, rather than counting repeated headers as independent information.

CR_HALF selects the whole-word prefix nearest half of each remaining blank's length, with fewer characters winning ties. Arbitrary word lengths prevent exact preplant numeric counts; the rule and nominal765-character target were frozen first, and exact masks/counts were sealed before solving. Fresh realized counts:

{table(['Case','Language','Characters per body','Total','Distinct observations'],halfrows)}

Only public English/Finnish books and the allowed committed lengths/opening tree/passage coordinates enter generation. A27 uses a–z and space; Finnish ä/å→a,ö→o is explicit. The904 word-window builder supplies normalized verbatim prose, then copied field/context constraints form a segmented synthetic template. This is not untouched natural prose, and copied seams can split words. Solver inputs receive only the chosen crib letters, not the generation equality graph or public-book identifiers.

The initial development source omitted three preceding context letters:0/16,384 resampled keys satisfied all 18 ciphertext relations. The prepilot [source amendment](../results/crib_rung_20261102/SOURCE_AMENDMENT.md) copies those context letters using the machine's delay. All 1,024 repaired-source construction keys then preserve18/18 relations. The independent checker verifies all 18 again in every fresh plant and null. Equal field text plus three equal previous letters gives the same reader/action stream; arbitrary initial decks differ by a face permutation, preserving isomorphism. This guarantees the18 listed relations, not every possible maximal repeat or the unseen internal Eye patterns.

## Solver and required controls

Historical867,874,888/890 code, the I_ARC encoder/key sampler and904/881 builders were copied with hashes. KP_LABELS extends874's reciprocal involution domains and bidirectional physical card paths: every crib letter filters emission and future path constraints. Labels, ordered bank and origin are supplied; all27 action maps remain unknown. KP_FULL is a new exact Z3 encoding with unknown cyclic independent bank/origin,83-label permutation, six disjoint swap endpoints per side/letter, plaintext variables and every observed physical card path. It has no language score, answer hints or source-equality input. LU2/LU3/CDCL are pinned but cannot be used unchanged with unknown actions.

The pinned R0 solver passes 2/2 initial fresh supplied-key cases, then 2/2 further fresh cases after the source repair:1,027/1,027 characters each, exact keys and independent re-encryption. Four complete1,575-action toy catalogues match exactly, with1/0/15/0 witnesses. The fully unknown-key encoding passes two supplied-key SAT and two wrong-letter UNSAT toy checks, plus an all-components-unknown tiny SAT witness.

On the repaired full-size source, CR_ALL/KP_LABELS returns **{kp['complete_witnesses']}/2 complete legal keys**, **{known_correct}/2 exact given texts**, and **{kp['exact_keys']}/2 original keys**. Giving all text makes text accuracy tautological; the nontrivial result is key completion. Both alternative legal keys re-encrypt all nine bodies exactly. Each plant therefore has at least two certified same-text/same-ciphertext keys; no original-key uniqueness is claimed. Three real solver-path faults are all UNSAT: wrong letter at body0 position60, one-position crib shift, and body1's text substituted into body0. These rejection results assume supplied labels/readers, and do not establish realistic unknown-key rejection.

All used actions are recovered exactly:25/25 English and19/19 Finnish. The only differing action rows are the2 and8 letters absent from every body's effective action stream. A letter at position j first affects output j+4, so such unused rows are unconstrained by this packet even with all text known. Each row has1,159,458,300 legal choices, giving certified same-text key-count lower bounds2^60.221608 and2^240.886430, with labels/readers fixed. KEY_AMBIGUITY.json records the proof and the independent checker constructs additional complete witnesses. These are key ambiguities, not different-plaintext counts.

## Exposed supplied-label diagnostic

The following is a development diagnostic on one exposed repaired-source English packet, except the two required CR_ALL controls. It is separate from the fresh pilot and supplies no recovery-gate credit.

{table(['Crib','Result','Correct whole-text characters','Largest trace','Seconds','Nodes'],diagrows)}

The fully unknown repaired-source Finnish CR_ALL probe is **{full['status']}**, with 0 complete keys/texts. Its nominal cap is600 seconds; actual build/search/cleanup wall is{full['seconds']:.3f}s and is charged in full. The model has{full.get('variables','?')} integer variables,{full.get('path_variables','?')} card-path variables and{full.get('assertions','?')} assertions. The search remains joint: no selected complete labels or bank exist to grade. Since action-only recovery succeeds when labels/readers are supplied, the measured remaining bottleneck involves unknown labels/readers/origin and their coupling to actions; this experiment does not isolate those three nuisance components.

## Fresh pilot and stopping rule

[PILOT_PROTOCOL.md](../results/crib_rung_20261102/PILOT_PROTOCOL.md) and PILOT_CODE_FREEZE.json precede four fresh plants and four fresh different-passage controls, balanced 2 EN/2 FI. All 96 planned inputs and truth hashes are sealed. Wrong cribs use the different passage's letters at exactly the same mask positions. Null ciphertexts are independent legal I_ARC encryptions of that different prose, preserving all 18 map relations and the labelled opening tree. The solver never reads truth files. This is procedural input separation in one workspace, not operating-system-enforced blinding.

Each true cohort stops at its first non-SAT result; each negative cohort stops at its first non-UNSAT result, since4/4 can no longer be demonstrated. Levels increase, with KP_LABELS before KP_FULL. The final case is explicitly censored by the global2,400-second pilot limit if less than600 seconds remain. All attempted outputs were sealed together before grading. Complete fresh results:

{table(['Crib','Regime','TRUE','WRONG','NULL'],sumrows)}

CASES.csv contains actual calls and their caps, timings, nodes/depth where available, grades and censor flags. MATRIX.csv lists every96 planned cell, including NOT_RUN cells. A cap without a witness is **UNKNOWN**, not UNSAT, wrong-guess rejection, an equivalence count or a machine exclusion. No partial trace is promoted to readable recovery. The incomplete matrix cannot locate a successful crib threshold.

## Gate, independent audit and limits

No L* exists in the measured results. Stage4 is **NOT RUN** under its eligibility rule; no CRIB_GATE.md is drafted and no Eye run follows. The owner's98% plus proven-equivalence gate remains unchanged and uncredited. No planner weights, Tier2 promotion or cipher SIGNAL follow from these capability tests.

A separately written deck-array encoder/decoder re-encrypts every recovered key and reconstructs all mask counts from synthetic prefix paths, without importing the production grader. The passage audit uses equality matrices rather than production canonical rename codes. RECHECK.json retains the recount; PINS.json and the freeze receipts retain historical/active hashes. Bulk packets, logs and binaries stay ignored with an SHA256/size manifest.

[ENGINEERING.md](../results/crib_rung_20261102/ENGINEERING.md) records the repaired catalogue checker, source construction, temporary-path/import issues and one access exception: the user-named historical CRIB_ATTACK_PLAN note incidentally exposed literal old opening labels in prose. They enter no program or result here. No raw Eye file, private fixture, scratch search, forbidden914/917 directory, game/save/login, download/install, external contact/post, unrelated-process intervention, settings or power/event logs are accessed. All intended task writes stay in this clone; the one empty temporary placeholder outside it was immediately removed. AGENTS.md is unchanged.

NEXT: {NEXT}
'''
    (ROOT/'notes/CRIB_RUNG_20261102.md').write_text(report)
    summary=[
        'We built a solver that treats guessed letters as firm requirements for one shared deck key.',
        f'When all text and the card labels and readers were supplied, both nine-message test sets admitted complete keys that reproduced all 1,027 encrypted characters.',
        'When every key component was hidden, even supplying every letter left the solver without a key after its ten-minute limit.',
        f'The fresh template trial used its forty-minute computing allowance and left the larger comparison incomplete, so no successful amount of guessed text was established.',
        'Readable text came only from synthetic planted cases, and no Eye message was decoded.'
    ]
    ledger=f'''<!-- step916 crib-rung -->
## Daily summary — November 2, 2026 (UTC), step916

{chr(10).join(summary)}

## Step916 — I_ARC template crib rung

|Date / Tier / ID|Hypothesis and test|Result and numbers|Scope|
|---|---|---|---|
|2026-11-02 / Tier1 /916-form|Header/map/half/all hard plaintext rungs on the leading I_ARC machine.|151/514/word-aligned≈765/1027 characters;42/405/word-dependent/918 observations. Frozen before plants; context generation repair before fresh pilot.|Only committed framing and public books enter generation. [Report](CRIB_RUNG_20261102.md).|
|2026-11-02 / Tier1 /916-controls|R0 and all-text action recovery with supplied labels/readers; deliberate crib faults.|R0 2/2 exact; KP_LABELS CR_ALL {kp['complete_witnesses']}/2 legal keys,{kp['exact_keys']}/2 original keys; all 3 faults UNSAT;4×1575 tiny catalogues exact.|Alternative keys physically re-encrypt every message; supplied-text accuracy is tautological; no gate credit.|
|2026-11-02 / Tier1 /916-wall|Unknown labels, bank, origin and actions with all 1027 plaintext characters supplied.|{label}: repaired-source KP_FULL CR_ALL {full['status']} at600-second cap;0 complete witnesses. Fresh pilot{len(rows)}/96 calls,{pilot['numerical_seconds']:.3f}s; L* absent.|INCOMPLETE fresh matrix at its40-minute compute limit. Caps UNKNOWN; wrong/null non-witnesses never imputed UNSAT.|
|2026-11-02 / Tier1 /916-audit|Independent deck replay, crib-mask recount, exact18-isomorph generation/null checks.|1024/1024 repaired construction keys pass all 18; all8 fresh packets pass independent framing; every recovered key replayed.|No Eye decode or SIGNAL. Historical reference-note opening-label exposure and temporary-path exception disclosed in ENGINEERING.md.|
|916-U1 / unstarted|{NEXT}|UNSTARTED.|Single next agent-only task; no follow-on begun.|

<!-- /step916 crib-rung -->

'''
    p=ROOT/'notes/IDEAS.md';old=p.read_text()
    if '<!-- step916 crib-rung -->' in old:old=old.split('<!-- /step916 crib-rung -->',1)[1].lstrip()
    p.write_text(ledger+old)
    clock('closeout_report_and_ledger_complete',label=label,pilot_cases=len(rows),machine_seconds=used)
    print(canon(dict(label=label,pilot_cases=len(rows),machine_seconds=used)))

if __name__=='__main__':main()
