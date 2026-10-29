"""Render compact step105 receipts without rerunning experiments."""
import datetime as dt, hashlib, json, math, platform, subprocess, sys
from pathlib import Path
OUT=Path(__file__).resolve().parent; ROOT=OUT.parents[1]; GEN=OUT/'generated'
sys.dont_write_bytecode=True
sys.path.insert(0,str(OUT))
from run import clock, verify
def read(n):return json.loads((OUT/n).read_text())
def save(n,x):(OUT/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def fmt(x):return f'{x:.6g}' if isinstance(x,float) else str(x)
def polish(s):
    replacements={'step105':'step 105','Step105':'Step 105','lane2':'lane 2','Tier1':'Tier 1','cap12,600':'cap 12,600','pools1':'pools = 1','Namespace105000000':'Namespace 105000000','steps76–104':'steps 76–104','retains876':'retains 876','to59259':'to 59,259','to280663':'to 280,663','is32.509':'is 32.509','published32.509':'published 32.509','step102':'step 102','is5.33e-15':'is 5.33e-15','has256':'has 256','step98':'step 98','and41':'and 41','about.520':'about .520','after16/20':'after 16/20','Pilot64':'Pilot 64','plus64':'plus 64','halfEN/halfFI':'half English/half Finnish','same9':'same 9','all36':'all 36','admitted5':'admitted 5','cap8':'cap 8','than8':'than 8','selected2':'selected 2','statistics7/250':'statistics 7/250','in≥26/256':'in ≥26/256','central95%':'central 95%','central95[':'central 95% [','median-':'median −','all256':'all 256','in254':'in 254','and254':'and 254','/2,218,320':'/ 2,218,320','pass32':'pass 32','/32,864':'/ 32,864','difference2.91':'difference 2.91','the9':'the 9','Stage0':'Stage 0','iteration58':'iteration 58','|12 frozen':'| 12 frozen',';64 pilot,128 screen,256 fresh':' ; 64 pilot, 128 screen, 256 fresh','screen5':'screen 5','confirm2':'confirm 2','generated2160':'generated 2,160','independent32':'independent 32','Recompute256':'Recompute 256','equality254':'equality 254','hits254':'hits 254','median6849':'median 6849'}
    for old,new in replacements.items():s=s.replace(old,new)
    return s
def main():
    clock('Delivery before manifest and report'); p=verify(); e=read('EYE_SPLIT.json');d=read('DISCRIMINATOR.json');a=read('PILOT.json');s=read('SCREEN.json');c=read('CONFIRM.json');v=read('VALIDATION.json');t=read('TB_CHECK.json');l=read('LOBO.json')
    detector=read('TB_DETECTOR.json')
    assert detector['all_saved_masks_match_local_detector']
    t['fresh_local_detector_replay']=dict(n=detector['packets'],all_masks_byte_identical=True,empty_masks=detector['empty_masks'])
    t['changed_packets']=[json.loads(s) for s in (GEN/'TB_check_rows.jsonl').open() if (lambda r:r['T_b']!=r['T_bc'])(json.loads(s))]
    t['explanation']='The bc passage mask is correctly applied and independently recreated. 254 of256 packets have no passage mask and identical Tb/Tbc; two packets change. Those two changes leave the averaged middle ranks128/129 and nearest-rank central95 endpoints7/250 unchanged, producing identical reported medians6849.606689734717 and intervals. No CODE ISSUE.'
    save('TB_CHECK.json',t)
    v['strength0_control_packets']=144
    save('VALIDATION.json',v)
    files=[]
    for f in sorted(GEN.rglob('*')):
        if f.is_file():files.append(dict(path=str(f.relative_to(ROOT)),bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
    save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(f['bytes'] for f in files),generated_utc=dt.datetime.now(dt.timezone.utc).isoformat()))
    p0=41/83;ur=41*math.exp(.22)/(41*math.exp(.22)+42*math.exp(-.22))
    save('CALIBRATION.json',dict(method='Analytic synthetic occupancy toy frozen before any new plant; no empirical tuning',p0=p0,UR_favorite_mass=ur,Ha={str(x):p0/(1-x*(1-p0)) for x in [.1,.2,.4]},Hb={str(m):{str(w):p0+(1-math.exp(-2*m/83))*(1/(1+math.exp(-(math.log(p0/(1-p0))+w)))-p0) for w in [.4,.8,1.6]} for m in [16,20]},limitation='These are refreshed-site toy calculations, not an exact equilibrium derivation for the carried hybrids; measured favorite fractions appear in PILOT/SCREEN/CONFIRM.'))
    top=[]
    for h in ['Ha','Hb']:
        top.append(h+': '+', '.join(f'm{m} '+('PASS' if a['top_strength_pass'][f'{h}-m{m}'] else 'FAIL') for m in [16,20]))
    text=[
    '# Static label bias versus carried continuation — October 29, 2026',
    '',
    f'**No readable Eye plaintext appeared. Hybrid frozen reading: {c["overall_reading"]}. C6 discriminator: {d["reading"]}.** This is a synthetic mechanism study; no Eye key fit, unknown-key recovery, recovery-gate credit or cipher SIGNAL is claimed.',
    '',
    f'Owner/orchestrator step105, lane2, Tier1. Start **{p["start_utc"]}**, hard cap12,600 measured awake seconds, including closeout. The protocol sealed at **{p["frozen_utc"]}**, before new plants and before the authorised Eye computation; SHA256 `{(OUT/"PROTOCOL.sha256").read_text().strip()}`. [CLOCK.jsonl](../results/static_label_bias_20261029/CLOCK.jsonl) records checks before and checkpoints after stages. One Python controller and one awaited single-thread Node child, numerical pools1; no agents or remaining helper processes. Namespace105000000 is disjoint from steps76–104.',
    '',
    '## The authorised Eye split and saved discriminator',
    '',
    f'The fixed clusters are {{E1,W1,E2}}, {{W2,W3}}, {{E3}}, {{E4,W4,E5}}. The b mask retains876 positions. Within pair-length products sum to{p["lambda_denominator_within"]}, cross products to{p["lambda_numerator_cross"]}; λ={p["lambda"]:.12f}. For each pair, C6 contribution is `(166·dot(c_i,c_j)−2n_i n_j)/876`. X is `C6_x−λ·C6_in`.',
    '',
    f'Exactly one authorised raw Eye read gives **C6_in={e["C6_in"]:.12f}, C6_x={e["C6_x"]:.12f}, X={e["X"]:.12f}**. Their C6 sum is{e["C6"]:.12f}, reproducing published32.5091324. Maximum difference from step102 per-pair values is{e["step102_max_pair_error"]:.3g}. No Eye b, S2, detector output, off-diagonal returns, plaintext or key search was computed. Published step102 receipt metadata was inspected/pinned during preparation; raw Eye access and this new split followed sealing.',
    '',
    f'**Binding power result: {"PASS" if d["power_pass"] else "FAIL — TOO WEAK"}.** Every saved cohort has256 plants, with no replacement. Because the binding test failed, no Eye rank, static-like containment or continuation-like containment is interpreted.',
    '',
    '| UR versus cohort | all n | all AUC | all MW p | b-selected n | selected AUC | selected MW p |',
    '| --- | ---: | ---: | ---: | ---: | ---: | ---: |']
    for k,q in d['power'].items():
        x,y=q['all'],q['b_selected'];text.append(f'| {k} | {x["n_a"]}/{x["n_b"]} | {fmt(x.get("AUC"))} | {fmt(x.get("p"))} | {y["n_a"]}/{y["n_b"]} | {fmt(y.get("AUC"))} | {fmt(y.get("p"))} |')
    text+=['','The selected subset uses b≥110.904 only. Tests require UR greater than each m cohort at one-sided MW p<.01 and AUC≥.75, both unselected and selected. Pooled comparisons use every available m8/m16 plant; individual cohorts are additionally binding. The independent step98 source differs at opening forks and stays separately labelled. The primary historical m8/m16 tests already fail, so this conservative extension does not change the reading. All m12/m20, SR and C3-16 distributions are retained in [DISCRIMINATOR.json](../results/static_label_bias_20261029/DISCRIMINATOR.json).','',
    '## Decodable hybrids and frozen strengths','',
    'Both hybrids use the unchanged arm-A source, same m-deck initial key and41 keyed favourite labels, with m16/m20. The original accepted m-transposition transcript is recreated and checked against every factory action. State and causal randomness reset identically per message; no message identity enters the update. An injective read bank and a deterministic last-label guard ensure no adjacent doubles while preserving every opening relation. Strength zero reproduces the original m-deck ciphertext exactly. These are causal decoder-known interventions, not claims of a simple historical hand cipher.','',
    '* **Ha, weak anchoring:** after the original action, select favourite labels that would leave the read bank, each with probability a, then restore selected old read sites by exact swaps. Strengths a=.1,.2,.4.',
    '* **Hb, biased drift:** after the common shuffle S, retain each transposition left site and choose its partner with weight exp(wΔ), where Δ is the change in favourite occupancy of read sites. A coupled quantile recovers the original partner exactly at w=0. Strengths w=.4,.8,1.6. This preserves the original factory at zero; the conditioned base transcript means this is not an exact Gibbs sampler.','',
    'Strengths were fixed using a synthetic refreshed-site occupancy toy, without plant outcomes or Eye geometry. Ha spans favourite mass about.520–.619 versus UR .602; Hb brackets weak-to-UR-scale occupancy after16/20 swaps. [CALIBRATION.json](../results/static_label_bias_20261029/CALIBRATION.json) gives the arithmetic and its limits. No empirical strength tuning occurred.','',
    '## Pilot, screen and confirmation','',
    'Pilot64 per cell plus64 strength-zero controls per m; all fresh stages are halfEN/halfFI across the same9 pinned books. Every generated packet is checked with the supplied key, exact Eye lengths, all36 opening relations and zero doubles. The pilot gate requires both b and C6 to rise at one-sided p<.01 at a top strength. '+ '; '.join(top)+'.','',
    '| Pilot cell | b median | C6 median | S2 median | corner | triple | b MW p | C6 MW p |',
    '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for k,z in a['cells'].items():
        q=a['tests'].get(k,{});text.append(f'| {k} | {fmt(z["b"]["median"])} | {fmt(z["C6"]["median"])} | {fmt(z["S2"]["median"])} | {z["corner"]["k"]}/64 | {z["triple"]["k"]}/64 | {fmt(q.get("b",{}).get("p"))} | {fmt(q.get("C6",{}).get("p"))} |')
    text+=['',f'The frozen eligibility rule admitted{len(a["eligible"])} cells to the screen (cap8). Each eligible strength must pass both pilot MW tests and belong to a hybrid/m group whose top strength passes. If more than8 qualify, weaker levels come first, then Ha/Hb, then m16/m20.','',
    '| Screen cell | corner /128 | triple /128 | S2 median [central95] | promoted |',
    '| --- | ---: | ---: | --- | --- |']
    for k,z in s['cells'].items():text.append(f'| {k} | {z["corner"]["k"]} | {z["triple"]["k"]} | {fmt(z["S2"]["median"])} {z["S2"]["central95"]} | {z["PROMOTE"]} |')
    text+=['',f'Confirmation selected{len(c["cells"])} cells by descending screen triple count, then weaker level, Ha/Hb and m16/m20. Promotion requires corner≥6/128 or triple≥4/128 and zero doubles. Pilot and screen observations never count toward confirmation.','',
    '| Confirm cell | corner /256 | triple /256 | S2 median [central95] | card pass | JOINT | reading |',
    '| --- | ---: | ---: | --- | --- | --- | --- |']
    for k,z in c['cells'].items():text.append(f'| {k} | {z["corner"]["k"]} | {z["triple"]["k"]} | {fmt(z["S2"]["median"])} {z["S2"]["central95"]} | {z["card"]["pass"]} | {z["JOINT"]} | {z["reading"]} |')
    text+=['','The full card uses unchanged scalar order statistics7/250 and requires each structure item in≥26/256 plants. JOINT also requires S2=66 inside its central95%. CORNER LEAD additionally needs corner≥13/256 and triple≥5/256. Otherwise NONE means every screened cell has corner≤5/128; remaining outcomes are WEAK. Counts have exact equal-tail Clopper–Pearson95 intervals in the JSON receipts.','']
    for k,z in c['cells'].items():
        text += [f'**{k}:** card failures `{z["card"]["failed"]}`. X median{fmt(z["X"]["median"])} and central95{z["X"]["central95"]}; Eye X descriptive containment={z["X"]["inside"]}. This does not override the failed discriminator power gate. LOBO b flips={l[k]["b_flips"]}/9 and JOINT flips={l[k]["JOINT_flips"]}/9.','',
        '| Language | n | corner | triple | S2 median | card pass | JOINT |','| --- | ---: | ---: | ---: | ---: | --- | --- |']
        for lang,q in z['per_language'].items():text.append(f'| {lang} | {q["n"]} | {q["corner"]["k"]} | {q["triple"]["k"]} | {fmt(q["S2"]["median"])} | {q["card"]["pass"]} | {q["JOINT"]} |')
        text.append('')
    text += ['## UR T_b/T_bc red-team receipt','',
    f'**{t["reading"]}.** Recomputed all256 saved UR confirmation packets using this clone’s unchanged scorer and an independent masked adjacent-pair counter. Saved scores match exactly. T_b median={fmt(t["T_b"]["median"])} with central95{t["T_b"]["central95"]}; T_bc median={fmt(t["T_bc"]["median"])} with central95{t["T_bc"]["central95"]}. The scores are identical packet by packet in{t["identical_per_packet"]}/256; retained pair counts coincide in{t["identical_pair_mask_counts"]}/256, and{t["packets_without_detector_hits"]}/256 have no detector hits. The bc mask is applied; equality is explained by these mask receipts, not by an omitted bc operation. [TB_CHECK.json](../results/static_label_bias_20261029/TB_CHECK.json).','',
    '## Validation, scope and reproduction','',
    f'**PASS:** {v["all_generated_packets"]} generated packets /{v["roundtrip_characters"]:,} supplied-key roundtrip characters, zero doubles and all36 opening relationships. Independent Python scatter decoding and direct b/C6/split/S2 rescoring pass{v["independent_packets"]} selected synthetic packets /{v["independent_characters"]:,} characters, maximum scalar difference{v["max_scalar_error"]:.3g}. All frozen input/code pins remain unchanged. The independent decoder separately recreates the causal RNG, physical scatter updates, anchors and biased-partner selection. [VALIDATION.json](../results/static_label_bias_20261029/VALIDATION.json).','',
    'Only the9 previously pinned public books were used; no download, installation, private fixture/historical answer access, game/saves/login, external message/post, other-process intervention or settings/power/event-log access occurred. The only new Eye computation was the frozen Stage0 split; no Eye key fit or recovery attempt occurred. No shared ledger/map/script or other clone was modified. Bulk packets, keys, plaintext, scores and logs stay under the ignored task-local generated directory, with hashes in GENERATED_MANIFEST.json. PROVENANCE.json pins exact consumed research inputs; package/runtime versions are in REPRODUCE.md.','',
    'This experiment closes only these two hybrid laws at their three fixed strengths and m16/m20 under the pinned arm-A source. Failed card/power gates do not exclude all static bias, all carried-state ciphers or the Eye model family.','',
    'Single proposed next task, requiring new direction: test a two-class deck with fixed per-letter permutations and biased read-bank occupancy. Its purpose is to preserve permutation-based structure while introducing a static marginal preference; it was not started here.','']
    text += [f'The small red-team supplement also recreated every UR passage mask with the current local iteration58 detector: {detector["packets"]}/256 byte-identical masks, {detector["empty_masks"]}/256 empty. See TB_DETECTOR.json.','',
    'Implementation correction: the frozen confirmation command generated and fully scored all 512 packets, then failed while grouping dictionary-valued book metadata for LOBO. A separate aggregation-only adapter groups by book.id and resumes from the sealed scores. The original frozen code, all packets and all scores remain unchanged; no plants, scores, thresholds or selection were replaced. IMPLEMENTATION_CORRECTION.json records the exception and score seal.','']
    text.insert(4,'The two confirmed biased-drift cells pass all six scalar intervals and S2 containment, while every structure item has 0/256 successes. The combination therefore reaches the numerical corner frequently without meeting JOINT: Hb-m20 has 174 corner / 144 triple hits and Hb-m16 has 98 / 68, each out of 256.\n')
    text += ['The UR masks change only two packets, leaving the averaged middle ranks 128/129 and central 95% endpoint ranks 7/250 unchanged. This accounts for the equal medians and intervals.','']
    (ROOT/'notes/STATIC_LABEL_BIAS_20261029.md').write_text(polish('\n'.join(text)).rstrip()+'\n')
    summary=f'The Eye’s fixed C6 split was reproduced, but the proposed static-versus-continuation statistic failed its required power check and could not classify the Eye. The two decodable hybrid sweeps finished with the frozen reading {c["overall_reading"]}; no readable Eye text appeared, and the UR pair-mask check reported {t["reading"]}.'
    pending='\n'.join(['# Step105 lane2 pending Tier1 rows','',summary,'','| Idea | Hypothesis / expected observation | Test | Result | Numerical receipt |','| --- | --- | --- | --- | --- |',
    f'| Static label geometry | Static bias has higher cross-versus-within C6 than carried continuation | Saved m8/m12/m16/m20, UR/SR and C3-16; frozen X with b-selected power gate | UNCLEAR: {d["reading"]} | Eye in={fmt(e["C6_in"])}; cross={fmt(e["C6_x"])}; X={fmt(e["X"])}; pooled all AUC m8={fmt(d["power"]["pooled-m8"]["all"]["AUC"])} m16={fmt(d["power"]["pooled-m16"]["all"]["AUC"])} |',
    f'| Weak static preference plus finite-m deck | Retain structure/S2 while raising b and C6 |12 frozen hybrid cells;64 pilot,128 screen,256 fresh confirmation | UNCLEAR: {c["overall_reading"]}; no cipher SIGNAL | screen{len(s["cells"])}; confirm{len(c["cells"])}; all generated{v["all_generated_packets"]}; independent{v["independent_packets"]} |',
    f'| UR pair-mask audit | Equal T_b/T_bc may reflect identical masks | Recompute256 saved packets with local card scorer and independent counters | NOTHING: {t["reading"]} | per-packet equality{t["identical_per_packet"]}/256, no detector hits{t["packets_without_detector_hits"]}/256, median{fmt(t["T_b"]["median"])} |','',
    'Exact report: notes/STATIC_LABEL_BIAS_20261029.md; receipts: results/static_label_bias_20261029/. No ledger/map build or edits from this side lane.'])
    pending += '\nConfirmed Hb-m20: corner 174/256, triple 144/256, S2 median 36; Hb-m16: 98/256, 68/256, S2 median 46. Both pass every scalar interval and S2 containment; all six structure counts are 0/256 and JOINT fails.\n'
    (ROOT/'notes/pending/step105_IDEAS_ROWS.md').write_text(polish(pending).rstrip()+'\n')
    import numpy,scipy
    versions=dict(python=sys.version,numpy=numpy.__version__,scipy=scipy.__version__,node=subprocess.check_output(['node','--version'],text=True).strip(),platform=platform.platform())
    provenance=read('PROVENANCE.json');provenance['runtime']=versions;provenance['source_git_revision']=subprocess.check_output(['git','rev-parse','HEAD'],text=True,cwd=ROOT).strip();save('PROVENANCE.json',provenance)
    repro=['# Reproduce step105','',f'Original start: {p["start_utc"]}; protocol SHA `{(OUT/"PROTOCOL.sha256").read_text().strip()}`.','',
    'Run from this lane’s repository with Python at `/Users/vycdev/eyeloop/venv/bin/python`, Node on PATH and the exact read-only input paths pinned in PROTOCOL.json. Use a clean task output directory for a full replay: writers use exclusive creation and will preserve existing outputs by failing. Preserve the frozen protocol bytes and verify all pins before generation. A fresh authorised run would use a new namespace; do not present reseeded plants as this frozen run.','',
    'Original stage commands (sequential, one controller plus one Node child):','',
    '```sh','python -B results/static_label_bias_20261029/run.py freeze','python -B results/static_label_bias_20261029/run.py eye','python -B results/static_label_bias_20261029/run.py discriminator','python -B results/static_label_bias_20261029/run.py pilot','python -B results/static_label_bias_20261029/run.py screen','python -B results/static_label_bias_20261029/run.py confirm','python -B results/static_label_bias_20261029/run.py tbcheck','python -B results/static_label_bias_20261029/run.py validation','python -B results/static_label_bias_20261029/deliver.py','```','',
    'The Eye command is the sole originally authorised new Eye computation; it must not be rerun as part of synthetic rescoring. The saved synthetic packet files permit independent verification with `independent.py` without any Eye access. Runtime pins and input paths are frozen in PROTOCOL.json; PROVENANCE.json includes documentation and consumed file hashes.','',
    'Balanced allocation iterates trial IDs from each fixed base and interleaves equal English/Finnish counts according to trial%9. There are no replacements. Cell definitions and all controls are fixed in PROTOCOL. Temporary/cache paths are task-local generated/tmp, generated/cache and generated/pycache. Numerical and libuv pools=1; node uses --single-threaded --v8-pool-size=1.','',
    'Runtime versions:','', '```json',json.dumps(versions,indent=2),'```']
    repro.insert(repro.index('python -B results/static_label_bias_20261029/run.py tbcheck'),'python -B results/static_label_bias_20261029/aggregate_confirm.py')
    repro.insert(repro.index('python -B results/static_label_bias_20261029/run.py validation'),'node --single-threaded --v8-pool-size=1 results/static_label_bias_20261029/tb_detector_check.cjs')
    repro += ['', 'Known frozen-code summary exception: `run.py confirm` completes all generation and full scoring, then raises `TypeError: unhashable type: dict` in LOBO aggregation. The next command, `aggregate_confirm.py`, groups metadata by book.id and completes the original frozen summaries without rescoring or regeneration. It authenticates the original 512-row score file at SHA256 d5fa80f17e1a98a2aaa2b4eb46e4ae63d5b65f72f7b11e0c6f1025f4da49157d. Preserve this failure receipt; do not edit the frozen run.py.']
    repro=[s.replace('python -B','/Users/vycdev/eyeloop/venv/bin/python -B') for s in repro]
    (OUT/'REPRODUCE.md').write_text('\n'.join(repro)+'\n')
    clock('Delivery report and manifest checkpoint')
if __name__=='__main__':main()
