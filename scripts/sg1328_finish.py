"""Compact SHORTGAP report and lane-owned notebook hand-off; no research runs."""
from sg1328_common import *
from sg1328_run import verify

def main():
    clock('closeout_before',launch=True);p=verify();s0=read(R/'STAGE0.json');s1=read(R/'STAGE1.json');audit=read(R/'AUDIT.json')
    assert audit['status']=='PASS'
    # This closeout is deliberately specific to the observed unpowered stop.
    assert not s1['powered'] and read(R/'STAGE2_SKIP.json')['raw_eye_reads']==0
    rates={(x['language'],x['law']):x for x in s1['arms']}
    def rate(lang,law,key='identified'):return rates[lang,law][key]
    dev={lang:p['selection']['rates'][lang]['identified'] for lang in ('en','fi')}
    table=['|Arm|EN detected / correct spacing|FI detected / correct spacing|Generic-cal detected EN, FI|',
           '|---|---:|---:|---|']
    for law in LAWS:
        table.append(f"|{law}|{rate('en',law,'detected')}/10 / {rate('en',law)}/10|{rate('fi',law,'detected')}/10 / {rate('fi',law)}/10|{rate('en',law,'generic_cal_detected')}/10, {rate('fi',law,'generic_cal_detected')}/10|")
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    freeze=read(R/'FREEZE.json')['protocol']['sha256']
    report=f'''# SHORTGAP — step 1328, lane 3

**The short-gap reader-spacing test remains unpowered. It cannot answer whether one evenly spaced layout, or none, explains the Eyes.** Correct-spacing L1249 detections are EN {rate('en','L1249')}/10 and FI {rate('fi','L1249')}/10, below the required 8/10 each. Stage 2 is stopped: **zero Eye ciphertext reads, no A/B verdict, top spacings, Eye p-values or C0nd placement**. Nothing readable appeared; no Eye key was fitted or decoded.

**Correctness: PASS.** One archived 1323 pilot's G=82/unit vector is reproduced exactly, including opportunities, counts, sd and all 41 scores. Eight pure-rotation plants (two per language at each of spacings 3 and 2; 8,216 characters) have zero planted forbidden-gap returns. Eight explicit reset-history counters and glyph relabellings agree; four unchanged 1279/1262 sampler adapters and physical encoders agree. A finite conditional-placement oracle independently verifies both weighted and unit variances. Untestable spacings (no forbidden gap in 2..G): G8={{1,28,41}}, G12={{1,41}}, G16={{1}}, G24={{1}}; they never enter maxT or win a detection.

**Conditioning and design.** Fifty C0nd and fifty generic-reader packets per language were paired with unrestricted-row diagnostics. Conditioning produces some spacing-specific shifts (full vectors and descriptive two-SE checks in STAGE0); those checks are not inferential discoveries. All options subtract the spacing-specific mean raw depletion from the Stage 0 conditioned C0nd packets. Both fresh null calibrations also enforce no doubles. Reset histories sharing an opening are counted once through the later endpoint. Within each packet, expected forbidden count uses its own return rate and gap opportunities; unit z exactly extends 1323. Survival weights are fixed at (79/83)^g, with their finite-population contrast variance. Empirical maxT, including ties, handles dependence; no normal-tail claim is made.

**Development and freeze.** Ten shared L1249 packets/language from four 1264 books, checked against the four 1279 fresh-pilot books by title/provider aliases, body hashes and distributed normalized-text samples, choose among G={{8,12,16,24}} × {{unit,survival}}. Five hundred separate development C0nd packets/language calibrate each option. The predeclared pooled-correct-detection ranking chooses **G={p['G']}, unit weights**: EN {dev['en']}/10, FI {dev['fi']}/10. Frozen {p['frozen_utc']}, before any fresh packet; protocol SHA-256 `{freeze}`. The unchanged 1279 repaired-S3/T(q=.75) construction, exact narrow/W4/W8 laws, original lengths/openings, orientation convention and known-key round trips are retained. Fresh spacings are uniform over the 40 testable s=2..41; s=1 cannot be assessed by this short window.

**Fresh pilot.** Independent 500 C0nd + 500 generic-reader packets/language calibrate max40 separately. Corrected p=(1+#null maxima≥score)/501; detection requires p<.01 against C0nd. L1249 must uniquely identify the planted s in ≥8/10 per language; each null may flag ≤1/10. W4/W8 and generic-calibrated rates are descriptive.

{chr(10).join(table)}

Dev→fresh correct detections: EN {dev['en']}→{rate('en','L1249')}, FI {dev['fi']}→{rate('fi','L1249')}; no post-pilot retuning. The required power stop forbids a spacing or width exclusion, including an outcome-B hand-off. Fact 51's exposed mod-7 driver and fact 61's historical 138 remain separate; neither rescues this test. S3-deduplicated Eye sensitivity is N/A.

**Audit and limits.** All {audit['counter_packets_replayed']:,} task packet vectors, all development/pilot grades and all calibration centers replay; {audit['independent_signature_physical_glyph_packets']} fixed packets pass independent physical/history/glyph and deterministic-seed checks ({audit['independent_physical_characters']:,} characters). Two implementation failures are preserved: a pre-diagnostic NameError and development JSON's numpy-int serialization; both were corrected before freeze, with identical saved dev packets and no fresh replacement. Source/key-prior results are not universal model exclusions or recovery-gate credit. Start 2026-11-16T16:36:33Z; closeout checkpoint {utc()}, {elapsed:.1f}s conservatively charged awake of 9,000s. Initial free disk 43.11 GiB; every launch checks ≥6 GiB. One numerical worker, all numerical thread limits 1, timed/reaped children. Task writes stay local; shared ledgers/maps and other lanes untouched. No installs/downloads, private fixture/historical Eye answer, game/account/contact/post, unrelated-process intervention or settings/power/event logs. Compact receipts and bulk manifest: `results/shortgap_1328_20261116/`.

NEXT: Test a joint return-gap and position-phase layout discriminant on fresh synthetic plants, with no Eye access until correct-spacing power passes.
'''
    (ROOT/'notes/SHORTGAP_20261116.md').write_text(report)
    fact=f'''63. **Controlled measurement — SHORTGAP1328: unpowered; no Eye layout verdict.** Correctness passes: G82/unit exactly replays one1323 synthetic pilot; eight pure-rotation plants have zero planted forbidden-gap returns, independent histories and glyph relabellings agree, and four unchanged sampler/physical controls pass. Untestable spacings: G8{{1,28,41}},G12{{1,41}},G16/G24{{1}}. Fifty C0nd plus fifty generic-reader packets/language diagnose conditioning; subtract the conditioned C0nd spacing-specific mean and retain conditioned fresh maxT calibration. Ten development L1249 packets/language from alias-checked books disjoint from the fresh books choose **G24/unit** among eight options: correct-spacing detections **EN {dev['en']}/10, FI {dev['fi']}/10**. Frozen before fresh generation, unchanged1279 repaired-S3/T(q=.75), exact1262 W4/W8, spacing uniform over40 testable s=2..41, and500 C0nd plus500 generic calibrations/language. Fresh correct-spacing L1249 detection **EN {rate('en','L1249')}/10, FI {rate('fi','L1249')}/10**, below8/10 each; any-spacing detections L1249 **{rate('en','L1249','detected')}/10,{rate('fi','L1249','detected')}/10**, W4 **{rate('en','W4','detected')}/10,{rate('fi','W4','detected')}/10**, W8 **{rate('en','W8','detected')}/10,{rate('fi','W8','detected')}/10**, C0nd **{rate('en','C0nd','detected')}/10,{rate('fi','C0nd','detected')}/10**, GENERIC **{rate('en','GENERIC','detected')}/10,{rate('fi','GENERIC','detected')}/10** (EN,FI). W4/W8 descriptive. The mandatory stop means **zero Eye reads and no A/B outcome, top s, Eye p-value, C0nd placement or spacing/width exclusion**. No fitted key, decoded/readable Eye text, Tier2 or recovery credit. [Report](SHORTGAP_20261116.md), [freeze](../results/shortgap_1328_20261116/PROTOCOL.json), [pilot](../results/shortgap_1328_20261116/STAGE1.json), [stop](../results/shortgap_1328_20261116/STAGE2_SKIP.json), [audit](../results/shortgap_1328_20261116/AUDIT.json).

'''
    facts=ROOT/'notes/EYE_FACTS.md';s=facts.read_text();anchor='## Constraints for the solver lanes\n'
    assert s.count(anchor)==1 and '63. **Controlled measurement — SHORTGAP1328' not in s
    s=s.replace(anchor,fact+anchor+'\n- **SHORTGAP1328, lanes1–2: no reader layout or width cut is validated.** The frozen G24/unit pilot fails correct-spacing power (EN '+str(rate('en','L1249'))+'/10, FI '+str(rate('fi','L1249'))+'/10). Keep evenly spaced and generic readers, wider-move alternatives and the current practice baseline unresolved; neither “one spacing” nor “none” is measured on the Eyes. Preserve the98%+proven-equivalence gate; fact63 supplies no new solver constraint or Eye-run permission.\n')
    facts.write_text(s)
    pending=f'''# Step 1328 — SHORTGAP lane 3 hand-off

The frozen short-gap test remains unpowered: correct-spacing L1249 detection is EN {rate('en','L1249')}/10 and FI {rate('fi','L1249')}/10 after development chose G24/unit at {dev['en']}/10 and {dev['fi']}/10. Stage2 was stopped with zero Eye ciphertext reads, so this run supplies no reader-layout verdict, width exclusion or readable text.

|Tier|Idea|Evidence and scope|Result|
|---|---|---|---|
|1|Short-gap evenly spaced-reader depletion, eight dev options|Counter/sampler/physical checks pass; untestable spacings reported; pre-fresh freeze; [report](../SHORTGAP_20261116.md)|UNKNOWN / unpowered; no Eye scan|
|1|No-double conditioning creates spacing-dependent depletion|50 C0nd and50 generic packets/language plus unrestricted-row pairs; conditioned mean subtracted; fresh500-per-null/language maxT|Descriptive bias diagnostic; no new cipher SIGNAL|
|1|Fresh G24/unit layout identification|L1249 identified EN {rate('en','L1249')}/10, FI {rate('fi','L1249')}/10; W4 detected {rate('en','W4','detected')}/10,{rate('fi','W4','detected')}/10; W8 {rate('en','W8','detected')}/10,{rate('fi','W8','detected')}/10; C0nd flags {rate('en','C0nd','detected')}/10,{rate('fi','C0nd','detected')}/10; generic flags {rate('en','GENERIC','detected')}/10,{rate('fi','GENERIC','detected')}/10 (EN,FI)|Mandatory bilingual8/10 power rule fails; fact63; no key/recovery/Tier2 credit|

NEXT: Test a joint return-gap and position-phase layout discriminant on fresh synthetic plants, with no Eye access until correct-spacing power passes.
'''
    (ROOT/'notes/pending/step1328_IDEAS_ROWS.md').write_text(pending)
    events=[json.loads(x) for x in (R/'CHILDREN.jsonl').read_text().splitlines()]
    active=set()
    for e in events:
        if e['event']=='launch':active.add(e['pid'])
        else:active.remove(e['pid'])
    assert not active
    dump('CLOSEOUT',dict(utc=utc(),charged_awake_seconds=elapsed,all_children_reaped=True,
        raw_eye_reads=0,readable_text=False,status='UNPOWERED_STOP',freeze_unchanged=True,
        report_words=len(report.split()),workers=1,next='Fresh synthetic joint return-gap/position-phase layout discriminant.'))
    clock('closeout_checkpoint',status='UNPOWERED_STOP')
    manifest()

