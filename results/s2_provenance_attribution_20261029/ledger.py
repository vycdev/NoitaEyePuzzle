"""Append this task's Tier1 findings and replace the five-sentence daily brief."""
from common import *
def main():
    initialize();clock('Closeout before Step239 Tier1 ledger update')
    p=ROOT/'notes/IDEAS.md';old=p.read_text();assert 'S2-239-attribution' not in old
    summary='\n'.join([
      'On October 29, 2026, we traced every return in 384 saved artificial-message packets and reproduced all of their ciphertext exactly.',
      'Most of the extra returns in the reference encoder came from shared natural background text, rather than the deliberately added copies.',
      'The context encoders disturbed nearly all sites much earlier, which explains how concentration can stay high while same-clock returns fall.',
      'The frozen copy-only prediction failed, while a previously declared extension that includes shared background did better and still missed the mixed encoder controls.',
      'We stopped before the conditional rate experiment, folded sixteen finished handoffs without changing their conclusions, and found no readable Eye text.'])
    block='''## S2 provenance attribution step239 — October 29, 2026

Synthetic Tier1; **NOTHING for the literal copy-gap hypothesis and binding primary law; UNCLEAR for causal/family interpretation**. No Eye read/hash/fit, recovery-gate credit, readable discovery, new cipher SIGNAL, card verdict or Tier2 promotion. [Report](S2_PROVENANCE_ATTRIBUTION_20261029.md), [class tables](../results/s2_provenance_attribution_20261029/DECOMPOSITION.csv), [gate](../results/s2_provenance_attribution_20261029/STAGE1_VALIDATION.json), [held-out validation](../results/s2_provenance_attribution_20261029/STAGE3_VALIDATION.json).

| Date / tier / ID | Hypothesis / expected observation | Finite test | Result / numerical line | Limit |
|---|---|---|---|---|
|2026-10-29 / Tier1 / S2-239-attribution|Every saved return has an exact copy/state provenance and physical witness.|192 study +192 matched assignment controls; five legal tiny fixtures; all saved S2 rows, physical decode/re-encryption and b collision expansions.|NOTHING / computation PASS384/384;394,368 characters;14/14 known fixture returns;R2=0 in all study/null packets.|Supplied synthetic keys and text; no recovery or new Eye fact.|
|2026-10-29 / Tier1 / S2-239-copy-gap|The TB3 S2 excess is mainly copied-aligned R3 returns lost to dense context disturbance.|After TB3-only rehearsal, hashed directional test; paired DP2/GX at S0/S1; source-token provenance survives only without BE3 overwrite.|NOTHING / copied-aligned R3 explains0.17–0.53% of mean gaps; background R3 explains89.8–92.8%; TB3/DP2 S2 medians37.5/16 atS0 and36/17 atS1.|Literal explanation fails; shared inherited background was never relabelled as explicit copying.|
|2026-10-29 / Tier1 / S2-239-early-support|Dense context mismatch removes fixed-reader excess on the inherited shared path early.|Full copied-span disturbed trajectories plus saved background lag bins; no fresh keys or tuning.|UNCLEAR / S0 lag1–4 mean fixed sites TB3/DP2/GX20.790/1.887/7.378; explicit-copy entry medians82 disturbed for all; background R3 gap18.531/16.688 atS0.|Mechanistic descriptive support, not a causal rate effect; overlapping spans and common keys dependent.|
|2026-10-29 / Tier1 / S2-239-concentration|High b can coexist with few same-clock returns because its collision pairs have other clocks.|b=−793+(166/876)P; every unordered post-opening equal-label token pair partitioned into twelve classes.|NOTHING / all384 expansions exact; full per-class b-pair/weighted/early/last-eighth medians and central95 exported; zero R2.|b's lower-middle historical summary retained separately from new two-middle class summaries.|
|2026-10-29 / Tier1 / S2-239-primary-law|Copied-aligned F/83 plus1/83 background predicts S1 and null medians and TB3>GX>DP2.|Zero-parameter S0-only freeze; forecasts sealed before held-out aggregation; six primary S1 study/null cells and three additional S0 nulls.|NOTHING /1/6 within20%,1/9 overall; medians collapse13.8795, ordering fails; E8≈.25. Stage4 pilot/main0/0, binding stop.|Uniform-background approximation misses inherited common natural text; no post-result substitution or refit.|
|2026-10-29 / Tier1 / S2-239-extended-law|Every same-input fixed-site trajectory, including background, supports a better occupancy approximation.|Predeclared diagnostic: F/83 for same letters; (83−F)/(83·82) otherwise; same S0-only freeze and seals.|UNCLEAR /5/6 primary,7/9 all heldout; all three orderings correct; S1 predictions32.037/16.182/17.821 versus36/17/19. GX-null17.427 versus27 remains a miss.|Diagnostic designation cannot replace primary or authorize Stage4; orientation/legal read-bank/source coupling omitted.|
|2026-10-29 / Tier1 / S2-239-validation|Conditional Delta algebra and forecasts separate from stored outcomes.|24 EN/FI cell/control independent action-word traces; exhaustive uniform-reader oracle sizes2–7; corrupt output fields on every packet.|NOTHING /92,424 paired states;5,912 permutations;384 forecast-invariance checks pass.|Deterministic verification, not fresh population or blinded evidence.|
|2026-10-29 / Tier1 / S2-239-fold|Finished handoffs enter the shared ledger once with stops intact.|Post-pull fixed snapshot, source commit/hash pins, link correction, full prose retention and idempotence replay.|NOTHING /16 handoffs,22 new rows,16 pending deletions,0 duplicates; running187/197/231/238 excluded; separate fold commit.|No scientific handoff result regraded; AGENTS unchanged.|

Design rule: retain a controlled excess of fixed reader paths after source forks while preserving regional concentration, and measure inherited shared text separately from deliberate motif copies. More copying alone does not supply same-clock returns. E8 retains229's first-eight definition; lags29–32 are separately exported as the last eighth.

NEXT: Prospectively validate a reader-bank-weighted return law, including inherited shared background, on fresh paired synthetic keys.

'''
    f=json.loads((OUT/'FOLD_TOTALS.json').read_text())
    summary=summary.replace('sixteen finished handoffs',str(f['distinct_steps'])+' finished step handoffs')
    block=block.replace('16 handoffs,22 new rows,16 pending deletions,0 duplicates',
        f"{f['handoff_versions']} handoff versions from{f['distinct_steps']} steps,{f['new_rows']} new rows,{f['distinct_pending_files_integrated']} distinct pending paths integrated,{f['duplicate_rows']} duplicate row skipped")
    block=block.replace('separate fold commit.', 'three separate fold commits; newer233/234/242 versions retained through rebase.')
    rest=old.split('\n\n',1)[1];p.write_text(summary+'\n\n'+block+rest)
    save('LEDGER_UPDATE.json',dict(status='PASS',Tier1_rows=8,ledger_before_sha256=sha(old.encode()),ledger_after_sha256=sha(p.read_bytes()),five_full_summary_sentences=True))
    clock('Closeout Step239 ledger checkpoint')
if __name__=='__main__':main()
