"""Delivery for the stopped step83 pilot; never generates plants or reads Eyes."""
import csv
import datetime as dt
import hashlib
import json
from pathlib import Path
import sys
sys.dont_write_bytecode=True
import map_continuity_20261029 as M

ROOT,OUT,GEN=M.ROOT,M.OUT,M.GEN
NEXT='Calibrate prefix-rejoin counts as a standalone m8-versus-m16 discriminator across default and no-copy synthetic sources, without Eye access.'
def prepare():
    M.verify();M.clock('Stage5 delivery before')
    a=M.read('PILOT_A.json');v=M.read('VALIDATION.json');o=M.read('ORACLES.json')
    assert not a['pass_gate'] and v['verdict']=='PASS'
    rows=[json.loads(x) for x in (GEN/'A_packets.jsonl').read_text().splitlines()]
    fields=['law','trial','language','book','S1','S2','qualifying_pairs','agree','shared','key_hash','source_hash']
    with (OUT/'PILOT_VALUES.tsv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=fields,delimiter='\t');writer.writeheader()
        for p in rows:
            writer.writerow({**{k:p[k] for k in ['law','trial','language','key_hash','source_hash']},'book':p['book']['id'],**{k:p['values'][k] for k in ['S1','S2','agree','shared']},'qualifying_pairs':len(p['values']['pairs'])})
    cases=[{k:p[k] for k in ['law','trial','language','book']}|{'pairs':p['values']['pairs'],'S1':p['values']['S1']} for p in rows if p['values']['pairs']]
    M.save('QUALIFYING_PAIRS.json',dict(packets=cases,total_qualifying_packets=len(cases),total_pairs=sum(len(p['pairs']) for p in cases)))
    audit=[]
    for law in ['m8','m16','full']:
        group=[p for p in rows if p['law']==law]
        books={}
        for p in group:books[str(p['book']['id'])]=books.get(str(p['book']['id']),0)+1
        assert len(books)==9 and sum(p['language']=='en' for p in group)==32
        assert len({p['key_hash'] for p in group})==64
        audit.append(dict(law=law,n=64,EN=32,FI=32,books=books,unique_keys=64,roundtrip_characters=64*1027,doubles=0))
    assert len({p['trial'] for p in rows})==64 and len({p['source_hash'] for p in rows})==64
    M.save('COHORT_AUDIT.json',dict(laws=audit,source_paired=True,replaced_packets=0,unique_trials=64,unique_keys=192,trial_min=min(p['trial'] for p in rows),trial_max=max(p['trial'] for p in rows),Eye_read=False))
    M.save('STAGE_STATUS.json',{'Stage0':'PASS: protocol sealed before all oracles/plants','Stage1':'STOP: m8 qualifying3/64 below32/64, although selected S2 power64/64','Stage2':'NOT RUN: PilotA qualifying gate failed; default and no-copy confirmation powers unavailable','Stage3':'NOT RUN: references gate closed','Stage4':'NOT RUN: no Eye read/statistic/rank','Stage5':'PASS:16independent synthetic scores, all generated packet roundtrips and ledger delivery','T_v2':'NOT RUN: descriptive cohort belongs to stopped Stage2/3'})
    M.save('SUMMARY.json',dict(verdict='TOO WEAK AT EYE LENGTH: detected cross-break configurations too rare',qualification={law:a['candidates']['S1']['laws'][law]['qualifying'] for law in ['m8','m16','full']},denominator=64,pilot_A=a['candidates'],selected='S2',pilot_B={'default':None,'no_copies':None},references='NOT_RUN',Eye='NOT_COMPUTED',full_mixing_rejected=False,m8_disfavoured=False,m16_disfavoured=False,reading='No Eye compatibility or model-disfavour conclusion is available; false flags mean not tested, not accepted.',readable_Eye_text=False,gate_credit=0,NEXT=NEXT))
    protocolsha=(OUT/'PROTOCOL.sha256').read_text().strip()
    report=f'''# Map continuity across a break — October 29, 2026

**The detected cross-break test is too weak at Eye length because eligible configurations are rare.** Only **3/64 m8 packets (4.6875%)** contain any qualifying segment pair, versus **0/64 m16** and **0/64 full**. This fails the frozen minimum of 32/64 m8 packets. Pilot B, reference generation, the tracker comparison and every new Eye measurement were therefore **not run**. Full mixing is not rejected, and neither m8 nor m16 is disfavoured: the Eye comparison was never reached. No readable Eye text appeared.

Owner/orchestrator Tier 1, step83, lane1. Conservative UTC start **2026-10-29T09:38:02Z**, three-hour measured awake cap including delivery. The never-sleeping Mac charges the greater of UTC elapsed and one persistent venv-Python monotonic clock plus setup charge. Every stage boundary/checkpoint is in [CLOCK.jsonl](../results/map_continuity_20261029/CLOCK.jsonl). At the completed validation checkpoint only 253.202 seconds were charged; delivery remains charged to the same cap. No subagents, unknown-key search, recovery-gate credit, cipher SIGNAL or Tier2 promotion.

## Prior overlap and what is new

The [October24 sigma audit](ISOMORPH_SIGMA_DECK_MOVES_20261024.md), including its F3/well-definedness/network checks, already states that B and C disagree on **all nine shared source labels**. They refer to different anchored state discrepancies and offsets -1/-2, so equality is not required by generic right action. That Eye number is historical input, not a new result here. The new test does not re-evaluate that fixed Eye comparison: it enumerates nearby pairs from detected passages alone and measures packet-level availability and discrimination under three explicit key/source priors.

The ledger's [October23 divergence study](DIVERGENCE_PROFILES_AND_TEXT_HUNT_20261023.md) already contains 57,600 public pair/model trials and one-edit identity-return means of25.00/24.04/.31 for shared-class/sparse/general deck models. The existing research map retains those conditional support bounds and the mixing-dial/clean-position results. Our S2 is a companion to that mechanism, newly evaluated across all prefix-sharing pairs in full nine-message packets with finite m8/m16 priors and a fixed32-position window. It is not a new universal rejoining theorem, nor a repetition of the earlier clean-position scalar screens.

## Frozen definition and controls

[PROTOCOL.json](../results/map_continuity_20261029/PROTOCOL.json) was sealed before any oracle or packet generation, SHA-256 **`{protocolsha}`**. Code, transitive imports, historical receipts and all nine exact public book paths/hashes are pinned there. The protocol is unchanged after outcomes.

Use the unchanged iteration58 detector's canonical i<j maximal bijective passages, length at least24, strength at least3, literal equality at mostone quarter. All coordinates are zero-based c1-body coordinates and ends are exclusive. Pair two passages on the same ordered message pair only when the second begins after the first ends in **both** messages, each gap is0..8, offsets differ by at most1, and at leastone source label occurs in both maps. Every such pair is included once; there is no plaintext lookup, nearest-pair selection or tuning.

* **S1** pools agreeing arrows divided by shared source labels over those pairs. Each label counts once per pair; reuse across pairs is allowed. Zero denominator gives a stored missing value.
* **S2** sums equal ciphertext outputs at matching positions for the32positions immediately **after** the first differing position of every pair with a nonempty shared prefix. The first mismatch is excluded; stop at the shorter message's end. Isolated equalities count. This identity-map companion does not require a nonidentity detected passage.

Missing raw values remain missing and supply effective0 to nonnegative reference quantiles; a missing test value can never reject. All64 packets stay in power denominators. Select by the fraction of m8 packets **strictly above** the full sample's upper95% point (inverse empirical CDF, rank61of64), with S1 winning ties. A separate mandatory gate requires at leasthalf the m8 packets to have an S1 qualifying pair even if S2 wins. Thus S2 cannot bypass the requested cross-break availability test.

Exact step76 totalEye(.6) supplies the default plants, with four forced copies at lags30/35, the unchanged opening tree,12% substitution continuation and nine pinned books. Step82 independent physical deck emit/decode loops are reused; m16 changes only the m argument to the unchanged key factory. Full remains its separate historical XGAK prior, not a proved limiting prior of finite m. Trial/key namespace43,000,000 is fresh and disjoint from reused receipts, with source-paired laws and32EN/32FI per law, allnine books. The predeclared second source arm is step77's cheap no-copy adapter P.source(trial,0), retaining its manufactured continuation. No source, key or packet was replaced.

[ORACLES.json](../results/map_continuity_20261029/ORACLES.json) passes exact relation S1=1, a one-letter-shift S1=1, rejection of offset difference2 and gap9, missing-pair handling, and an identity-return count of3. In256 uniformly random relation permutations,61of4608 shared arrows agree: **1.3238%**, near the1/83 chance mean **1.2048%**. These are hand-supplied map/relation oracles; they do not claim that the maximal-window detector would split every exact relation into two passages.

## Pilot A — selection and mandatory stop

| Statistic | Full upper95% point | m8 hits /64; power | m16 hits /64; power |
| --- | ---: | ---: | ---: |
| S1 shared-arrow agreement | 0 | 2/64; **3.125%** | 0/64; **0%** |
| S2 prefix identity returns | 27 | 64/64; **100%** | 64/64; **100%** |

| Law | Packets with qualifying segment pairs | Rate | S1 missing |
| --- | ---: | ---: | ---: |
| m8 | 3/64 | **4.6875%** | 61/64 |
| m16 | 0/64 | **0%** | 64/64 |
| full | 0/64 | **0%** | 64/64 |

S2 wins the selection pilot, but the study **stops because3is below32**, not because S2 lacks apparent separation from full. Its effective5th/median/95th percentiles are149/222/318 for m8,55/95/163 for m16, and7/12/27 for full. Those selected pilot values are descriptive and cannot replace independent confirmation. As steps80–81 showed, selection samples can overstate power. The source's forced repeats often have offset changes greater than1; this rule deliberately does not broaden its gap or offset criteria after seeing scarcity.

[PILOT_A.json](../results/map_continuity_20261029/PILOT_A.json) contains all denominators and quantiles; [PILOT_VALUES.tsv](../results/map_continuity_20261029/PILOT_VALUES.tsv) retains compact per-packet results. [QUALIFYING_PAIRS.json](../results/map_continuity_20261029/QUALIFYING_PAIRS.json) lists every eligible synthetic pair and its value. Correlated arrows, message pairs and segments are not treated as independent packets.

## Stopped stages and interpretation

Pilot B default-arm and no-copy-arm powers are **unavailable, not zero**. Neither400-per-law references nor64/128-packet descriptive T_v2 cohorts were generated. No Eye value, per-pair B/C or E1/W1 value, or rank againstfull/m8/m16/T_v2 was computed. [STAGE_STATUS.json](../results/map_continuity_20261029/STAGE_STATUS.json) records these stops explicitly. The single primary test would have been the selected Eye value abovefull, with inclusive upper add-one p and cutoff.05; the nominal smallest reference p would have been1/401. No such p exists in this run.

The result measures the scarcity of **ciphertext-detectable** re-convergence configurations under this frozen nine-book source and detector. It does not establish that plaintext breaks or shared continuations are intrinsically rare, does not exclude any of the three cipher mechanisms, and does not identify mixing strength or deduced key bits. The strong prefix-only pilot suggests a separate question, but earns no Eye access through the failed gate.

## Validation, preservation and delivery

All **192 packets**, **197,184 characters**, supplied-key roundtrip with **zero adjacent doubles**. Every law uses64distinct keys and32EN/32FI; allnine books are present and ciphertext laws share identical source hashes. [COHORT_AUDIT.json](../results/map_continuity_20261029/COHORT_AUDIT.json) records allocation. Independent Python code rebuilds partial maps **from ciphertext positions**, checks their stored arrows, enumerates qualifying pairs with independently expressed inequalities, and recomputes both frozen candidates on16seeded random packets: **80field checks, zero differences**. See [VALIDATION.json](../results/map_continuity_20261029/VALIDATION.json). Reused encoders/detector/source/key factories are intentionally shared, not newly claimed independent; the new statistic's replay is independent.

One controller plus one single-thread Node child is used, with UV/V8/numerical pools capped to1; allchildren are awaited. Initial syntax compilation created one cache file under scripts/__pycache__; it was moved into this task's ignored generated/cache before any research run, and production writes stay in task-owned generated storage. No other clone was read or written. No private fixture, scratch traversal, historical plaintext answer, game/save data, login, download/install, contact, external research post, other-process intervention, settings or power/event logs were accessed. AGENTS.md, imported code and historical receipts are unchanged. The98%-plus-certified-equivalence owner recovery gate remains unchanged and receives zero credit.

Pending idea rows are folded and deleted when present, the daily summary has five full plain-English sentences, and the existing mixing-strength research-map node is updated. [CHECKS.json](../results/map_continuity_20261029/CHECKS.json) records map build/tests and staged artifact checks. Arrays remain ignored, with exact size/hash commitments in [GENERATED_MANIFEST.json](../results/map_continuity_20261029/GENERATED_MANIFEST.json) and [reproduction commands](../results/map_continuity_20261029/REPRODUCE.md). Final Git delivery remains inside the same three-hour cap.

NEXT: {NEXT}
'''
    (ROOT/'notes/MAP_CONTINUITY_20261029.md').write_text(report)
    (OUT/'REPRODUCE.md').write_text('''# Reproduce the stopped map-continuity pilot

Use Python3.12 and Node with the delivered sources and the nine exact public books pinned in PROTOCOL.json. No new package is needed. All source/key/detector reuse is explicit in the protocol. This run's protocol and SHA are immutable historical receipts: archive this task output directory before a rerun, then initialize a new output directory/clock with the current UTC start and matching budget. Do not overwrite the original receipts or imported history. The historical script start is fixed and must be prospectively re-anchored for a later-date rerun.

From the repository root, using the owner venv:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/map_continuity_20261029.py init
/Users/vycdev/eyeloop/venv/bin/python -B scripts/map_continuity_20261029.py A
/Users/vycdev/eyeloop/venv/bin/python -B scripts/map_continuity_20261029.py validate
/Users/vycdev/eyeloop/venv/bin/python -B scripts/map_continuity_delivery_20261029.py prepare
/Users/vycdev/eyeloop/venv/bin/python -B scripts/map_continuity_delivery_20261029.py supplemental_validation
/Users/vycdev/eyeloop/venv/bin/python -B scripts/build_research_map.py
node --single-threaded --v8-pool-size=1 tests/test_research_map.cjs
/Users/vycdev/eyeloop/venv/bin/python -B scripts/check_artifact_budget.py
```

The delivered scientific path stops after PilotA. Do not execute B/references/eye: the frozen qualification gate failed. The unexecuted conditional helpers are not part of the reproduced result. `prepare` writes compact receipts/report/ledger/map and is one-time only; repeating it duplicates ledger history. The original arrays are generated/A_packets.jsonl and remain ignored. Validation seed202610290835 chooses16packets without replacement from the completed cohorts. Each packet's fields include source/key hashes and all detector passage arrows; the retained TSV needs no plaintext/key arrays. Numeric threads and Node pools are capped by the controller, which waits for every child.
''')
    ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();pending=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'));folded=[]
    # Allow retrying delivery after an interrupted write, without duplicate rows.
    if old.startswith('On October 29, 2026, we tested whether nearby repeated passages'):
        old=old.split('## Previous daily summary and ledger\n\n',1)[1]
    for p in pending:old+='\n'+p.read_text().strip()+'\n';folded.append(M.pin(str(p.relative_to(ROOT))));p.unlink()
    daily=['On October 29, 2026, we tested whether nearby repeated passages preserve the same symbol mapping across a short break.','Only three of sixty-four artificial packets with eight swaps contained a usable passage pair, and none did with sixteen swaps or full mixing.','A separate count of matching symbols after a shared beginning separated both swap models from full mixing in all sixty-four examples, but this first sample does not confirm that result.','The required passage availability check failed, so we stopped before the second sample and made no new measurement on the Eye messages.','All 192 artificial packets decoded correctly with their supplied keys, no readable Eye text appeared, and the next task is to test whether the simpler matching count can distinguish eight swaps from sixteen.']
    section='''## Map continuity across a break — October 29, 2026

Owner/orchestrator Tier1, step83/lane1. [Report](MAP_CONTINUITY_20261029.md); [summary](../results/map_continuity_20261029/SUMMARY.json). No new Eye value/read, readable Eye text, fitting, SIGNAL or recovery-gate credit.

| Date / tier / ID | Hypothesis and expected observation | Test | Result and numerical receipt | Limits |
| --- | --- | --- | --- | --- |
| 2026-10-29 / Tier1 / MC-oracles | A preserved relation gives agreement1, random relations agree at chance, and one-position shifts remain eligible. | Freeze S1/S2, G8/offset1; exact/shift/random/identity/missing controls. | NOTHING / PASS: exact1;shift1;random61/4608=.013238 vs1/83;identity3;offset2/gap9excluded. | Hand relation maps; shared detector/source/key priors retained. |
| 2026-10-29 / Tier1 / MC-crossbreak | Eye-length detected nearby segments supply enough map comparisons to separate m8 from full. | Fresh64/law m8/m16/full; default totalEye; all missing retained. | NOTHING / STOP: qualifying3/64m8,0/64m16,0/64full;S1 powers2/64=3.125%,0/64. | 3<32mandatory qualification gate;too few detected configurations under frozen source,not mechanism exclusion. |
| 2026-10-29 / Tier1 / MC-prefix | Prefix identity returns retain sparse-action continuity. | Same PilotA;32positions after first mismatch;strictlyabovefull95point27;choosehighestm8power. | UNCLEAR / S2 SELECTED:64/64m8 and64/64m16;medians222/95/full12. | Qualification gate stillfails;PilotB default/no-copy,refs,T_v2andEyeNOT_RUN;nofullrejectionorm8/m16disfavour. |
| 2026-10-29 / Tier1 / MC-validation | Independent reconstruction reproduces new statistics and packet validity. | Rebuild arrowsfromciphertext/pairconditions inPython;seeded16sample;allroundtrips. | NOTHING / PASS:80fieldchecks0differences;192packets/197184chars;0doubles. | Synthetic supplied keys only;zeroowner-gatecredit. |

'''
    ledger.write_text('\n'.join(daily)+'\n\n'+section+'NEXT: '+NEXT+'\n\n## Previous daily summary and ledger\n\n'+old)
    mp=ROOT/'data/research-map.json';data=json.loads(mp.read_text());n=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue')
    n['description']+=' Step83 freezes cross-break map agreement and prefix identity returns, with a mandatory detected-pair availability gate before independent confirmation or any Eye statistic.'
    n['entryCondition']+=' Owner authorizes synthetic m8/m16/full continuity pilots and exactly one deterministic Eye statistic only after both gates pass.'
    n['rule']+=' Map continuity: G8,offsetdifference<=1,bothmessagesordered/disjoint,sharedlabels;S1pooledarrowagreement,S2identityreturnsnext32afterfirstfork;64/lawAselectbym8power;>=80%powerAND>=32/64m8qualifyingbeforeB;64/law/default+nocopyBmustboth>=80%;then400/lawandoneEyeupperfullrank.'
    n['observed']+=' Step83:qualifyingm8 3/64(4.6875%),m16/full0/64;S1powers3.125%/0%;S2selectedpowers100%/100%,full95=27,medians222/95/12. MandatoryqualificationFAIL3<32;PilotB/references/T_v2/EyeNOT_RUN. 192roundtrips/197184chars,0doubles;independent16packets/80fields0differences. No readable Eye text.'
    n['limits']+=' Cross-break scarcity is detector/source conditional,not proof of rare plaintext reconvergence or exclusion of m8/m16/full. Selected prefix pilot cannot bypass qualification stop;fresh default/no-copy powers and Eye values/ranks unavailable,not zero. No parameter narrowing,fullrejection or modeldisfavour follows.'
    n['next']=NEXT
    n['revisitWhen']+=' New owner direction isolates the prefix-only statistic and independently confirms source-robust discrimination;do not loosen failed cross-break thresholds posthoc.'
    n['evidence'] += [dict(path='notes/MAP_CONTINUITY_20261029.md',label='Cross-break availability stop and prefix identity-return selection pilot'),dict(path='results/map_continuity_20261029/SUMMARY.json',label='Compact map-continuity results and explicit unrun stages')]
    mp.write_text(json.dumps(data,indent=2)+'\n')
    M.save('HOUSEKEEPING.json',dict(folded_pending=folded,pending_count=len(folded),daily_summary_sentences=5,map_node='fingerprint-catalogue',AGENTS_unchanged=True))
    manifests=[]
    for p in sorted(GEN.rglob('*')):
        if p.is_file():manifests.append(M.pin(str(p.relative_to(ROOT))))
    M.save('GENERATED_MANIFEST.json',dict(files=manifests,total_bytes=sum(p['bytes'] for p in manifests),scope='Only task-owned generated subtree; ignored packet arrays and cache; no historical/truth/scratch traversal'))
    M.save('PROVENANCE.json',dict(protocol_sha256=protocolsha,frozen_code_preserved=True,source_books=M.read('PROTOCOL.json')['source']['books'],delivery_code=M.pin('scripts/map_continuity_delivery_20261029.py'),scientific_reuse='step82 codecs,step76 totalEye,iteration58 detector,nine pinned books; m16 only changesm',Eye_reads=0,historical_answer_access=False,resource_limit='onecontroller+onesinglethreadchild,alljoined',setup_deviation='py_compile syntax check briefly created scripts/__pycache__/map_continuity_20261029.cpython-312.pyc; moved to generated/cache before plants; no historical cache altered'))
    M.clock('Stage5 report ledger map checkpoint')
def supplemental_validation():
    M.verify();M.clock('Stage5 positive-case validation before')
    rows=[json.loads(x) for x in (GEN/'A_packets.jsonl').read_text().splitlines()]
    checks=[]
    for p in rows:
        if not p['values']['pairs']:continue
        v=M.independent(p)
        assert all(v[k]==p['values'][k] for k in ['S1','S2','agree','shared'])
        assert v['pairs']==len(p['values']['pairs'])
        checks.append(dict(law=p['law'],trial=p['trial'],**v))
    assert len(checks)==3
    M.save('VALIDATION_SUPPLEMENT.json',dict(verdict='PASS',reason='The mandated uniformly random16packet sample happened to contain0nonmissing S1cases; independently verify all3positive cases as an additional branch check, without new draws or statistic changes.',additional_packets=3,additional_field_checks=15,checks=checks,missing_cases_in_random_sample=16,model_or_Eye_conclusion_changed=False))
    note=ROOT/'notes/MAP_CONTINUITY_20261029.md';text=note.read_text();anchor='Reused encoders/detector/source/key factories are intentionally shared, not newly claimed independent; the new statistic\'s replay is independent.'
    text=text.replace(anchor,anchor+' The mandated random sample happened to contain no nonmissing S1 cases, so [supplemental validation](../results/map_continuity_20261029/VALIDATION_SUPPLEMENT.json) additionally checks all three qualifying packets independently: 15 more field checks, zero differences. This uses existing packets only and changes no selection or gate.')
    note.write_text(text)
    reproduce=OUT/'REPRODUCE.md';r=reproduce.read_text()
    command='/Users/vycdev/eyeloop/venv/bin/python -B scripts/map_continuity_delivery_20261029.py supplemental_validation'
    if command not in r:r=r.replace('/Users/vycdev/eyeloop/venv/bin/python -B scripts/build_research_map.py',command+'\n/Users/vycdev/eyeloop/venv/bin/python -B scripts/build_research_map.py')
    reproduce.write_text(r)
    p=M.read('PROVENANCE.json');p['delivery_code']=M.pin('scripts/map_continuity_delivery_20261029.py');M.save('PROVENANCE.json',p)
    M.clock('Stage5 positive-case validation checkpoint')
if __name__=='__main__':globals()[sys.argv[1]]()
