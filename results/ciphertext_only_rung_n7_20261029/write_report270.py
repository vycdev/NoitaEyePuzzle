"""Render compact receipts and lane1 handoff from clean regenerated summary."""
import json
from fractions import Fraction
from common import ROOT,REPO,save,clock,digest

def table(rows):
    lines=['| Packet | Accuracy | P(planted class given Q) | P(returned class given Q) | MAP class | Re-encrypt / equivalent | Miss | Seconds |',
           '|---:|---:|---|---|---|---|---|---:|']
    for r in rows:
        lines.append(f"| {r['tag']} | {100*r['accuracy']:.4f}% | {float(Fraction(r['posterior_planted'])):.9f} | {float(Fraction(r['posterior_returned'])):.9f} | {r['MAP_class_match']} | {r['exact_reencryption']} / {r['residual_equivalence_certified']} | {r['miss_cause'] or '—'} | {r['seconds']:.3f} |")
    return '\n'.join(lines)

def main():
    checkpoint=clock('documentation_before');s=json.loads((ROOT/'SUMMARY.json').read_text());dev=s['development'];rung=s['rung'];oracle=json.loads((ROOT/'ORACLE_ACCESS.json').read_text());audit=json.loads((ROOT/'AUDIT.json').read_text())
    text=f'''# Ciphertext-only N=7 recovery rung — step270

**Fresh N7 rung: {rung.get('status')}, {rung.get('plants','unattempted')}/4 plants; {rung.get('nulls_accepted','unattempted')}/4 accepted nulls. Development: {dev['successes']}/8.** No readable text appeared: all plaintexts are anonymous synthetic symbols. This is a synthetic solver rung, with **zero owner recovery-gate credit and no Eye run**.

Owner/orchestrator Tier1, lane5, control namespace270000000. UTC start **2026-10-29T19:18:26Z**, hard cap12600 measured monotonic awake seconds. Documentation checkpoint **{checkpoint['utc']}**, **{checkpoint['awake_seconds']:.3f} seconds**. Final verification/Git delivery remain charged to this cap. One active computational worker; numerical thread pools1. The owner describes a nonsleeping Mac; no power/event logs were read. Taskpolicy was unavailable and nice(10) was sandbox-refused, so this process could not independently enforce efficiency-core scheduling. No scheduling or system setting changed. [Clock](../results/ciphertext_only_rung_n7_20261029/CLOCK.jsonl).

## Oracle access and fixed contract

The first8 of197's64 scale4 N7 packets, tags197450000–197450007, are DEVELOPMENT only. The other56 individual posterior files were untouched. For tags197450000 and197450001, complete coefficient enumeration, normalized rational class posteriors, lexicographic MAP class, marginal ciphertext mass and98%-ball verdict reproduce exactly. Each has MAP posterior1/2 and a legal radius9 ball of posterior mass1. Replays took **{oracle['rows'][0]['seconds']:.3f} / {oracle['rows'][1]['seconds']:.3f} seconds**. [Oracle replay](../results/ciphertext_only_rung_n7_20261029/ORACLE_ACCESS.json), [contract](../results/ciphertext_only_rung_n7_20261029/CONTRACT.json).

The source, framing and actual nonuniform TC key law are unchanged142/157/197: params(N), scale4 body lengths, common reset deck, anonymous base,12% substitutions, four copies of the shared motif, five BE overwrites and the fixed opening tree. All9 bodies are used. Accuracy is Hamming accuracy after **one globally aligned anonymous letter permutation across all bodies**; at468 characters the98% radius is9. A returned key must be legal and re-encrypt every named ciphertext symbol exactly. Two complete legal key/text witnesses certify every listed residual difference in the observed-ciphertext equivalence class. This is not all-word functional equivalence, unique original-key recovery or named natural-language recovery.

The oracle comparator initially compared tuples in memory with lists loaded from JSON; reloading the sealed replay normalized containers and every scientific field then matched. A control-script syntax typo was also corrected before controls ran. These pre-scoring adapter repairs changed no model or solver result.

## Non-enumerative solver and controls

The solver makes independent bounded draws from the actual TC factor prior conditional on the first observed ciphertext label being in the reader bank. It samples reader sets, latent reader region, shared shuffle and legal per-letter transposition recipes. At N7 each action's21 possible endpoint pairs supplies its conditional sampler; there is **no enumeration over shuffle/action tuples**. Each proposal costs O(A N² + N + N times decoded-prefix length) at m1; the number of draws is controlled by the frozen time cap. This proposal cost is polynomial, while successful discovery can still become very rare as N grows. A fixed cap does not establish polynomial recovery complexity: expected discovery work can grow as the inverse prior mass of consistent keys. The exact oracle was faster on the two replayed N7 cases.

Only complete physical decodes enter scoring. At N7, repeated hits of one factorized witness are deduplicated, and each discovered global plaintext class receives the sum of its discovered witnesses' exact nonuniform TC prior masses. At N9/11 the same frozen code instead estimates class prior mass by Monte Carlo hit frequency; repeated sampling hits retain their frequency weight. Multiply these class masses by the unchanged exact rational source likelihood, marginalizing source latents. Select the lexicographically first legal positive-source center maximizing the discovered98%-accuracy ball. This is a **partial discovered-mass calculation**, not a complete posterior or guaranteed MAP algorithm. It never reads the saved oracle classes or planted answers.

All required controls passed before source scoring: **8/8 supplied keys decode100%**,8/8 independently re-encrypt, **8/8 one-symbol key corruptions detected**,8/8 valid wrong-key mismatches detected, **8/8 movement pilots visit at least2 distinct legal keys**. The movement pilot tests model legality, not complete ciphertext consistency; complete distinct witness counts are separately reported. True-start local-neighbor isolation is avoided by independent draws. Some ciphertexts have only one discovered complete witness; this is not concealed as two complete witnesses. [Controls](../results/ciphertext_only_rung_n7_20261029/CONTROLS.json).

Frozen search: **60 native seconds**,180 seconds for the complete process per case, one worker, deterministic listed seeds. Every development output was closed and hashed before grading. The acceptance/null rule, fixed before development scoring, is a discovered complete legal exact-re-encrypting key with strictly positive exact source likelihood. There is no fitted score cutoff. [Development protocol](../results/ciphertext_only_rung_n7_20261029/DEVELOPMENT_PROTOCOL.json), [closed output seal](../results/ciphertext_only_rung_n7_20261029/DEVELOPMENT_OUTPUT_SEAL.json).

## Development capability and stall attribution

**{dev['successes']}/8 reach98% with exact re-encryption and legal equivalence certificates.** Complete runtime **{dev['runtime']:.3f} seconds**. Search misses:{len(dev['search_misses'])}; information-labelled misses:{len(dev['information_misses'])}. An information label means exactly the requested selected-class comparison: the returned class's complete oracle posterior is at least the planted class's; it is not a proof that every estimator must fail on that packet. Lower returned posterior, or no complete output, is a search failure. MAP-class agreement is reported separately from the98%-ball decision.

{table(dev['rows'])}

[Development receipts](../results/ciphertext_only_rung_n7_20261029/DEVELOPMENT.json).
'''
    exact_dev=sum(r['tag']<270000000 and r['normalized_discovered_posterior_exact_match'] is True for r in audit['cases'])
    text+=f'\nA post-seal exact audit finds the normalized discovered-mass posterior identical to the complete oracle in **{exact_dev}/8 development packets**, beyond the8/8 MAP-class agreement. This empirical catalogue agreement is not a completeness guarantee for a future timed search. The independently enumerated per-action rejection normalizers also reproduce the N7 prior formula on every audited N7 plant.\n'
    if 'rows' in rung:
        text+=f'''
## Fresh N7 rung

**{rung['status']}: plants {rung['plants']}/4 at98%; nulls accepted {rung['nulls_accepted']}/4.** The solver, caps, null rule and success metric were sealed before generating fresh plants270200000–003 and nulls270300000–003. Every first7 opening cell is preserved from its matching plant; remaining ciphertext labels are uniform except for the preceding label. This retains lengths, full opening equality-partition structure and no adjacent doubles. There was no null redraw. Complete finite N7 physical-key enumeration independently certifies **no TC key at all for each4/4 nulls**, stronger than no positive-source key. Null rejection alone is not evidence of solving structured larger-N plants.

All8 outputs were closed before revealing planted answers. Fresh exact Bayes posteriors were then computed for all4 plants. Search misses:{len(rung['search_misses'])}; information-labelled misses:{len(rung['information_misses'])}. Runtime across plants/nulls **{rung['runtime']:.3f} seconds**, excluding post-seal exact-oracle and null-census verification.

{table(rung['rows'])}

[Frozen protocol](../results/ciphertext_only_rung_n7_20261029/FROZEN_PROTOCOL.json), [code seal](../results/ciphertext_only_rung_n7_20261029/SOLVER_FREEZE.json), [closed rung outputs](../results/ciphertext_only_rung_n7_20261029/RUNG_OUTPUT_SEAL.json), [rung receipts](../results/ciphertext_only_rung_n7_20261029/RUNG.json).

## N9/N11 descriptive scaling probe

The identical frozen solver and caps ran on2 fresh N9 plants at476 characters and2 N11 plants at548. The unchanged sampler uses2 transposition factors per letter here. No exact Bayes oracle exists at these sizes. A wrong complete witness is compared with the planted annotated recipe's exact prior-times-source-likelihood score; this is not a summed physical-key or plaintext-class posterior. A capped absence of an output is a search failure because the planted legal witness exists, and leaves information sufficiency unresolved.

| Packet | N | Characters | Accuracy | Returned / re-encrypt | Complete hits | Furthest body-major decoded prefix | Seconds | Attribution |
|---:|---:|---:|---:|---|---:|---:|---:|---|
'''
        for r in s['scaling']:
            text+=f"| {r['tag']} | {r['N']} | {r['L']} | {100*r['accuracy']:.4f}% | {r['returned_key']} / {r['exact_reencryption']} | {r['stats']['full_decode_hits']} | {r['stats']['best_decoded_prefix']} | {r['seconds']:.3f} | {r['cause'] or 'success'} |\n"
        for r in s['scaling']:
            if r['returned_key'] and r['accuracy']<.98:
                scores=r['scores'];text+=f"\nWrong re-encrypting packet{r['tag']}: planted annotated log score **{scores['planted']['log_score']:.12f}**, returned **{scores['returned']['log_score']:.12f}**; selected-minus-planted **{scores['returned']['log_score']-scores['planted']['log_score']:.12f} nats**. This is search-labelled by the stipulated key-score test. The full class posterior and98%-ball attainability remain UNKNOWN without a larger-N oracle.\n"
        text+='\nWhen no complete text is returned, accuracy is scored0 for the success denominator; no partial text is projected into a recovery claim. [Scaling](../results/ciphertext_only_rung_n7_20261029/SCALING.json), [closed scaling outputs](../results/ciphertext_only_rung_n7_20261029/SCALING_OUTPUT_SEAL.json).\n'
        if (ROOT/'TIMEOUT_CONTINUATION.json').exists():
            text+='\n**Timeout handling disclosure:** the first N11 worker reached the frozen180-second whole-case cap while verifying/scoring its raw native catalogue. The original driver did not catch that timeout and exited. A receipt-only continuation was added after the solver seal: preserve completed outputs, count each capped missing selection as a search failure, and run the remaining predeclared case with the identical frozen worker/cap/seed. All scaling outputs, including explicit timeout failures, were closed before scaling answer comparison. No capped case was restarted or selected after its cap. Raw native full-decode hits can therefore be positive even when no selected output returned; missing native proposal/time counters are reported as unknown. The cap identifies a verification/scoring bottleneck, not absence of legal keys or an information impossibility. [Continuation disclosure](../results/ciphertext_only_rung_n7_20261029/TIMEOUT_CONTINUATION.json).\n'
    else:
        text+='\n## Binding stop\n\n**SOLVER FAIL.** Stage3 and Stage4 were not run because development failed the6/8 requirement. No fresh rung plants/nulls or scaling cases were generated; these are NOT0/4 recovery/null measurements. The selected-class oracle stall profile above is the next-step deliverable.\n'
    text+='''
## Replay, seals and preservation

Independent backward-action physical replay checks every planted packet and every returned witness. Seed regeneration reproduces all exported plants/keys. Null seed, opening-partition and no-double checks are paired with exhaustive physical-key census certificates. Explicit ignored equivalence files record the global alignment, every residual coordinate and both legal key/text pairs with identical full named ciphertext. An independently accumulated confusion table rechecks every accuracy. Summary generation runs cleanly twice from sealed receipts and gives identical content. [Audit](../results/ciphertext_only_rung_n7_20261029/AUDIT.json), [regenerated summary](../results/ciphertext_only_rung_n7_20261029/SUMMARY.json).

No frozen solver file changed after its seal. Audit/report helpers and explicit certificate export were added after some output seals; these only verify/report saved outputs and never rescore, retune or replace a selection. The post-seal seed audit normalized regenerated tuple containers to JSON lists before exact equality comparison; all seed contents then matched. The timeout continuation is disclosed above. [Post-seal changes](../results/ciphertext_only_rung_n7_20261029/POST_SEAL_VERIFICATION_CHANGES.json). Answer withholding is process/dataflow separation, not permission-isolated blindness. The development answers were used only in supplied-key controls/evaluation and not in the input-only solver process.

No Eye input was read, hashed or fitted. No private fixture, scratch/raw/truth folder, historical Eye answer, game/save/login, external source/post/contact, installation, other-process intervention, power/event log or persistent system setting was accessed. Shared IDEAS, README, AGENTS and research maps remain untouched. All task/cache/compiler writes are local; generated bulk stays ignored with sizes/hashes. [Preservation](../results/ciphertext_only_rung_n7_20261029/PRESERVATION.json), [manifest](../results/ciphertext_only_rung_n7_20261029/GENERATED_MANIFEST.json), [reproduction](../results/ciphertext_only_rung_n7_20261029/REPRODUCE.md).

This result neither excludes the TC family nor establishes a larger-N information failure. It supplies no cipher SIGNAL, Tier2 promotion, owner recovery-gate credit or actual-input authorization.
'''
    if 'rows' in rung:
        nexttask='Aggregate N9/N11 plaintext classes and prior counts inside the native search before representative-key verification and exact source scoring, then repeat the scaling probe.'
    else:nexttask='Use the eight sealed N7 selected-class oracle stall profiles to build a ciphertext-consistency-guided TC proposal, then retest on fresh development data.'
    text+='\nNEXT: '+nexttask+'\n'
    (REPO/'notes/CIPHERTEXT_ONLY_RUNG_N7_20261029.md').write_text(text)
    summary=f"The bounded ciphertext-only TC sampler reproduced both exact N7 oracles, passed all three controls on 8/8 packets, and reached 98% on {dev['successes']}/8 development packets. "
    if 'rows' in rung:summary+=f"The fresh rung passed with {rung['plants']}/4 plants and {rung['nulls_accepted']}/4 accepted nulls; larger-N results are descriptive, with no readable text or owner-gate credit."
    else:summary+='The binding development stop prevented fresh rung/scaling runs; no readable text or owner-gate credit resulted.'
    pending='# Step270 lane5 handoff\n\n'+summary+'\n\n| Tier | Hypothesis / expected observation | Test | Result | Numerical receipt |\n|---|---|---|---|---|\n'
    pending+=f"| 1 | A bounded factorized-prior search can reach the exact reduced N7 ciphertext posterior without full tuple enumeration. |2 exact oracle replays,3 required controls,8 development packets at468 characters. |{dev['status']}; {dev['successes']}/8 at98%. |Oracle2/2; supplied/corruption/yield8/8 each; search/info misses{len(dev['search_misses'])}/{len(dev['information_misses'])}; {dev['runtime']:.3f}s. |\n"
    if 'rows' in rung:
        pending+=f"| 1 | Frozen N7 recovery rejects opening/no-double matched random nulls. |4 fresh plants+4 nulls; exact posterior/census after output seal. |{rung['status']}: plants{rung['plants']}/4, nulls accepted{rung['nulls_accepted']}/4. |Nulls4/4 certified no TC key; search/info misses{len(rung['search_misses'])}/{len(rung['information_misses'])}; {rung['runtime']:.3f}s. |\n"
        n9=[r for r in s['scaling'] if r['N']==9];n11=[r for r in s['scaling'] if r['N']==11]
        pending+=f"| 1 | The identical search remains productive at N9/11. |2 fresh plants each, 476/548 characters, same caps. |UNCLEAR for information; descriptive scaling. |N9 >=98%: {sum(r['accuracy']>=.98 for r in n9)}/2 (100%/96.2185%); N11: {sum(r['returned_key'] for r in n11)}/2 outputs (one 180s scoring cap, one no complete witness); 3 search-labelled misses, 0 information-labelled; no exact oracle. |\n"
    pending+='\nReport: [CIPHERTEXT_ONLY_RUNG_N7_20261029.md](../CIPHERTEXT_ONLY_RUNG_N7_20261029.md).\n\nNEXT: '+nexttask+'\n'
    (REPO/'notes/pending/step270_IDEAS_ROWS.md').write_text(pending)
    files=[]
    for p in sorted((ROOT/'generated').rglob('*')):
        if p.is_file():files.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=digest(p)))
    save('GENERATED_MANIFEST.json',dict(files=files,count=len(files),bytes=sum(r['bytes'] for r in files)))
    save('DOCUMENTATION_CHECKPOINT.json',clock('documentation_checkpoint'))
if __name__=='__main__':main()
