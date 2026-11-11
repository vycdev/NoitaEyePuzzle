"""Compact owner-facing receipts and lane3 notebook updates, no new measurements."""
from rs1323_common import *

def prose_space(text):
    # Keep identifiers and paths intact while expanding compact ledger prose.
    replacements={
        'step1323':'step 1323','lane3':'lane 3','restored1319':'restored 1319',
        'published138':'published 138','Stages0':'Stages 0','raw138':'raw 138',
        'Stage2':'Stage 2','spacings3':'spacings 3','and2,':'and 2,',
        'and2)':'and 2)','spacing3':'spacing 3','All41':'All 41',
        'all41':'all 41','all82':'all 82','gap2':'gap 2','as1319':'as 1319',
        'mod83':'mod 83','other30':'other 30','Unchanged1279':'Unchanged 1279',
        'unchanged1279':'unchanged 1279','uniformly1':'uniformly 1',
        'row0':'row 0','are27':'are 27','and1262':'and 1262',
        'exact1262':'exact 1262','use500':'use 500','plus500':'plus 500',
        'All2,100':'All 2,100','all2,100':'all 2,100','and500':'and 500',
        'max41':'max41','in≥':'in ≥','flags≤':'flags ≤','Eye138':'Eye 138',
        'committed1319':'committed 1319','published1319':'published 1319',
        'fixed3j':'fixed 3j','fact51':'fact 51','on28':'on 28',
        'of10,800s':'of 10,800 s','121.31GiB':'121.31 GiB',
        'checked≥6GiB':'checked ≥6 GiB','limits1':'limits 1','fact62':'fact 62',
        'EN3/':'EN 3/','FI5/':'FI 5/','EN4/':'EN 4/','EN6/':'EN 6/',
        'FI8/':'FI 8/','EN0/':'EN 0/','FI3/':'FI 3/','FI0/':'FI 0/',
        'required8/':'required 8/','need8':'need 8','supplied3j':'supplied 3j',
        'the98%':'the 98%','27-reader':'27-reader','spaced27':'spaced 27',
        'forbid30':'forbid 30','in8/8':'in 8/8','PASS:0':'PASS: 0',
        '27 readers':'27 readers','500 C0nd+500':'500 C0nd + 500',
        'before any Eye':'before any Eye',
    }
    for a,b in replacements.items():text=text.replace(a,b)
    return text

