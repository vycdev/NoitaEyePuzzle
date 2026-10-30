"""Post-seal factual report supplement; never changes the frozen experiment."""
import json
from common import ROOT,REPO,save,clock,digest
from report436 import render

def main():
    load=lambda p:json.loads((ROOT/p).read_text())
    pilot=load('PILOT.json');dev=load('DEVELOPMENT.json');rung=load('RUNG.json');lm=load('LM_ENTROPY.json')
    data=dict(verdict=load('VERDICT.json')['verdict'],lm=lm,pilot=pilot,development=dev,rung=rung,forecast={})
    text=render(data)
    replacements={
        'step436':'step 436','Tier1, lane3':'Tier 1, lane 3','set to1':'set to 1','All349':'All 349','lane5':'lane 5',
        'packet349200000':'packet 349200000','No418 or425':'No 418 or 425',
        'AEIOUYÄÖÅ;1':'AEIOUYÄÖÅ; 1','PQRSTVWXZ;2':'PQRSTVWXZ; 2',
        'books:1400':'books: 1400','first60%':'first 60%','them,60':'them, 60','plants;75':'plants; 75',
        'bits/character**':' bits/character**','Add1/2':'Add 1/2','add1/2':'add 1/2','each52':'each 52',
        'uniform iid3':'uniform iid 3','body0':'body 0','unchanged349':'unchanged 349','min2/max4':'min 2/max 4',
        'independent60':'independent 60','seeds,420':'seeds, 420','Fraction98%ball':'Fraction 98% ball','at.8':'at 0.8',
        'the99th':'the 99th','under200':'under 200','all200':'all 200','first7':'first 7','exactly as349':'exactly as 349',
        'is349’s':'is 349’s','and98%bar':'and 98% bar','at98%':'at 98%','Shared README,IDEAS,AGENTS':'Shared README, IDEAS, AGENTS',
        'least3/4':'least 3/4','and0/4':'and 0/4'
    }
    for old,new in replacements.items():text=text.replace(old,new)
    pilotlines=['', '| Plant | A/B/O correct characters | Exact planted rank A → B → O | Entropy A−B | B truth posterior gain |',
        '|---:|---|---|---:|---:|']
    for r in pilot['rows']:
        arms=r['arms'];acc='/'.join(f'{arms[a]["accuracy"]:.4%}' for a in ['A','B','O']);ranks=' → '.join(str(arms[a]['planted_rank']) for a in ['A','B','O'])
        pilotlines.append(f'|{r["tag"]}|{acc}|{ranks}|{r["entropy_bits_gained"]:.6f} bits|{r["planted_log2_posterior_gained"]:.6f} bits|')
    pilotlines += ['',
        'Both planted classes were discovered. The catalogues contain 648 and 2 classes. A, B and O each pass the 98% physical/certificate test on both plants; only A on the first plant selects the exact planted class. B and O each return nine certified residual differences per plant. B removes **zero** classes through opening cribs, as the reset argument predicts. There are no pilot misses at the 98% bar to classify as DISCOVERY or POSTERIOR.',
        '',
        f'Mean pilot entropy reduction is **{pilot["mean_entropy_bits_gained"]:.6f} bits**. This is not a development result. B’s planted posterior falls from 0.149974 to 0.000024620 on the first plant and from 0.307692 to 0.000003482 on the second. The prior becomes more concentrated while ranking truth no better.',
        '',
        'The mandatory oracle check fails **0/2** under its frozen definition: exact planted centre selected, or exact-class rank raised by at least ten places. O raises the first planted class from rank 4 to rank 1, a gain of three places, and leaves the second at rank 2. Neither exact planted centre is selected. Since the starting ranks are 4 and 2, a ten-place improvement is impossible in these pilot catalogues.',
        '',
        'The post-seal diagnosis distinguishes the objectives. On the first plant O gives the planted class posterior 0.629191, versus 0.370685 for the selected centre, but the selected centre covers slightly more 98% ball mass: **0.999918290 versus 0.999890121**. On the second plant the two balls have identical catalogue membership and the lexicographic rule chooses the alternative. Consequently **ORACLE_CANNOT_SEPARATE is a procedural pilot stop, not evidence that every prior is powerless or that the texts are universally too short**. No selection rule was changed and no new trial was run after this diagnosis.',
        '',
        'The null yields no complete catalogue class after four seeds and is unreadable in A/B/O: **0/1**. All 200 random-key baseline decodes on that null are incomplete, so its threshold is −infinity. The two plant baselines also have 0/200 complete decodes. This readability rule is therefore only a complete-witness screen in this pilot, not calibrated natural-language discrimination.',
        '',
        f'Pilot compute takes {pilot["seconds"]:.3f} seconds, including the paired rescoring and controls. Outputs for all three cases were sealed before grading. [Post-seal diagnosis](../results/language_prior_rung_c_n9_20261030/PILOT_DIAGNOSIS.json).', '']
    text=text.replace('\n## Development\n','\n'+'\n'.join(pilotlines)+'\n## Development\n')
    start=text.index('Status: **NOT RUN**; successes at 98%:')
    end=text.index('\nA zero/absent planted-class mass',start)
    text=text[:start]+'**NOT RUN.** No development plants were generated. The binding Stage 2 oracle-power stop forbids Stage 3 even though ample time remains. Development A/B x/8 and development posterior bits gained are **unmeasured**, not 0/8. C was omitted.\n'+text[end:]
    start=text.index('Status: **NOT RUN**. Plants:')
    end=text.index('\n## Receipts and limits',start)
    text=text[:start]+'**NOT RUN.** No fresh plants or nulls were generated; rung plants x/4 and nulls y/4 are unmeasured. Development never passed because the pilot stopped first.\n'+text[end:]
    audit=load('FINAL_AUDIT.json');replay=load('INDEPENDENT_REPLAY.json');c=clock('final_report_checkpoint')
    text+='\nIndependent JavaScript replay passes '+str(replay['certificates'])+' certificates / '+str(replay['independent_physical_characters'])+' emitted characters across planted and returned witnesses, including the pre-pilot positive/negative rehearsals. All frozen and stage-output hashes remain intact. All '+str(audit['exact_planted_bodies_checked'])+' complete pilot plaintext bodies were checked against every training and validation book span: **zero exact substring leaks**. The conditional LM tables normalize within '+str(audit['LM_conditional_normalization_max_error'])+'.\n'
    text+='\nThe final pre-pilot seal followed an earlier pre-pilot seal after correcting only a report factor-count typo and adding explicit residual/below-98% certificate rehearsals. No pilot existed at either revision; the model, source, solver, arms, budget and success rule were unchanged. Both freeze timestamps remain in CLOCK; only the final seal is operative. The frozen report renderer is preserved; this factual supplement was added after the sealed pilot.\n'
    text+=f'\nResearch stopped at **1035.015 charged seconds**; report/audit closeout checkpoint **{c["awake_seconds"]:.3f} seconds**, UTC **{c["utc"]}**. No helper process remains. Artifact-budget validation, commit and push remain charged to the same four-hour cap.\n'
    text+='\nNEXT: Freeze a fresh N9 language pilot with a class-MAP oracle power check, retaining the same 98% ball recovery grading and physical equivalence certificates.\n'
    dest=REPO/'notes/LANGUAGE_PRIOR_RUNG_C_N9_20261030.md';dest.write_text(text)
    pending='''The order 5 language prior beat the uniform v4 marginal on heldout book text, but the frozen oracle power check stopped the two-plant pilot before development or a fresh rung. All three arms recovered at least 98% on both pilot plants and the null was unreadable; no human-readable text or Eye result appeared.

| Tier | Hypothesis | Expected observation / test | Result and numerical line | Scope / receipts |
|---|---|---|---|---|
| 1 / step436-language | Mapped book n-grams provide information absent from the v4 synthetic-symbol marginal. | Nine pinned books, disjoint 60% training / 15% validation / 20% plant spans; fixed vowel/consonant/space map; orders 1–5, add 1/2. | PASS marginal precheck: best order 5 = 1.127957368 versus v4 body-0 marginal 1.584962501 bits/character, gain 0.457005132; 917,020 heldout symbols. | Full packet likelihoods differ; not an unicity or crib-bit law. [Report](../LANGUAGE_PRIOR_RUNG_C_N9_20261030.md), [LM](../../results/language_prior_rung_c_n9_20261030/LM_ENTROPY.json). |
| 1 / step436-rungc | A book prior plus opening equality cribs rescues frozen-v4 N9 posterior misses. | Same v4 catalogue/budget; A unchanged, B replaces source prior, O plant-trained pilot control; seal before grading; binding O exact centre or rank+10 check. | ORACLE_CANNOT_SEPARATE: pilot A/B/O 2/2 at98%, null0/1 readable; O ranks4→1 and2→2 but exact centres0/2. B entropy reduction mean1.956958 bits while planted log-posteriors fall12.572602/16.431212 bits. DEV/RUNG NOT RUN. | Both plants already passA; no98%-miss rescue measured. Opening cribs remove0 classes and are implied by common-reset ciphertext prefixes. O rank1 but larger98%ball chooses alternative; not a proof of a universal prior limit. All18 pilot bodies have0 exact training/validation substring leaks;9 certificates/8,568 independent replayed characters pass. Synthetic three-class text only; no Eye read/hash/fit or owner-gate credit. [Pilot](../../results/language_prior_rung_c_n9_20261030/PILOT.json), [diagnosis](../../results/language_prior_rung_c_n9_20261030/PILOT_DIAGNOSIS.json). |

NEXT: Freeze a fresh N9 language pilot with a class-MAP oracle power check, retaining the same 98% ball recovery grading and physical equivalence certificates.
'''
    (REPO/'notes/pending/step436_IDEAS_ROWS.md').write_text(pending)
    save('REPORT_RECEIPT.json',dict(report_sha256=digest(dest),frozen_renderer_sha256=digest(ROOT/'report436.py'),postseal_factual_supplement_sha256=digest(ROOT/'finish436.py'),checkpoint=c))

if __name__=='__main__':main()
