"""Compact delivery, ledger rows, generated manifest and stage checkpoint."""
from m97_1149_common import *
def main():
    clock('stage6_close_before');kill=read(R/'KILL_TABLE1149.json');replay=read(R/'SEED_REPLAY1149.json');assert replay['status']=='PASS'
    assert read(R/'F_WITNESS_REPLAY1149.json')['witnesses']==15
    numerical=read(R/'NUMERICAL_PINS1149.json');assert all(pin(p['path'])==p for p in numerical['files'])
    rows=kill['rows'];assert len(rows)==16 and not kill['admitted']
    manifest=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    write(R/'GENERATED_MANIFEST1149.json',dict(files=manifest,bytes=sum(p['bytes'] for p in manifest),regeneration='/Users/vycdev/eyeloop/venv/bin/python scripts/m97_1149_regenerate.py --replay',dependencies='Python3.12standard library, Apple clang++C++17, node for research-map checks. No installation or fresh public download was needed.',sources='Exact copied public normalizedTRAIN11/TRAIN84hashes inPROPOSALS1149. At the delivered commit, retained source files are verified; missing owned copies are rebuilt from the two exact public training paths.',qualification='Scientific development packets regenerate byte-identically; compiled libraries and timestamped logs are platform/run artifacts. Quarantined incomplete attempts are historical debugging evidence, excluded from scientific credit, with their hashes retained.'))
    res=read(R/'RESERVATIONS1149.json');disclosure=read(R/'DEVELOPMENT_DISCLOSURES1149.json')
    lines=[]
    for r in rows:
        witnesses=sum(c['status']=='WITNESS' for c in r['cases'])
        fails=', '.join(r['kill'])
        lines.append(f'|{r["id"]}|{witnesses}/{len(r["cases"])}|{fails}|')
    table='\n'.join(lines)
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
    report=f"""# Marathon 97 — barely touched puzzle families, step 1149

No readable Eye text appeared. **16 proposals, five unused personas, nine scoped new complete rules, zero admitted, zero powered and zero gated.** Fifteen fixed source/design contracts failed synthetic admission. The remaining uncharted difference code can emit at most **53 labels**, whereas the public puzzle fact requires 83. The explicit Stage 2 stop rule skipped Stages 3–5: **zero Eye imports, freezes, decode routes, legality calls or first deaths**. Random first-death bands are not applicable and none is borrowed from 1146.

Start **2026-11-06T22:11:52Z**. Closeout-ready snapshot **{now.isoformat()}**, **{elapsed:.3f} conservative elapsed/awake seconds** against the 12,600 second cap; final Git delivery follows under the same clock. Stage 0 finished at 214.838 seconds, Stage 1 at 465.522 seconds, corrected admission at 1009.942 seconds and the Stage 2 checkpoint at 1097.428 seconds. Each executed principal stage was committed and pushed; concurrent push rejections were resolved by pull/rebase. No new AGENTS section was added.

## Proposals and actual admission

The five reasoning perspectives of one executor were a phyllotaxis botanist, quasar microlensing analyst, cuneiform ration-tablet accountant, reversible logic circuit synthesist and phonotactic syllabification researcher. Their occupation stems have zero hits in the prior named persona catalogues, marathon notes, ledger and map; Marathons 89–96 are included explicitly. No subagents were used. NEW means a complete local mechanism absent from the reviewed implementations, not invention of Feistel networks, cellular automata or nomenclators. The three homophonic rules, both scheduled alphabets, public cyclic addresses and differences are conservatively extensions. Genuine pair/vector Feistel blocks differ from the static rank-bank construction in step 1103.

The proposals cover disjoint homophones, greedy whole-word/bigram nomenclators, linear and cubic Trithemius schedules, two/three-round pair Feistel and four-cell vector Feistel, field-valued linear and nonlinear reversible cellular streams, binary rule 30, public word-residue streams and public homophonic addresses. None takes the reserved fractionation, Hill, unknown-bank plaintext-clock or compression-first families. Fixed public body charts are disclosed inherited machinery, not claimed new mechanisms or independently paid dials.

The ordered chain is the 83-label bound, an exact unary F existence witness, the unchanged labelling-invariant source screen and copy-transport test, applicable ordered CORESCREEN2 cores, MASKSAT1133, the committed opening tree and COUNTGATE1141. **All 15 eligible designs have literal supplied-key F witnesses. All stop at the source screen; the difference code stops at the preceding label bound.** Later screens are explicitly NOT_REACHED, not implicit passes. The public opening/copy/mask facts enter synthetic source joins only; no numeric Eye packet is reconstructed. The historical affine-naming core menu is not applied to arbitrary permutations or round-function keys.

|Design|Complete source witnesses / attempts|Stopping reasons|
|---|---:|---|
{table}

T_LINEAR has 78 noncommuting comparisons in one development packet, below the frozen requirement of 119; the other has 342. Both have all 83 labels, and their flatness scores are 148.496592 and 140.414800. Its failure concerns this fixed source prior, not the whole key space. N_BIGRAM has flatness scores of 213.312561 and 248.549172 against the fixed limit of 180. No threshold, key or source was redrawn to rescue a design.

## Source law and counting scope

Admission openly reused the public TRAIN11 and TRAIN84 texts. Each design draws one key per seed, 1149010000 or 1149010001, and uses the first 12,000 normalized characters. The finite seeded offset traversal joins verbatim windows under the published opening forks, copy spans and equality mask. It tests legal greedy tokenization, declared source inequalities, ciphertext forks/mask and absence of adjacent doubles. It does not select windows using recovery, language score, flatness, detected passages or key-domain size. Artificial joins, imposed copies and key-dependent no-double conditioning are explicit priors.

There are **30 attempts: {replay['complete_source_witnesses']} complete packets and {replay['finite_empty_domains']} finite empty greedy-window domains**. An empty domain proves no offset completes that particular fixed greedy prefix. It does not search all prefixes, all prose or the whole cipher family. Neither these failures nor the statistical source screen exclude the broad Feistel, cellular, book, homophonic or nomenclator classes. Nomenclators use 1,027 cipher tokens with variable expanded character lengths; tokens are not counted as recovered plaintext characters.

The supplementary count diagnostics give nominal key bits, honest all-text alias bounds and exact finite projection formulas for nonconstant reach. They earn **zero admission credit**, since the ordered chain had already stopped. Unreachable first-round Feistel entries do not add distinct-function entropy. Greedy tokens are not assumed to be 83 independent next choices, reversible cellular states are not assumed observable, public-book offsets are not assumed distinct, and block reach is never averaged. The conditional requirements for exact unknown-key consumers, six exhaustive packets, two independently proved UNSAT faults, disabled-mechanism mutants and 64+64 random bands were not reached. Fixed-key controls do not substitute for them. No missing implementation, external-data blocker, solver wall or queued recovery arm is claimed.

## Verification and disclosures

All **96 complete fixed-key source packets / 6,144 encodings** agree with separate forward and supplied-key inverse implementations. Two noncanonical token-split faults expose the disabled canonicality check. Exhausting 729 source pairs independently verifies the 53 difference residues. These validate encoders, not unknown-key recovery. All 15 unary F witnesses are independently replayed as full-length synthetic messages; the wide Feistel fallback needs its unstated zero-filled suffix, now made explicit in the checked proof receipt. This repairs a witness serialization gap without changing a model, glyph value or verdict.

Seed replay rebuilds all 30 development attempts, including the 19 finite failures. It verifies **{replay['reencrypted_units']:,} source/cipher units** across the 11 complete packets by independent forward and inverse replay. The independent and frozen passage detectors agree on **{replay['independently_compared_detector_hits']} ordered hits and transport maps**. Eleven global glyph renamings leave every source-screen metric unchanged. All 15 historical pins, the owner gate and frozen numerical code pins remain unchanged. No owner-gate plants or strict recovery nulls were generated, and there are no returned recovery keys or readable-null claims.

Two development harness defects were corrected before scientific credit: partial homophone tapes initially used current prefix sizes instead of fixed body offsets, and greedy token joins lacked explicit retokenization checks. Derived cellular streams were also cached without changing their values. Initial partial outputs are quarantined, hashed and uncredited. An attempted own-helper stop through pgrep failed because the sandbox lacks its process service; a dependent restart briefly overlapped two own numerical helpers. **Both sessions were interrupted and returned 130. The overlap is conservatively bounded by 60 seconds and violated the one-worker instruction during setup.** Corrected admission, controls and replay ran serially. No other process was identified or touched.

The committed administrative audit covers **{len(res['covered_steps'])}/{len(res['required_steps'])} namespaces**, with {res['records']} records and {res['unique_blobs']} unique blobs, including read-only reservations from the two running lanes. Missing/protected namespaces are {res['missing_or_protected_steps']}; unavailable or uncommitted reservations provide no freshness assurance. No fresh books were drawn. Lane 1 folded the two specified pending ledgers, added the audit and current rows, and updated README and the research map. The running pending files and all other-clone files were untouched.

No raw or cached Eye packet was read or hashed. No private fixture, historical Eye answer, long-job output, game, save, login, external research post, contact, installation, unrelated-process intervention, system/power setting or event log was accessed. Network use was authorized Git delivery only. All task, temporary and cache writes stay in this repository; generated bulk is ignored and hashed.

Receipts: [proposals](../results/marathon97_1149_20261106/PROPOSALS1149.json), [novelty](../results/marathon97_1149_20261106/NOVELTY1149.json), [kill table](../results/marathon97_1149_20261106/KILL_TABLE1149.json), [counts](../results/marathon97_1149_20261106/COUNT_DIAGNOSTICS1149.json), [controls](../results/marathon97_1149_20261106/ENCODER_CONTROLS1149.json), [replay](../results/marathon97_1149_20261106/SEED_REPLAY1149.json), [stage disposition](../results/marathon97_1149_20261106/STAGE_DISPOSITION1149.json), [disclosures](../results/marathon97_1149_20261106/DEVELOPMENT_DISCLOSURES1149.json), [manifest](../results/marathon97_1149_20261106/GENERATED_MANIFEST1149.json).

NEXT: Derive exact opening-boundary constraints for the frozen two-round Feistel design and build a block-aware verbatim-prose constructor on synthetic data before any new admission attempt.
"""
    (ROOT/'notes/MARATHON97_20261106.md').write_text(report)
    ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text()
    summary='''<!-- BEGIN_DAILY_STEP1149 -->
## Daily summary — November 6, 2026, step 1149

We tested sixteen proposals from several cipher families that earlier runs had barely explored.
Fifteen failed the fixed prose and pattern checks, while the difference code could produce only fifty-three of the required eighty-three symbols.
None qualified for recovery tests or a run on the real messages.
The encoder checks passed, the two pending surveys were folded into the shared record, and no readable Eye text appeared.
The next task is to construct prose tests that respect the opening boundaries of the two-round block cipher.
<!-- END_DAILY_STEP1149 -->'''
    text=re.sub(r'<!-- BEGIN_DAILY_STEP1149 -->.*?<!-- END_DAILY_STEP1149 -->',lambda _:summary,text,flags=re.S)
    detail=['<!-- BEGIN_STEP1149 -->','## Step 1149 — Marathon 97, barely touched cipher families','','|Tier / ID|Hypothesis and exact test|Result and scope|','|---|---|---|']
    for r in rows:
        status='NOTHING / scoped support refutation' if r['id']=='D_DIFFERENCE' else 'UNCLEAR / fixed source contract rejected'
        witness=sum(c['status']=='WITNESS' for c in r['cases'])
        detail.append(f'|1 / 1149-{r["id"]}|Frozen mechanism from the reviewed 16-proposal catalogue; label bound, literal F witness, then unchanged source and passage screen.|{status}; {witness}/{len(r["cases"])} complete development packets; stopping reasons: {", ".join(r["kill"])}. Later screens not reached. [Report](MARATHON97_20261106.md).|')
    detail += [f'|1 / 1149-CONTROLS|Check every encoder independently and replay all fixed source draws without redrawing keys.|PASS: 96 complete fixed-key packets / 6,144 encodings; 30 source replays, 11 complete / 19 finite greedy failures; {replay["reencrypted_units"]:,} reencrypted units and {replay["independently_compared_detector_hits"]} exact detector-hit comparisons. No unknown-key or gate credit.|','|1 / 1149-CLOSE|Require admission before pilots, owner gates or a pushed Eye freeze.|0 admitted / 0 powered / 0 gated / 0 Eye routes or first deaths. Stages 3–5 skipped by the explicit Stage 2 rule; no readable Eye text. Two harness defects corrected; brief two-helper setup overlap stopped, quarantined and disclosed.|','', 'NEXT: Derive opening-boundary constraints and a block-aware public-prose constructor for the frozen two-round Feistel design, using synthetic data only.','<!-- END_STEP1149 -->']
    text+='\n'+'\n'.join(detail)+'\n';ledger.write_text(text)
    (ROOT/'README.md').write_text('''# Noita Eye Messages

**Step 1149: no readable Eye text; the real messages stayed unopened.**

Marathon 97 tested 16 proposals across barely explored cipher families. Fifteen failed their frozen synthetic source tests; the difference code can emit only 53 of the required 83 symbols. Zero designs were admitted, so pilots, recovery gates and Eye runs were skipped. All 6,144 fixed-key encoder checks and 30 source replays passed. A brief worker-overlap incident was stopped and documented.

The shared ledger now includes steps 1143, 1145, 1146 and 1149. These source-test failures leave the broader cipher families open.

[Current report](notes/MARATHON97_20261106.md) · [Kill table](results/marathon97_1149_20261106/KILL_TABLE1149.json) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

NEXT: Build a block-aware synthetic prose constructor for the frozen two-round Feistel design.
''')
    data=read(ROOT/'data/research-map.json');root=data['nodes'][0]
    root['observed']+=' Marathon97 step1149:16 proposals /9 scoped new /0 admitted;15 fixed source contracts fail, difference support<=53. No pilot, gate or Eye run; broad cipher families remain open. Encoder6144 and source30 replays pass; brief own-worker overlap disclosed.'
    root['next']='Derive exact opening-boundary constraints and a block-aware verbatim-prose constructor for the frozen two-round Feistel design on synthetic data before any new admission attempt.'
    write(ROOT/'data/research-map.json',data)
    clock('stage6_close_ready',proposals=16,admitted=0,powered=0,gated=0,Eye_routes=0)
    write(R/'CLOSEOUT1149.json',dict(status='COMPLETE_ZERO_ADMISSION_BRANCH',start_utc=START.isoformat(),closeout_ready_utc=now.isoformat(),awake_upper_bound_seconds=elapsed,hard_cap_seconds=12600,proposals=16,new_complete=9,admitted=0,powered=0,gated=0,Eye_imports=0,Eye_verdicts=[],first_deaths=None,random_bands=None,readable_Eye_text=False,worker_incident=disclosure['process_incident'],report=pin(ROOT/'notes/MARATHON97_20261106.md')))
    checkpoint('stage6 replay manifest ledger map and final closeout',ledger=True)
if __name__=='__main__':main()