def main():
    clock('closeout_before');pilot=read(R/'STAGE1.json');audit=read(R/'AUDIT.json')
    assert audit['status']=='PASS'
    s0=read(R/'STAGE0.json');eye=read(R/'EYE.json') if pilot['powered'] else None
    def arm(lang,law):return next(x for x in pilot['arms'] if x['language']==lang and x['law']==law)
    rows=[]
    for law in ('L1249','W4','W8','C0nd','GENERIC'):
        en,fi=arm('en',law),arm('fi',law)
        rows.append('|'+law+'|'+str(en['detected'])+'/10|'+str(en['identified'])+'/10|'+
                    str(fi['detected'])+'/10|'+str(fi['identified'])+'/10|'+
                    str(en['generic_cal_detected'])+'/10, '+str(fi['generic_cal_detected'])+'/10|')
    table='\n'.join(['|Arm|EN detected|EN correct s + detected|FI detected|FI correct s + detected|Generic-cal detected EN, FI|',
                     '|---|---:|---:|---:|---:|---|']+rows)
    l_en,l_fi=arm('en','L1249'),arm('fi','L1249')
    concise='; '.join(f"{law} EN{arm('en',law)['detected']}/10, FI{arm('fi',law)['detected']}/10"
                      for law in ('L1249','W4','W8','C0nd','GENERIC'))
    status='POWERED' if pilot['powered'] else 'UNPOWERED'
    if not pilot['powered']:
        answer='**The all-spacing return-gap test is unpowered, so it does not answer whether the Eyes have a depleted reader spacing. No new Eye scan was permitted.**'
        outcome='The mandatory pilot stop applies. Eye outcome A/B, top three spacings, corrected p-values, L1249/C0nd placements and Eye sensitivities are **N/A**. No reader-spacing or perturbation-width exclusion follows. The only Eye138 check was arithmetic on the already committed1319 per-gap receipt; no Eye ciphertext was read, hashed, fitted or decoded.'
        constraint='**READERSTEP1323, lanes1–2: no spacing or width constraint is validated.** The full-gap max41 pilot is unpowered: '
        constraint+=f"correct-spacing L1249 detections EN{l_en['identified']}/10, FI{l_fi['identified']}/10 (need8 each). "
        constraint+='Retain supplied3j/+1 solely as the existing practice baseline; do not infer generic readers, heavier moves or an Eye-run authorization from this failed discriminator. Keep the98%+proven-equivalence gate unchanged. See fact62.'
        fact=f"62. **Controlled measurement — READERSTEP1323: unpowered; no Eye spacing verdict.** Eight pure-rotation known-key plants (two per language at spacings3 and2) have exactly zero planted forbidden-gap returns; glyph relabelling leaves all41 scores invariant; four independent reset-history-signature counters agree exactly. Four legacy samplers/encoders at spacing3 replay exactly. The published1319 Eye138 is reproduced from its committed per-gap receipt only; no raw Eye read occurs. Frozen all-gap2..82 within-packet depletion z and max41 correction, unchanged1279 repaired-S3/T(q=.75), two pinned books/language, random spacing1..41 and exact1262 W4/W8 moves, use500 C0nd plus500 generic-reader calibrations per language and ten fresh packets/arm/language. Correct-spacing L1249 detection is **EN{l_en['identified']}/10, FI{l_fi['identified']}/10**, below the required8/10 each. Any-spacing C0nd-calibrated detections: **{concise}**; W4/W8 are descriptive. Both null arms must flag<=1/10/language. The mandatory stop blocks the Eye maxT/top-three/compatibility measurement and A/B verdict; add no evenly-spaced-reader or move-width exclusion, hard solver cut, plaintext, key fit, Tier2 or recovery credit. [Report](READERSTEP_20261111.md), [freeze](../results/readerstep_1323_20261111/PROTOCOL.json), [pilot](../results/readerstep_1323_20261111/STAGE1.json), [stop](../results/readerstep_1323_20261111/STAGE2_SKIP.json), [replay](../results/readerstep_1323_20261111/AUDIT.json)."
        next_task='Validate a predeclared short-gap reader-spacing scan on fresh matched plants, diagnosing spacing-dependent no-double conditioning before any Eye measurement.'
    else:
        ps=eye['corrected_p_conservative'];tops=eye['top_three'];best=tops[0]['spacing']
        answer=f"**Eye outcome{eye['outcome']}: top spacing{best}, max41-corrected p={ps['C0nd']:.6g} against C0nd and{ps['GENERIC']:.6g} against generic readers.**"
        outcome='Top three: '+', '.join(f"s={r['spacing']} (z={r['z']:.4f}, F returns={r['forbidden_returns']})" for r in tops)+'. '
        outcome+='; '.join(f"{r['language'].upper()} L1249 central90%{r['L1249']['central90']}, C0nd{r['C0nd']['central90']}, Eye{r['C0nd']['observed']} (insideC0nd={r['C0nd']['inside_central90']})" for r in eye['count_placements'])+'. '
        if eye['outcome']=='A':
            rs,sign=layout(best)
            constraint=f"**READERSTEP1323, lanes1–2:** conditional supplied reader proposal s={best}, orientation{sign:+d}, sites{rs}; retain source/key-prior and recovery-gate guards. No card naming or Eye-run authorization. See fact62."
            next_task=f'Validate the spacing{best} reader proposal with the frozen lanes1–2 puzzle solver on fresh plants before any authorized Eye run.'
        else:
            rates='; '.join(f"{law} EN{arm('en',law)['detected']}/10, FI{arm('fi',law)['detected']}/10" for law in ('L1249','W4','W8'))
            constraint=f"**READERSTEP1323, lanes1–2:** no spacing is depleted by the frozen max41 test; pilot power was{rates}. Treat any evenly-spaced/narrow-move mismatch as conditional on these tested source/key priors, with no universal width cut or Eye-run permission. See fact62."
            next_task='Validate generic-reader or wider-move solver practice on fresh matched plants using the measured READERSTEP power curve.'
        fact=f"62. **Controlled measurement — READERSTEP1323: outcome{eye['outcome']}.** {outcome} Max41-corrected conservative p: C0nd{ps['C0nd']:.8f}, generic readers{ps['GENERIC']:.8f}. Pilot any-spacing detections: {concise}; correct-spacing L1249 EN{l_en['identified']}/10, FI{l_fi['identified']}/10. Eight pure-rotation zero-forbidden controls, four independent counters and four exact legacy sampler replays pass;500 C0nd+500 generic calibrations/language,100 L1249 references/spacing/language. Prior fact51 mod7 is a separate exposed statistic, not independent evidence. Source/key-prior placements do not identify names, supply a universal width cut or authorize recovery. No Eye key fit, decode, readable text or recovery-gate credit. [Report](READERSTEP_20261111.md), [Eye](../results/readerstep_1323_20261111/EYE.json), [pilot](../results/readerstep_1323_20261111/STAGE1.json), [replay](../results/readerstep_1323_20261111/AUDIT.json)."
    facts=ROOT/'notes/EYE_FACTS.md';text=facts.read_text()
    # Re-running closeout may refresh only this task's own fact/constraint.
    if re.search(r'^62\.',text,re.M):
        own=re.search(r'^62\. .*$',text,re.M)
        assert own and 'READERSTEP1323' in own[0],'FACT62_OWNED_BY_ANOTHER_TASK'
        text=text[:own.start()]+text[own.end():]
        text=re.sub(r'^- \*\*READERSTEP1323, lanes1–2:.*\n\n','',text,flags=re.M)
    fact=prose_space(fact);constraint=prose_space(constraint)
    marker='## Constraints for the solver lanes'
    assert text.count(marker)==1
    text=text.replace(marker,fact+'\n\n'+marker+'\n\n- '+constraint,1)
    facts.write_text(text)
    now=clock('closeout_research_checkpoint',status=status)
    report=f"""# READERSTEP — step1323, lane3

{answer} No readable Eye text appeared; no Eye key was fitted or decoded.

**Correctness — PASS.** The restored1319 return counter agrees on four archived synthetic packets, and the published138 is exactly the sum of its committed per-gap Eye receipt. This honors the synthetic-only Stages0–1 rule; a fresh raw138 replay belongs to Stage2 only. Eight pure-rotation plants, two per language at spacings3 and2, give zero returns in their planted forbidden gaps (8,216 physical characters). Global glyph relabelling preserves every score; an independent explicit reset-history-signature implementation agrees on four packets. Four spacing3 L1249/W4/W8/C0nd key draws and physical encoders match the historical generator exactly (4,108 more characters). All41 difference sets and all82 nonzero constant-advance reductions pass.

**Frozen statistic and practice.** For each gap2..82, count every within-body equal-glyph pair, retaining each shared reset history through its later endpoint once, exactly as1319. For spacing s, allowed residues are ±s*d mod83, d=0..26; the other30 nonzero residues are forbidden without perturbation. With total pair opportunities M, returns R and forbidden opportunities m, expected forbidden count is Rm/M and sd²=R(m/M)(1−m/M)(M−R)/(M−1). Score z=(expected−observed)/sd. Empirical maxT over all41 scores handles pair dependence; no normal-tail claim is made.

Freeze: **{read(R/'PROTOCOL.json')['frozen_utc']}**, before fresh pilot generation or any new Eye number. Unchanged1279 repaired-S3 source/T(q=.75), original lengths/openings and two pinned books/language. Each evenly spaced packet draws s uniformly1..41. Use the equivalent negative orientation when positive would make mandatory identity row0 violate no-double; the unlabeled translated/reflected bank and F_s are unchanged. Generic banks are27 random distinct readers conditioned on the same necessary row0 legality. Exact unchanged Stirling L1249 endpoints and1262 W4/W8 support draws are rejected only by their original universal no-double predicate; every realized L1249 packet has one identity. C0nd retains free moves. All2,100 pilot/calibration packets have known-key round trips (2,156,700 characters); these are synthetic checks, not recovery-gate credit.

**Power pilot.** 500 independent C0nd and500 generic-reader packets per language calibrate max41 separately. Upper-tail plus-one p=(1+#calmax≥score)/501, with ties extreme; corrected p<.01 means detection. Ten fresh packets/arm/language. L1249 must both select the unique correct s and detect in≥8/10 per language, while each null flags≤1/10. Generic-calibrated results are descriptive.

{table}

**Eye hand-off.** {outcome} The all-gap statistic cannot be rescued retrospectively by a sensitivity. The prior fixed3j/+1 count and fact51 mod7 weakness remain exposed historical facts.

**Audit and limits.** Replayed all2,100 calibration/pilot vectors and all pilot ranks exactly; independent signature/physical and deterministic seed replay on{audit['independent_signature_and_physical_packets']} packets ({audit['independently_reencrypted_characters']:,} characters). The first audit compared sampler tuple rows with JSON list rows and failed; a separate audit normalizes serialization, preserves that failed receipt and leaves the frozen generation/statistic/pilot untouched. Frozen sources/code remain pinned. Source projection and no-double-conditioned keys limit the population; simulations do not prove a universal reader-family exclusion. Full receipts, freeze, logs and ignored-bulk SHA-256 manifest are in `results/readerstep_1323_20261111/`; regeneration commands are in `BULK_MANIFEST.json`.

Start **{START.isoformat()}**; research checkpoint **{now['utc']}**, **{now['charged_awake_seconds']:.1f}s** charged awake of10,800s. Initial free disk **{127200000/1024**2:.2f}GiB**; every launch checked≥6GiB. One numerical worker, all numerical thread limits1, timed/reaped child stages; no helper remains after closeout. All new temp/cache/bulk writes are repository-local. No install/download, private fixture, historical Eye answer, broad prohibited search, game/account/contact/post, other-process intervention or settings/power/event-log access. Shared ledgers/maps/AGENTS and other lanes' files remain untouched; fact62 and this task's pending rows are the only notebook hand-off. Artifact guard and commit/push finish closeout.

NEXT: {next_task}
"""
    (ROOT/'notes/READERSTEP_20261111.md').write_text(prose_space(report))
    pending=f"""# Step1323 — READERSTEP, lane3

The all-spacing same-glyph return screen is {status.lower()}: correct-spacing L1249 detections are EN{l_en['identified']}/10 and FI{l_fi['identified']}/10 against the required8/10 each. {'The mandatory stop leaves the Eye spacing question unanswered; no raw Eye scan, key fit or readable text occurred.' if not pilot['powered'] else outcome}

|Date / Tier / ID|Hypothesis and expected observation|Test|Result and numerical receipt|
|---|---|---|---|
|2026-11-11 / Tier1 / READERSTEP1323-correctness|Evenly spaced27-reader banks under nonzero constant advance forbid30 residues without perturbation; the counter must preserve relabelling/reset-prefix dedup.|Eight pure-rotation controls at s3/s2, four independent counters, exact legacy sampler replay, all41 banks/all82 advances.|PASS:0 planted-forbidden returns in8/8;12,324 physical characters; published138 replayed from committed receipt only. [Report](../READERSTEP_20261111.md).|
|2026-11-11 / Tier1 / READERSTEP1323-power|A max41 within-packet contrast must recover random planted spacing before an Eye scan.|10/arm/language;500 C0nd+500 generic calibrations/language; unchanged1279 repaired-S3/T source; one worker.|UNCLEAR / {status}: L1249 correct s+detected EN{l_en['identified']}/10, FI{l_fi['identified']}/10; any-spacing {concise}. [Pilot](../../results/readerstep_1323_20261111/STAGE1.json).|
|2026-11-11 / Tier1 / READERSTEP1323-Eye|A powered depleted spacing could supply a conditional reader layout.|Only after frozen pilot pass; no key fitting or decoding.|{'NOT RUN: mandatory unpowered stop; top s/p/C0nd placement N/A; no width/reader-family exclusion or recovery credit.' if not pilot['powered'] else outcome}|

NEXT: {next_task}
"""
    (ROOT/'notes/pending/step1323_IDEAS_ROWS.md').write_text(prose_space(pending))
    # Finalize pins only after the timed audit child is reaped: its own log was
    # still open at the first manifest snapshot. No scientific output changes.
    manifest=R/'BULK_MANIFEST.json'
    data=read(manifest)
    original_audit='/Users/vycdev/eyeloop/venv/bin/python -B scripts/rs1323_child.py audit  # expected serialization-check failure; then run corrected audit below'
    if original_audit not in data['regenerate']:data['regenerate'].insert(-1,original_audit)
    data['files']=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()
                   and not any(x in p.parts for x in ('cache','tmp'))]
    data['finalized_after_all_children_reaped_utc']=utc()
    write(manifest,data)
    # Split a large file manifest if the powered run created8200 references.
    if manifest.stat().st_size>900000:
        data=read(manifest);files=data.pop('files');parts=[]
        for i in range(0,len(files),2000):
            p=R/f'BULK_FILES_{i//2000:02d}.json';write(p,files[i:i+2000]);parts.append(pin(p))
        data.update(parts=parts,total_files=len(files));write(manifest,data)
    dump('CLOSEOUT',dict(status=status,research_checkpoint=now,
        report=pin(ROOT/'notes/READERSTEP_20261111.md'),
        pending=pin(ROOT/'notes/pending/step1323_IDEAS_ROWS.md'),next_task=next_task,
        readable_eye_text=False,eye_key_fit=False,owner_gate_credit=0))
    print(table);print('NEXT:',next_task)

if __name__=='__main__':main()
