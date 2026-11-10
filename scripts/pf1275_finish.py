"""Close the failed development gate; no fitting and no shared-ledger edits."""
from pf1275_common import *
import importlib.metadata
def main():
    elapsed=clock('closeout',True);dev=read(R/'DEV.json');assert not dev['gate_passes'],'PASS_REQUIRES_FRESH_LADDER'
    assert read(R/'REPLAY.json')['status']=='PASS'
    anatomy=read(R/'ANATOMY.json');fi=next(v for v in anatomy['rows'] if v['language']=='FI')
    r=read(R/'REPLAY.json');depths=[v['contradiction']['body_depth'] for v in read(R/'STAGE0.json')['result']['perturbed_moves']]
    code=[pin(v) for v in sorted((ROOT/'scripts').glob('pf1275_*.py'))]
    warnings=[dict(tag=c['tag'],unsupported_interrupt_warnings=(ROOT/c['log']['path']).read_text().count('NotImplementedError:')) for c in dev['calls']]
    dump('FINAL',dict(utc=utc(),elapsed_charged_awake_seconds=elapsed,start=START.isoformat(),deadline=DEADLINE.isoformat(),development_prefix_certificates=1,development_full_recoveries=0,plants=2,partial_finnish_suffix_correct=61,partial_suffix_decoded=61,suffix_total=261,lowest_passing_rung=None,fresh_ladder='NOT_RUN_DEVELOPMENT_GATE_CLOSED',cohort='NOT_RUN_DEVELOPMENT_GATE_CLOSED',prefix_ambiguity_lower_bound=9,prefix_ambiguity_unresolved_remaining=17,code=code,runtime_versions={k:importlib.metadata.version(k) for k in ('numpy','python-sat')},warnings=warnings,timer_scope='Pinned CaDiCaL interrupt callback is unsupported; normal per-round checks ended both children before the900s outer controller limit; every child reaped. No warning is treated as rejection.',no_eye_input=True,no_gate_credit=True,no_shared_ledger_edits=True,all_children_reaped=r['all_children_reaped'],min_free_bytes_before_solver=r['minimum_free_bytes_before_solver']))
    report='''# TCPREFIX — step 1275, lane 2

**Short Finnish practice-text fragments appeared, but complete recovery failed: 0/2 development plants pass.** Truncating the known prefixes produces **1/2 legal prefix certificates**. The Finnish key decodes **61/61 attempted suffix letters correctly**, out of 261 missing letters, before a contradiction. Exact extension then caps; English never certifies its prefix. The fewest known letters sufficient for recovery remains unestablished. These are already graded development plants, with no owner recovery-gate credit.

|75% development plant|Prefix certificate / seconds|Moved-row top-1 / top-5|Suffix result|Inclusive call seconds|
|---|---|---|---|---|
|EN|No; CAPPED / 829.84|8/102; 47/102|Not attempted: prefix failed|830.07|
|FI|Yes / 231.71|71/102; 73/102|61/261 correct before stopping; all 61 decoded cells correct; no full certificate|875.87|

Moved-row scores are soft-table diagnostics against planted off-diagonal rows. FI's legal prefix key also agrees on 71/102 planted moved rows. Its prefix certificate finishes within600s; neither complete call recovers a full text within600s or900s. The inclusive budget is900s/plant: at most840s for prefix fitting, at most30s for ambiguity queries, and remaining time for extension, with output reserves.

The FI contradiction is at zero-based cell **(3,90)**,15 positions beyond that message's prefix: glyph read site50 is outside the letter bank. There is **one initial forward contradiction, zero core backtracks and1,337 extension refinement rounds**. Post-seal inverse-path diagnosis first differs at prior letter position25: **d(70)=68** in the prefix key versus70 in the plant. The prefix key differs in nine moves, all on rows unqueried by the planted prefix paths. Independently replayed, single-letter alternatives certify at least **nine ambiguous moves: b,c,d,f,g,q,w,x,z**; b/d occur in the prefixes, the other seven do not. EN lacks q. The bounded solver proves no variable move uniquely pinned: nine FI ambiguities are proved post-seal, while the other17 remain unresolved. These witness checks use evaluator answers descriptively and do not improve or regrade the frozen recovery pipeline.

The 1256 and1270 receipts contain no prior truncated-prefix certificate:1256 used full supplied text or full ciphertext with missing text;1270 jointly fitted missing letters. This run feeds only **766 known letters and766 glyphs** to pinned1256 soft tables, legal top8/beam64 rounding and pinned1245 exact completion. Exactly360 tie relations fit wholly inside those prefixes. A certified key then drives a literal deck decoder. On no-emission, broken-tie or absent-prefix-letter events, the extension uses exact1245 with candidate action rows and decoded suffix letters as retractable assumptions; only affected, unproved moves are released. Read positions remain the fixed model bank. No soft suffix posterior is used.

Checks pass: **10/10 known-key round trips,10,270 characters;2,610/2,610 suffix letters**;10/10 single-move perturbations detected at body depths **'''+','.join(map(str,depths))+'''** (zero-based; five no-emission/five prefix mismatch);two fault injections rejected. All66 legal six-card candidates give identical independent certificate sets, containing one key; the reduced exact extension succeeds. Frozen pins, sealed output hashes and input-only replay pass. Fresh75%,50%,25%,10% ladder rungs, untied ablation and four-plant cohort are **not run: the required development gate is0/2**. This is a capped recovery failure, not a cipher-family rejection.

**Tracked numbers:**1249 TC/K0 narrow law (identity/3-cycle/two swaps); card names supplied; lowest passing known-letter counts: **none**; tested counts/message **[73,76,87,75,102,92,88,89,84]**, total766; selected S3 branch **(6,70),(7,83)** only, full486 background/copy relations and360 retained in prefix;900s inclusive/plant. No width or shared-base model.

For the eyes, no letter is known: shared openings and copies supply equalities rather than766 named letters, and card names are also not supplied. Therefore even the positive Finnish prefix component does not establish an Eye decoder or authorize an actual-input run. No Eye input was read, hashed or fitted; no new cipher SIGNAL or readable Eye text appeared.

Start **2026-11-10T20:11:43Z**, deadline23:11:43Z; nonsleeping-Mac UTC elapsed is charged as awake. Initial free disk15.30GiB; all child launches exceed6GiB. One solver worker at a time; all three children reaped. The pinned CaDiCaL timer logs unsupported-interrupt warnings; normal time checks ended both calls before the outer900s hard limit. No settings, other processes or shared ledgers were changed. Compact receipts: `results/tcprefix_1275_20261110/`; bulk: `generated/pf1275/`; replay: `python -B scripts/pf1275_replay.py`.

NEXT: Build exact completion of unqueried action rows for certified prefix keys, starting with the Finnish d move, while preserving prefix-implied rows.
'''
    (ROOT/'notes/TCPREFIX_20261110.md').write_text(report)
    pending='''# Step1275 — TCPREFIX, lane2

Short Finnish practice-text fragments were recovered after certifying a key from known prefixes, but neither development plant reached complete legal recovery. The next task is to complete only the unqueried action rows while preserving what the prefix already forces.

|Tier|Hypothesis and expected observation|Test|Result|
|---|---|---|---|
|1|Known prefixes alone determine enough legal TC/K0 moves for exact forward continuation.|Pinned1256 whole-prefix fit then literal decoder and retractable1245 extension; supplied names; selected repaired S3 branch only.|UNCLEAR: EN prefix0/1 at829.84s; FI prefix1/1 at231.71s,61/61 attempted suffix letters correct before(3,90),0/2 full recoveries; calls830.07/875.87s under900s; fresh ladder/cohort gated off.|

Numerical line: known/message[73,76,87,75,102,92,88,89,84]=766;261 missing; prefix360 ties/full486 relations;9 FI move ambiguities certified post-seal,17 unresolved; supplied-key checks10/10 and2,610/2,610 suffix characters;two faults rejected;no Eye fit or owner-gate credit.

Report: [TCPREFIX_20261110.md](../TCPREFIX_20261110.md). Receipts: `results/tcprefix_1275_20261110/`. CAPPED is UNKNOWN for family exclusion. No shared ledger/map files edited.

NEXT: Build exact completion of unqueried action rows for certified prefix keys, starting with the Finnish d move, while preserving prefix-implied rows.
'''
    (ROOT/'notes/pending/step1275_IDEAS_ROWS.md').write_text(pending)
    checkpoint('CLOSEOUT',status='DONE',full_recoveries=0,plants=2)
    print('CLOSEOUT',round(elapsed,3),'seconds',flush=True)
if __name__=='__main__':main()
