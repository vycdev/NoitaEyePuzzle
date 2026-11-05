"""Render compact evidence tables directly from the final versioned receipts."""
from gp1040_common import *
def prose_spacing(text):
    chunks=re.split(r'(\]\([^)]+\))',text)
    for i,s in enumerate(chunks):
        if s.startswith(']('):continue
        s=re.sub(r'(?<=[a-z])(?=\d)',' ',s)
        s=re.sub(r'(?<=\d)(?=[A-Za-z])',' ',s)
        s=s.replace('ArmB','Arm B').replace('9592/5','959 2/5').replace('%P_','% P_').replace('%word','% word').replace('v 1','v1').replace('v 2','v2')
        s=re.sub(r',(?=\d)',', ',s) if not re.search(r'\d,\d{3}',s) else s
        s=s.replace('EN0.','EN 0.').replace('FI0.','FI 0.').replace('every*_V1','every *_V1').replace(' e-14','e-14')
        chunks[i]=s
    return ''.join(chunks)
def main():
    p=read(R/'PRIORS1040.json');v=read(R/'PRIOR_VERIFICATION1040.json');plants=read(R/'PLANTS1040.json');recount=read(R/'RECOUNT1040.json');res=read(R/'RESERVATIONS1040.json');initial=read(R/'PRIORS1040_V1.json')
    loss=[];selected=[]
    for d in p['heldout']:
        z=d['per_first_n'][11];loss.append('|A{} {}|{}|{}|{:.6f}|{:.6f}|{:.6f}|{:.6f}|{}|'.format(d['A'],'English'if d['A']==27 else'Finnish',', '.join(str(t['book'])for t in d['heldout_books']),d['starts'],z['order5_bits'],z['P_LONG_bits'],z['P_WORD_bits'],d['gain_first12_bits'],'Pass'if d['passes']else'Fail'))
        for n in[1,4,8,12,16,24,32]:
            z=d['per_first_n'][n-1];selected.append('|A{}|{}|{:.6f}|{:.6f}|{:.6f}|'.format(d['A'],n,z['order5_bits'],z['P_LONG_bits'],z['P_WORD_bits']))
    rows=[]
    for c in plants['cases']:
        cert=read(c['null_certificate']['path']);bids=sorted({s['book']for body in c['source']['sources']for s in body['segments']})
        rows.append('|{}|A{}|{}|{}|{}|{}|{}|'.format(c['case'],c['A'],', '.join(map(str,bids)),c['source']['candidate_starts'],len(c['source']['joins']),cert['changed'],len(cert['blocks'])))
    chars=sum(z['characters']for z in v['checks']);maxerr=max(z['max_per_character_error_bits']for z in v['checks']);en=p['heldout'][0]['gain_first12_bits'];fi=p['heldout'][1]['gain_first12_bits']
    text=f'''**PRIOR_NO_GAIN. No readable message was recovered; no GROW2, P1, owner-gate or Eye call ran.** On the corrected fresh sentence-start test, P_WORD improves English by **{en:.6f} bits/character** and Finnish by **{fi:.6f}** over the first 12 characters. Both alphabets must improve by at least 0.15; Finnish fails. The instructed plants-only stop applies. No growth or cipher-family exclusion is inferred.

Owner/orchestrator step 1040, lane 3; UTC start **2026-11-05 00:32:09**. Stage0 finishes at00:43:55; the corrected prior test at01:00:39; corrected plants seal at01:02:20. These are within the20/60/95-minute stage limits. Every elapsed UTC second is charged, plus60seconds conservatively covering short metadata/compile/IO overlaps. The ceiling is200machine minutes including20for closeout, inside four awake hours. [CLOCK1040](../results/grow_prior_1040_20261105/CLOCK1040.jsonl), [ACCOUNTING1040](../results/grow_prior_1040_20261105/ACCOUNTING1040.json) and [RESOURCE1040](../results/grow_prior_1040_20261105/RESOURCE1040.json) retain the timing and owned-helper history. All model fits, evaluations and physical checks are serial; all helpers finish.

[PINS1040](../results/grow_prior_1040_20261105/PINS1040.json) authenticates GROW2, ArmB's unchanged8192frontier/ranking code, MODELS1013order5assets, the1023grader,1019P1binary,959framing metadata,947/759null kernels with1025E1/W1mask predicate, and old sealed plants/nulls, arm selection and truth ranks. The expected Eye hash comes only from committed metadata; no Eye payload is opened or hashed. Supplementary wrapper/oracle hashes are recorded at close and checked against their stage0revision, with timing explicit in [SUPPLEMENTARY_PINS1040](../results/grow_prior_1040_20261105/SUPPLEMENTARY_PINS1040.json).

The corrected1035filter excludes protected namespaces before content discovery. The completed initial freshness audit contains390metadata records,99unique blobs and247explicit ID fields, covering1004and every requested1006–1039step except1009, which has no manifest. An initially broader protected-filtered metadata scan was stopped through its own exec session and replaced by the finite requested-step scan. A final delta also checks current1041–1050metadata where present and finds no foreign training/heldout source descriptor. Exact IDs, source hashes, roles and snapshots are in [RESERVATIONS1040](../results/grow_prior_1040_20261105/RESERVATIONS1040.json) and [FRESHNESS_DELTA1040](../results/grow_prior_1040_20261105/FRESHNESS_DELTA1040.json). Training and valid heldout books are disjoint from plants, old heldout books,1013/1025/1029and all audited prior source/reservation IDs and hashes. PG56900/56902/56903/56904are unused; protected jobs, copies and aliases are untouched.

The first source extractor had a real implementation error: it admitted paragraph headings/table-of-contents fragments as clause starts and used clause/paragraph starts where the heldout test required sentence starts. The initial gains, EN0.138318/FI0.187521, are preserved as **invalid development measurements**, not valid sentence-start gate evidence. The first plant/key/null seals and all outputs are preserved. [SOURCE_QUALITY_CORRECTION1040](../results/grow_prior_1040_20261105/SOURCE_QUALITY_CORRECTION1040.json) records the correction before fresh testing; every*_V1receipt remains committed and every v1bulk asset remains ignored and hashed.

The correction filters punctuation boundaries, rejects abbreviation/Roman-heading/frontmatter starts, and requires a substantial following paragraph. Heldout starts additionally follow sentence-ending punctuation and begin with an uppercase letter. Four entirely fresh heldout books replace the exposed invalid sample. The same eight training books per alphabet are refitted under the corrected clause/sentence classifier; both model definitions and all hyperparameters remain fixed, with no score-guided mixture or source-subset tuning. Finnish plant sources change from the short medical/poetry pair to the other two explicitly unplanted preferred Finnish books because the corrected first pool has no complete fork skeleton. This source-availability change uses no language score. The correction is checkpointed and pushed before the new model calls.

P_LONG is an order9character model with contexts0–8, absolute discount0.75, suffix interpolation and an explicit sentence/clause-start token. P_WORD is70%P_LONG plus30%word-prefix completion, smoothed through unigram then preceding-word counts with concentration10. Both are normalized next-character distributions. At most2000training starts per book contribute their own following160normalized characters. Corrected training contains2,534,080English and1,177,440Finnish characters. The prospective GROW2 score keeps the1029convention of counting each opening character once per body. The score-only engine copy compiles but is never executed, so no new engine-equivalence or recovery-power claim is made.

First12heldout log loss in bits per character:

|Alphabet|Fresh heldout PG books|Starts|Order5|P_LONG|P_WORD|Best gain|Gain>=0.15|
|---|---|---:|---:|---:|---:|---:|---|
{chr(10).join(loss)}

Full cumulative first1–32tables are in [PRIORS1040](../results/grow_prior_1040_20261105/PRIORS1040.json); selected checkpoints are:

|Alphabet|First characters|Order5|P_LONG|P_WORD|
|---|---:|---:|---:|---:|
{chr(10).join(selected)}

An independent scalar Python reader recomputes every target-character probability from the serialized counts and every cumulative row, including the exact frozen order5baseline. All **{chars:,}** corrected heldout characters agree within **{maxerr:.3g}bits**. [PRIOR_VERIFICATION1040](../results/grow_prior_1040_20261105/PRIOR_VERIFICATION1040.json) reproduces the stop. Another128,000characters from the invalid development sample were independently verified earlier and retain no sentence-start gate credit. All used heldout books are now exposed and cannot validate a model tuned after seeing these results.

Four corrected exposed plants and four matched nulls are sealed in [PLANTS1040](../results/grow_prior_1040_20261105/PLANTS1040.json). Body lengths are98/102/117/101/136/123/118/119/113, and all36pairwise forks have the9592/5/9/20/24topology. The builder first searches genuine source prefixes and then minimizes permitted joins across the full topology. Every corrected plant needs six joins: bodies0/1/2at24and6/7/8at20; each affected body has one join at a word boundary followed by another recorded clause/sentence start. Bodies3/4/5have none. **No join occurs before20**, including the required first12letters. Every continuation follows its own book text exactly. Both plants of a language share a two-book pool, so these are correlated exposed controls, not independent-book gate plants.

|Plant|Alphabet|Actual source books|Eligible starts|Joins|Null changed characters|Discovered isomorph blocks|
|---:|---|---|---:|---:|---:|---:|
{chr(10).join(rows)}

No later copied-passage joins are added. One naturally occurring detector-eligible isomorph block exists in plant2and is preserved; the other three block checks are vacuous. The pinned null builder preserves histograms, all36forks, fixed borders, no doubles and the exact E1/W1mask. Independent checks pass every change floor and block certificate. These certify matched construction; null readability and growth extinction are unmeasured.

The independent origin-to-site consumer reconstructs a legal naming and exactly re-encrypts all **4108corrected plant characters** under supplied legal A4keywords; the separate original full keys also re-encrypt exactly. Every body is reconstructed from its public-book offsets and declared join. [RECOUNT1040](../results/grow_prior_1040_20261105/RECOUNT1040.json) authenticates eight physical native calls—four corrected and four preserved development controls—four prior-training calls, four heldout evaluations, eight null-construction calls and eight isomorph-discovery calls across both source versions. The initial zero-prefix checker runs and failed precheck before any new physical call are not search calls. There are **zero growth calls, zero emitted prefixes and zero prefix re-encryption obligations**; the empty prefix audit earns no decoder credit.

|Planned measurement|Plant0|Plant1|Plant2|Plant3|
|---|---|---|---|---|
|Order5on new plants: true depths|Not run|Not run|Not run|Not run|
|New prior on new plants: true depths|Not run|Not run|Not run|Not run|
|New prior on sealed1029plants: true depths|Not run|Not run|Not run|Not run|
|New prior on new nulls: end depths|Not run|Not run|Not run|Not run|

The16-call replay is **NOT_ADMITTED**, with empty output seals and explicitly unmeasured ranks at8/12/16/20/24. No first-loss event, true-letter rank, body-group anatomy or competing grown prefix exists for this step. [REPLAY_PROTOCOL1040](../results/grow_prior_1040_20261105/REPLAY_PROTOCOL1040.json), [GRADES1040](../results/grow_prior_1040_20261105/GRADES1040.json) and [STOP_ANATOMY1040](../results/grow_prior_1040_20261105/STOP_ANATOMY1040.json) record the stop, not a depth0failure. Neither JOINS_WERE_WALL nor PRIOR_HELPS nor SAME_WALL is established. [PILOT1040](../results/grow_prior_1040_20261105/PILOT1040.json) is unadmitted; no pilot books are planted, no owner-gate protocol is frozen and no Eye task is admitted. The remaining preferred English reservations stay unused; any future pilot would need fresh Finnish books. The owner98%-plus-certified-equivalence/exact-reencryption/readable-null rule remains unchanged.

All bulk public texts, counts, inputs, keys, certificates, binaries, caches and retained earlier versions stay ignored and hashed in [GENERATED_MANIFEST1040](../results/grow_prior_1040_20261105/GENERATED_MANIFEST1040.json). [CHECKS1040](../results/grow_prior_1040_20261105/CHECKS1040.json) records syntax, pins, manifest, likelihood, null and physical checks. Stage checkpoints and closeout are committed and pushed after staged artifact-budget checks. Only owned task files and [step1040handoff](pending/step1040_IDEAS_ROWS.md) are edited; shared ledgers, README, AGENTS and research map are unchanged, and no map build runs. No private fixture, Eye payload, protected job, game/save/login, installation, contact, external research post, system/power change or event-log access occurs.

NEXT: Develop a Finnish subword opening prior on disjoint development books and validate it on fresh sentence-start books before resuming GROW2.
'''
    (ROOT/'notes/GROW_PRIOR_20261105.md').write_text(prose_spacing(text))
    pending=f'''The corrected opening model improves English by{en:.4f}bits per character but Finnish by only{fi:.4f}, below the required0.15, so no opening-growth search ran. Four corrected synthetic plants and four matched nulls are sealed and independently checked, while the first extractor's invalid samples and results are preserved and clearly marked.

|Tier|Step|Idea / test|Result|Evidence and limit|
|---|---:|---|---|---|
|1|1040|Order9sentence/clause character prior plus word-prefix mixture, with fresh sentence-only heldout books|PRIOR_NO_GAIN|First12loss EN: order5{p['heldout'][0]['per_first_n'][11]['order5_bits']:.6f}, P_LONG{p['heldout'][0]['per_first_n'][11]['P_LONG_bits']:.6f}, P_WORD{p['heldout'][0]['per_first_n'][11]['P_WORD_bits']:.6f}; FI:{p['heldout'][1]['per_first_n'][11]['order5_bits']:.6f}/{p['heldout'][1]['per_first_n'][11]['P_LONG_bits']:.6f}/{p['heldout'][1]['per_first_n'][11]['P_WORD_bits']:.6f}. Gains{en:.6f}/{fi:.6f}; BOTH required>=.15. Independent{chars:,}character audit agrees. Initial heading/clause-contaminated test preserved as invalid development; classifier corrected, fixed model definitions refit, entirely fresh heldout books used. No growth/P1/gate/Eye calls or readable recovery. [Report](../GROW_PRIOR_20261105.md), [priors](../../results/grow_prior_1040_20261105/PRIORS1040.json).|
|1|1040|Corrected natural-fork source plants with exact nine-body lengths and2/5/9/20/24forks|PLANTS_ONLY_CERTIFIED|Four corrected plants/four nulls; six disclosed joins per plant at20/24, none before20and at mostone/body. Every other character follows its own public-book continuation. Histograms,36forks,parent isomorph blocks,E1/W1masks and change floors independently checked. All4108corrected characters re-encrypt under supplied legal keys. Old seals preserved. True ranks/depths and null end depths unmeasured after prior stop; no family or gate credit. [Plants](../../results/grow_prior_1040_20261105/PLANTS1040.json), [recount](../../results/grow_prior_1040_20261105/RECOUNT1040.json).|

NEXT: Develop a Finnish subword opening prior on disjoint development books and validate it on fresh sentence-start books before resuming GROW2.
'''
    (ROOT/'notes/pending/step1040_IDEAS_ROWS.md').write_text(prose_spacing(pending))
if __name__=='__main__':main()
