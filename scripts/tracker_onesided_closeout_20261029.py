"""Deliver the completed frozen power stop; never open an Eye packet."""
from tracker_onesided_kill_20261029 import *

NEXT = 'Calibrate a repeat-map discriminator between m8 and full XGAK on fresh synthetic packets, without Eye access.'


def pct(v):
    return f'{100*v:.3f}%'


def run():
    elapsed = clock('before report, ledger and map closeout')
    p = frozen()
    a, b, eye, val = [read(n) for n in ['PILOT_A.json','PILOT_B.json','EYE_RESULT.json','VALIDATION.json']]
    assert a['chosen']=='S2' and b['status']=='FAIL_STOP_NO_EYE'
    assert eye['status']=='NOT_COMPUTED' and val['status']=='PASS'
    assert not (GEN/'eye_packet.json').exists() and not (GEN/'reference_packets.jsonl').exists()
    pending = sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'))
    folds = [(q, q.read_text()) for q in pending]
    chosen = next(t for t in a['comparisons'] if t['statistic']==a['chosen'])
    pa, pb = a['tracker_map_purity'], b['tracker_map_purity']
    summary = dict(status='TOO_WEAK_AT_EYE_LENGTH', chosen_statistic='S2',
        definition='V / number of unordered map pairs sharing a nonidentity arrow;0if no such pairs',
        pilot_a=a, pilot_b=b, Eye=eye, validation=val,
        tracker_pooled_map_purity=dict(pure=pa['pure']+pb['pure'], eligible=pa['eligible']+pb['eligible'],
            fraction=(pa['pure']+pb['pure'])/(pa['eligible']+pb['eligible'])),
        no_readable_Eye_text=True, tracker_cyclic_subline='CLOSED: power stop, not family rejection',
        report_checkpoint_charged_seconds=elapsed, NEXT=NEXT)
    put('SUMMARY.json', summary)
    table = '\n'.join(f"| {t['statistic']} | {pct(t['powers']['m8'])} | {pct(t['powers']['full'])} | {pct(t['minimum_power'])} |" for t in a['comparisons'])
    report = f'''# Tracker one-sided kill test — October 29, 2026

No readable Eye text appeared. **S2 was selected, but fresh confirmation is too weak at eye length**: power is **{pct(b['powers']['m8'])} against m8 and {pct(b['powers']['full'])} against full XGAK**, below the required 80% minimum. **The tracker cyclic sub-line closes. No Eye value, rank or REJECTED/COMPATIBLE verdict was computed.** The power stop does not exclude the tracker model.

## Scope, freeze and clock

Owner/orchestrator Tier1, three-hour measured awake cap including delivery. Conservative start **2026-10-29T08:35:43Z**. Charge the greater of UTC elapsed and the same venv-Python monotonic elapsed plus its initial charge; the owner declares this Mac never sleeps. The interruption is fully charged, not subtracted. Report checkpoint **{elapsed:.3f} seconds**; checks/Git continue on the same clock. [Clock](../results/tracker_onesided_kill_20261029/CLOCK.jsonl), [base](../results/tracker_onesided_kill_20261029/CLOCK_BASE.json).

Isolated branch `{p['branch']}`, launch `{p['launch_commit'][:8]}`. Protocol frozen **{p['frozen_utc']}**, before any new plant. [PROTOCOL.json](../results/tracker_onesided_kill_20261029/PROTOCOL.json) SHA256 **`{sha(OUT/'PROTOCOL.json')}`**. New trial bases 36000000/36100000, disjoint from step 80's 35000000/35100000 and each other; no pilot or confirmation packet from step80 was reused for selection. The nine named book hashes, `totalEye(.6)`, forced 30/35 lags, resets/opening tree, encoder/key priors and iteration 58 detector are unchanged. `full` denotes the separately pinned full-XGAK prior, not a proved infinite-m endpoint. No card cohort is rerun in this task.

Stages1–3 are synthetic only. Published all-nine card, PMG-powers/F3 and earlier reports are prior knowledge; no fresh target holdout is claimed. No source/key-law tuning, packet replacement or passage-threshold change. The initial shell did not expose the unqualified `python` command; all actual Python execution uses `/Users/vycdev/eyeloop/venv/bin/python` explicitly. No package installation or source download was needed.

## Stage1: exactly three candidate statistics

Every map uses the canonical detector orientation i<j and discards the first 8 aligned positions before collapsing repeated arrows. Unchanged V sums, over unordered map pairs, common-domain disagreements triggered by any shared nonidentity arrow, plus starts at which both compositions exist and differ. This is a necessary-condition obstruction proxy, not a minimum deletion count or sufficient common-cycle test.

- **S1:** unchanged V.
- **S2:** V divided by the number of map pairs sharing at least one nonidentity arrow, with 0 when this denominator is0. Exact fractions are used for comparisons and ties; a zero denominator overrides even a positive commutator contribution.
- **S3:** V only on passages with at least 20 positions remaining after the 8-position trim (original length>=28). The detector itself is unchanged.

The primary asks whether a target is **above** T_v2. Inclusive add-one rank is `(1 + #reference >= target)/401`, rejection strictly below .05, attainable floor **1/401=.002493766**. There is one primary comparison and no multiplicity correction. At n400, rejection occurs for at most 19 inclusive upper-tail reference hits. T_v4 is secondary/descriptive only and is not generated unless the Eye gate passes.

[Oracles](../results/tracker_onesided_kill_20261029/ORACLES.json) all pass: unchanged V=0/2/165; S2's three triggered pairs give 4/3; S2=0 with no triggered pair even when V=1; S3 excludes 19-position tails and includes 20-position tails with score 2. Another 256 artificial map cases give 768 independent scalar recomputations and 768 label-renaming checks; five intrinsic-purity hand controls pass. Every oracle ran before the first plant.

## Stage2: fresh PilotA selection

Fresh 64 packets per T_v2/m8/full,32 EN / 32 FI each, identical source hashes per trial. Power follows step80's empirical plug-in scheme for **one independent deck packet** against 400 iid T_v2 reference draws. For each target value x, integrate `BinomCDF(19;400, fraction(T_v2>=x))`; average over the 64 target values. This integrates reference-count variation, not uncertainty in the 64-packet empirical distribution; these are not population power guarantees or two-sample significance tests.

| Statistic | m8 power | full power | Minimum |
| --- | ---: | ---: | ---: |
{table}

**Choose S2**, highest minimum **{pct(chosen['minimum_power'])}**, above the 60% selection gate. Ties were frozen to S1,S2,S3 order; no tie occurred. Selection is sealed in [PILOT_A.json](../results/tracker_onesided_kill_20261029/PILOT_A.json) before PilotB generation. [Compact PilotA values](../results/tracker_onesided_kill_20261029/PILOT_A_VALUES.json).

T_v2 supplied-key map purity is **{pa['pure']}/{pa['eligible']}={pct(pa['fraction'])}** eligible passage tails. These maps are checked against powers of the **same planted 83-cycle**, using supplied output-labelling coordinates. Seven packets have no eligible passages. Individual passage counts are correlated within packets and are not independent sample sizes.

## Stage3: fresh PilotB confirmation and stop

A second fresh 64 packets per law,32 EN / 32 FI and source-paired, evaluates **S2 only**. No retrospective S1/S3 confirmation or reselection occurs.

| Statistic | m8 power | full power | Minimum | Gate |
| --- | ---: | ---: | ---: | --- |
| S2 | {pct(b['powers']['m8'])} | {pct(b['powers']['full'])} | {pct(b['minimum_power'])} | FAIL: required>=80% |

The result is **too weak at eye length**. The lower confirmation power, especially against m8, demonstrates the importance of the independent gate after selection. It does not identify the source of sampling variability or prove the models equivalent. Descriptively **{b['tracker_zero_packets']}/64={pct(b['tracker_zero_fraction'])}** T_v2 packets have S2=0.

T_v2 supplied-key purity is **{pb['pure']}/{pb['eligible']}={pct(pb['fraction'])}**; eight packets have no eligible tails. Pooled across the two independent pilots, **{pa['pure']+pb['pure']}/{pa['eligible']+pb['eligible']}={pct(summary['tracker_pooled_map_purity']['fraction'])}**. [PilotB](../results/tracker_onesided_kill_20261029/PILOT_B.json), [compact values](../results/tracker_onesided_kill_20261029/PILOT_B_VALUES.json).

An additional descriptive, key-free **single-map extendability** check gives 1220/1243 in PilotA  and 1292/1297 in PilotB. Because 83 is prime, an identity restriction or an injective partial map without any closed cycle shorter than 83 extends to a power of some 83-cycle. Different maps may require different cycles, so this check is much weaker than supplied-key/common-cycle purity. The frozen prospective Eye-purity adapter would use this key-free check, with that limitation explicit, rather than fit a cycle key. It was not invoked.

## Stage4: forbidden by the power gate

**NOT_COMPUTED.** No Eye input, cached Eye packet, historical map or raw Eye hash was read or computed. The adapter was never launched, and the prospective fresh 400-per-law references were not generated. Eye value, own map purity, one-sided p and descriptive ranks are unavailable. No REJECTED/COMPATIBLE verdict is assigned; a failed power pilot is neither verdict. [Stop receipt](../results/tracker_onesided_kill_20261029/EYE_RESULT.json).

## Stage5: independent validation and preservation

All **384 supplied-key packet roundtrips /394,368 characters** pass; every packet has **0 adjacent doubles**. An independent fixed 83-label scalar implementation recomputes S2 on **all 192 Pilot B packets**, using separate array maps and loops, with exact rational equality. Source pairing, language balance, unique key hashes within each law, disjoint trial ranges and all source/code pins pass. Four direct finite binomial sums agree within 2.23e-16. [Validation](../results/tracker_onesided_kill_20261029/VALIDATION.json), [source audit](../results/tracker_onesided_kill_20261029/SOURCE_AUDIT.json).

The unchanged synthetic detector audit is rerun with its sole output redirected to this task's receipt, preserving the historical file. Its independent brute-force windows, inverse and relabelling checks are recorded in [DETECTOR_CONTROLS.json](../results/tracker_onesided_kill_20261029/DETECTOR_CONTROLS.json). Research-map build/tests and the staged artifact budget are recorded in CHECKS.json after closeout.

The result is conditional on nine books and the manufactured copying/source law. Conditional tracker synchronization and incidental detected passages prevent treating V as a universal tracker invariant. No readable Eye text, fitted unknown key/plaintext, recovery-gate credit, cipher SIGNAL or Tier 2 promotion. The 98% plus proven-equivalence owner gate and AGENTS.md are unchanged.

No private fixture/historical plaintext answer, scratch traversal, game/saves/login, contact/external research post, unrelated-process intervention, global software, system/power setting or power/event log access. All task/temp/cache/bulk writes are repository-local. One sequential controller and one single-threaded Node child, pools 1, no subagents/busy waits; all helpers awaited. Pending idea rows are folded/deleted if present; IDEAS receives five plain-English daily sentences and Tier1rows. The existing fingerprint map node is updated. [Reproduction](../results/tracker_onesided_kill_20261029/REPRODUCE.md), [generated manifest](../results/tracker_onesided_kill_20261029/GENERATED_MANIFEST.json).

NEXT: {NEXT}
'''
    (ROOT/'notes/TRACKER_ONESIDED_KILL_20261029.md').write_text(report)
    daily = f'''On October 29, 2026, we tested three ways to measure inconsistencies between repeated artificial passages.
The normalized measure performed best in the first sample, with estimated detection powers of 91.49 percent and 84.37 percent against the two deck models.
A second independent sample reduced those powers to 58.35 percent and 77.84 percent, so the required reliability check failed.
About half of the eligible tracker passage tails followed the planted circular ordering, and all 384 artificial packets decoded correctly with their supplied keys.
No readable Eye text appeared, no Eye measurement was made, and this circular-order testing line is now closed while a different comparison between the two deck models remains a possible next task.
'''
    ledger = f'''
## Tracker one-sided kill test — October 29, 2026

Owner/orchestrator Tier1. [Report](TRACKER_ONESIDED_KILL_20261029.md); [summary](../results/tracker_onesided_kill_20261029/SUMMARY.json). No readable Eye text, Eye access or unknown-key fit.

| Date / tier / ID | Hypothesis and expected observation | Test | Result and numerical receipt | Limits |
| --- | --- | --- | --- | --- |
| 2026-10-29 / Tier1 / TOS-oracles | Powers of a common cycle give zero obstructions; normalization and length selection are exact. | Pre-plant freeze of exactly S1/S2/S3; V0/2/165, S2ratio/zero denominator, S3length27/28 and independent label controls. | NOTHING / PASS: five new hand oracles,768independent and768relabelling checks. | Necessary proxy; no Eye use. |
| 2026-10-29 / Tier1 / TOS-selection | One-sided normalization may yield a powerful single-packet tracker/deck test. | Fresh64each T_v2/m8/full; empirical400-reference upper-rank power; choose highest minimum. | UNCLEAR / SELECT S2: m8 power={chosen['powers']['m8']:.9f}, full power={chosen['powers']['full']:.9f}; supplied-key map purity622/1243. | Selection pilot only, not population power; no historical packets reused. |
| 2026-10-29 / Tier1 / TOS-confirm | Selected S2 reaches>=80% power against both deck laws. | Independent64per law; chosen S2only; same one-sided integration. | NOTHING / FAIL: m8 power={b['powers']['m8']:.9f}, full power={b['powers']['full']:.9f}; zero13/64; purity648/1297;384roundtrips,0doubles. | Too weak at eye length; tracker cyclic sub-line CLOSED; Eye NOT_COMPUTED. No model rejection or compatibility verdict. |

NEXT: {NEXT}

'''
    ideas = ROOT/'notes/IDEAS.md'
    original = ideas.read_text()
    folded = ''.join('\n'+text+'\n' for _, text in folds)
    ideas.write_text(daily+ledger+folded+'## Previous daily summary and ledger\n\n'+original)
    for q, _ in folds:
        q.unlink()
    put('HOUSEKEEPING.json', dict(pending_rows_folded=[str(q.relative_to(ROOT)) for q,_ in folds],
        pending_rows_remaining=[], daily_summary_sentences=5, Tier1_rows=3, AGENTS_growth=False))
    path = ROOT/'data/research-map.json'
    data = json.loads(path.read_text())
    node = next(q for q in data['nodes'] if q['id']=='fingerprint-catalogue')
    node['description'] += ' Owner-requested one-sided retry freezes three statistics and independently confirms the selected normalization before any Eye access.'
    node['entryCondition'] += ' Owner authorizes one primary upper-tail T_v2 comparison after independent selection/confirmation; failed80%confirmation closes the tracker cyclic sub-line.'
    node['observed'] += f" One-sided tracker retry: S2selected PilotA m8/full powers{chosen['powers']['m8']:.6f}/{chosen['powers']['full']:.6f}; fresh PilotB{b['powers']['m8']:.6f}/{b['powers']['full']:.6f},min<.80. Too weak at eye length; cyclic sub-line CLOSED. True-cycle tail purity622/1243and648/1297;384 supplied-key roundtrips/394368characters,0doubles;192independent PilotB scores. Eye NOT_COMPUTED; no readable text."
    node['limits'] += ' One-sided retry uses64-packet empirical plug-in distributions, not population power guarantees. Independent confirmation failure forbids Eye score/ranks and is not model rejection or compatibility. Intrinsic per-map extendability is weaker than a shared supplied-key cycle. No post-confirmation reselection.'
    node['next'] = NEXT
    node['evidence'].extend([
        dict(path='notes/TRACKER_ONESIDED_KILL_20261029.md',label='One-sided tracker retry and independent power stop'),
        dict(path='results/tracker_onesided_kill_20261029/SUMMARY.json',label='Selected statistic, fresh powers and no-Eye stop')])
    path.write_text(json.dumps(data,indent=2)+'\n')
    cmd='/Users/vycdev/eyeloop/venv/bin/python'
    reproduce = f'''# Reproduction

Run in a clean isolated checkout at the reported launch commit plus these task scripts. Keep the nine exact public source paths in PROTOCOL.json available read-only under `/Users/vycdev/code/NoitaEyePuzzle`; NOITA_DATA_ROOT points there. Dependencies: Python3.12/scipy, Node; no new package installation. Set PYTHONDONTWRITEBYTECODE=1 and all numerical/UV pools 1. Create task-local generated/tmp,cache,logs and a CLOCK_BASE.json with current UTC/monotonic base before commands. Never overwrite this run's receipts or rerun the Eye adapter.

```sh
{cmd} scripts/tracker_onesided_kill_20261029.py stage1
{cmd} scripts/tracker_onesided_kill_20261029.py stage2
{cmd} scripts/tracker_onesided_kill_20261029.py stage3
{cmd} scripts/tracker_onesided_kill_20261029.py stage4
{cmd} scripts/tracker_onesided_kill_20261029.py validate
{cmd} scripts/tracker_onesided_closeout_20261029.py run
{cmd} scripts/build_research_map.py
node tests/test_research_map.cjs
{cmd} scripts/check_artifact_budget.py
```

The frozen trial bases are36000000(PilotA),36100000(PilotB),36200000(prospective reference; not run). balanced() fixes32 EN / 32 FI per64-law arm; packet source/key RNG functions are unchanged imports pinned in the protocol. Jobs, packet arrays and exact source/key hashes regenerate deterministically. No step80 packet is an input. stage4 writes NOT_COMPUTED on this measured gate failure. Historical artifacts must be left untouched; regeneration belongs in a separate task-local output path.

For the detector audit, run the unchanged `scripts/isomorph_selection_matched_controls_20261028.cjs` with fs.writeFileSync redirected ONLY from its exact historical DETECTOR_CONTROLS.json destination to this task's DETECTOR_CONTROLS.json; reject every other write. This reruns128artificial packets and brute-force/inverse/renaming checks without Eye access or historical receipt mutation. The one-sided closeout script intentionally asserts this run's measured stop; a future scientific task needs a new protocol/trial range, not an overwritten receipt.

Bulk lives only under ignored generated/ and is committed by SHA/size manifest, not payload. No target packet is generated or hashed. All children are sequential and awaited; no persistent helper remains.
'''
    (OUT/'REPRODUCE.md').write_text(reproduce)
    generated = [dict(path=str(q.relative_to(ROOT)),bytes=q.stat().st_size,sha256=sha(q))
                 for q in sorted(GEN.rglob('*')) if q.is_file()]
    put('GENERATED_MANIFEST.json',dict(files=generated,files_count=len(generated),
        total_bytes=sum(q['bytes'] for q in generated),Eye_payloads=0,
        regeneration='REPRODUCE.md and frozen PROTOCOL.json trial IDs/source-code pins'))
    clock('report, ledger, housekeeping and research-map edits checkpoint')


if __name__=='__main__':
    globals()[sys.argv[1]]()
