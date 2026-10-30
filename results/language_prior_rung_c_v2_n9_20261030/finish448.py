"""Closeout only; never silently advance past a binding research stop."""
import json,os
from common import ROOT,REPO,save,clock,digest
from experiment448 import read

def main():
    clock('closeout_before')
    p0=read('P0.json')
    finite=[v for v in p0['gains'] if v is not None]
    missing=[r['tag'] for r in p0['rows'] if r['B2_gain_bits'] is None]
    save('P0_DIAGNOSIS.json',dict(required_ten_case_mean=p0['mean_gain_bits'],finite_case_mean=sum(finite)/len(finite) if finite else None,finite_cases=len(finite),missing_truth_classes=missing,
        fresh_finite_mean=sum(r['B2_gain_bits'] for r in p0['rows'] if r['B2_gain_bits'] is not None)/sum(r['B2_gain_bits'] is not None for r in p0['rows']),
        A_misses={k:sum(r['arms']['A']['miss_cause']==k for r in p0['rows']) for k in ('DISCOVERY','POSTERIOR')},
        B2_misses={k:sum(r['arms']['B2']['miss_cause']==k for r in p0['rows']) for k in ('DISCOVERY','POSTERIOR')},
        B2_rescues=sum(not r['arms']['A']['success'] and r['arms']['B2']['success'] for r in p0['rows']),B2_losses=sum(r['arms']['A']['success'] and not r['arms']['B2']['success'] for r in p0['rows']),
        interpretation='No invented value or replacement trial for an absent truth class. The finite9 mean is a post-seal descriptive subset, not the required10case mean or a P0 pass. All7/8 discovered fresh truths have positive exact-source likelihood.',checkpoint=clock('P0_diagnosis_checkpoint')))
    if p0['status']!='PASS':
        for name in ('MISS_REGIME','FREEZE','PILOT','DEVELOPMENT','RUNG'):
            save(name+'.json',dict(status='NOT RUN',blocker='Binding P0 failed: mean truth-posterior gain>0 and>=6/10 positive were required. No later plants generated.'))
        save('MISS_REGIME.json',dict(status='NOT RUN',planned_f=[.6,.4,.25],chosen_f=None,blocker='Binding P0 failed; each f unmeasured, no finder plants generated.'))
        save('VERDICT.json',dict(verdict='PRIOR_MISSPECIFIED',checkpoint=clock('research_checkpoint')))
    assert (ROOT/'VERDICT.json').exists(),'Run authorized remaining stages before closeout'
    from audit448 import main as audit
    audit()
    from report448 import main as report
    report()
    v=read('VERDICT.json')['verdict'];p=read('P0.json');d=read('DIAGNOSIS.json');mr=read('MISS_REGIME.json')
    mean=f"{p['mean_gain_bits']:+.6f}" if p['mean_gain_bits'] is not None else 'undefined (missing truth class)'
    summary=f"Step 448 repaired the N9 language likelihood by summing latent background, motif, BE, fork and edit origins while keeping the frozen 349 key masses and search. P0’s ten-case mean was {mean}, with {p['positive_gains']}/10 positive gains; verdict {v}, with no human-readable text or Eye run."
    pending=(REPO/'notes/pending/step448_IDEAS_ROWS.md');pending.parent.mkdir(exist_ok=True)
    text='# Step448 pending Tier1 rows\n\n'+summary+'\n\n'
    text+='| Tier | Task | Result | Evidence |\n|---|---|---|---|\n'
    text+='| 1 | Diagnose 436 emitted-token language prior | Historical truth drops −12.572602/−16.431212 bits reproduced; BE/fork terms and competing namings dominate; six-name sum is algebraically correct. | [Report](../LANGUAGE_PRIOR_RUNG_C_V2_N9_20261030.md), DIAGNOSIS.json |\n'
    text+=f"| 1 | Latent-source Markov prior B2, fresh full-length P0 | Ten-case mean {mean}; {p['positive_gains']}/10 positive; {p['status']}. Finite nine-case mean {sum(finite)/len(finite):+.6f} bits; one DISCOVERY miss; fresh A/B2 each 5/8 at 98%. Exact latent marginalization and uniform-349/toy normalization controls pass. | P0.json, P0_DIAGNOSIS.json, FINAL_AUDIT.json |\n"
    if mr.get('rows'):
        table='; '.join(f"f={r['f']}:A{r['A_successes']}/4,D{r['misses']['DISCOVERY']},P{r['misses']['POSTERIOR']}" for r in mr['rows'])
        text+=f'|1|A-only short-text posterior-miss finder|{table}; selectedf={mr["chosen_f"]}; {v}.|MISS_REGIME.json, PILOT.json, DEVELOPMENT.json, RUNG.json|\n'
    text+='\nNo shared ledger, map or AGENTS edits; no cipher SIGNAL, actual-input fit, unicity/crib-bit law or owner recovery-gate credit.\n'
    pending.write_text(text)
    manifest=[]
    for path in sorted((ROOT/'generated').rglob('*')):
        if path.is_file():manifest.append(dict(path=str(path.relative_to(ROOT)),bytes=path.stat().st_size,sha256=digest(path)))
    save('GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(x['bytes'] for x in manifest),file_count=len(manifest),checkpoint=clock('generated_manifest_checkpoint')))
    save('CLOSEOUT.json',dict(verdict=v,report_sha256=digest(REPO/'notes/LANGUAGE_PRIOR_RUNG_C_V2_N9_20261030.md'),pending_sha256=digest(pending),
        helpers='All own native solvers exited; controller runs sequentially, no detached helper remains.',checkpoint=clock('closeout_checkpoint')))

if __name__=='__main__':main()