def manifest():
    files=sorted(x for x in G.rglob('*') if x.is_file() and not any(c in x.parts for c in ('tmp','cache','replayed')))
    assert (G/'.gitignore').read_text().strip()=='*'
    # The task-local '*' rule covers all descendants. Check representative
    # root/packet/metric paths instead of an expensive thousands-path Git scan.
    samples=[G/'.gitignore',G/'packets'/'1_en_C0nd_0.json',G/'metrics'/'1_en_C0nd.json']
    names=[str(x.relative_to(ROOT)) for x in samples]
    ignored=subprocess.run(['git','-c','core.fsmonitor=false','check-ignore','--stdin'],input='\n'.join(names)+'\n',text=True,stdout=subprocess.PIPE,check=True,timeout=30).stdout.splitlines()
    assert set(ignored)==set(names)
    dump('BULK_MANIFEST',dict(files=[pin(x) for x in files],
        dependencies='Python3.12,numpy; eight pinned local public book bodies; no installs or downloads.',
        seeds=read(R/'PREPLAN.json')['seeds'],
        commands=['/Users/vycdev/eyeloop/venv/bin/python -B scripts/sg1328_child.py '+x for x in ('stage0','dev','stage1','stage2')]+['/Users/vycdev/eyeloop/venv/bin/python -B scripts/sg1328_audit.py'],
        regenerate='/Users/vycdev/eyeloop/venv/bin/python -B scripts/sg1328_replay.py',
        ignore_verification='Task-local .gitignore is exactly star; representative root, packet and metric paths verified by git. Two all-file ignore checks timed out at30s, were reaped, and made no scientific changes.',
        scope='Bulk scientific packets and metric vectors reconstructed from frozen seeds into generated/sg1328/replayed/. Historical timing/error logs preserved separately; no Eye data. Original stage commands were run at recorded START.'))

if __name__=='__main__':
    manifest() if len(sys.argv)>1 and sys.argv[1]=='manifest' else main()
