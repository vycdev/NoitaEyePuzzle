"""Delivery-only rendering, reproducibility and compact manifests."""
from common import *
import collections,platform,re,subprocess,sys
from fractions import Fraction
import numpy as np,scipy

def f(x):return float(Fraction(x))
def dec(x):return f'{f(x):+.6f}'
def interval(x):return '['+', '.join(f'{v:+.6f}' for v in x)+']'
def readable(text):
    words='all|All|The|the|full|count|than|were|by|on|in|with|copies|completed|and|remain|original|delay|is|or|bases|adds|bins|length|least|production|estimates|passed|exact|flagged|excluded|balanced|covering|yielding|used|versus|was|bound|are|range|to|contrast|seed|pooled|standardized|storage|shared|No|Start|cover|states|leverage|difference|reference|change'
    text=re.sub(r'\b('+words+r')(?=[0-9−+])',r'\1 ',text)
    text=re.sub(r',(?=[A-Za-z+\[−])',', ',text)
    text=re.sub(r'(?<=[A-Za-z])(?=[≥≤])',' ',text)
    for before,after in [(' /[',' / ['),(' /en',' / en'),(' /fi',' / fi'),('|00','| 00'),(' /01',' / 01'),(' /10',' / 10'),(' /11',' / 11'),('95%[','95% ['),('R/K20','R/K 20'),('R/K4','R/K 4'),('EN365','EN 365'),('FI393','FI 393'),('R-0.','R -0.'),('K0+0.','K0 +0.'),('SOURCE_BLOCKED.1024','SOURCE_BLOCKED. 1024'),('reversals.2048','reversals. 2048')]:text=text.replace(before,after)
    return text

def main():
    check('delivery_render_before')
    T=get(D/'TABLES.json');B=get(D/'BOOTSTRAP.json');C=get(D/'REFERENCE_COMPARISON.json');L=get(D/'LEVERAGE.json');A=get(D/'ALLOCATION.json');P=get(D/'PILOT.json');power=get(D/'POWER.json');books=get(D/'BIBLIOGRAPHY.json')['candidates'];bybook={str(b['id']):b for b in books};protocol=get(D/'PROTOCOL.json');exact=get(D/'EXACT_TESTS.json')
    comp=C['comparisons']['full'];full=T['full'];largest=f(L['largest_absolute_change']);bookids=L['largest_books'];largestnames=', '.join(bybook[b]['title']+' (PG'+b+')' for b in bookids)
    put(D/'ENVIRONMENT.json',dict(python=sys.version,numpy=np.__version__,scipy=scipy.__version__,node=subprocess.check_output(['node','--version'],text=True).strip(),platform=platform.platform(),machine=platform.machine(),workers=1,numerical_threads=1,
        priority='Initial nice request was denied by sandbox setpriority; acquisition still executed at permitted priority. No retry to change process/system settings. All numerical work remained one worker/thread.',
        initial_harness_events=[dict(action='Second acquisition launch',result='Exclusive BIBLIOGRAPHY_FREEZE open stopped it before any second request; original acquisition continued and completed'),dict(action='Own-shell ps -p $$',result='Sandbox denied; no process inventory obtained, no other-process read or intervention')],
        storage='All task/text/cache/temp/bulk writes repository-local generated; no installs used'))
    # Correct the discovery-only description to avoid claiming an unneeded697
    # receipt dependency: the prompt supplied that contextual result.
    precedents=get(D/'PRECEDENTS.json');precedents['scoped_ledger']='Scoped IDEAS/research-map R63/fresh-book precedents plus completed632/644/661/668/671/675 context;697 legality result was prompt context, not a new source or factory dependency.';put(D/'PRECEDENTS.json',precedents)
    note=f'''# Fresh public books for the R_6_3 corner contrast — step 707

No unknown readable text appeared or was sought. The fixed **12 new prose books (six English, six Finnish)** produced **181/1,024 R_6_3 C5 passes versus39/1,024 K0 passes**. The equal-language/equal-book paired contrast is **{dec(full['equal_language_book_difference'])}**, with fixed-stratum whole-block bootstrap95% interval **{interval(comp['new']['bootstrap']['equal_language_book']['difference'])}**. There was no source blockage, missing block or cap. This is fresh-book evidence for this reference comparison, conditional on a purposive bibliography and the unchanged source/key factories; it is not a random literature sample, Eye fit, family likelihood, mechanism mediation result, new weight or recovery credit.

**Protocol qualification:** scalar threshold equalities were tested before the pilot, but their explicit full1,024-block serialized-consumer replay was added after main. That late replay passed without changing any book, setting, row or result. The independent report rehearsal had one pre-pilot canonical-format fix (`60.0` versus`60` for an exactly integral S2 mean); its initial failure and single corrected replay are retained. Delivery also corrected an auxiliary zero-event bookkeeping interval to count1,024 paired blocks rather than2,048 dependent arm packets. The main scientific point/deletion/bootstrap tables did not change. These qualifications prevent calling the complete workflow a pristine full-protocol pass. See [control chronology](../results/r63_fresh_book_replication_20261030/DELIVERY_CONTROL_COMPLETION.json), [rehearsal attempts](../results/r63_fresh_book_replication_20261030/INDEPENDENT_REHEARSAL_ATTEMPTS.json) and [bookkeeping correction](../results/r63_fresh_book_replication_20261030/DELIVERY_CORRECTIONS.json).

## Prospective sources and adapter

The bibliography, work identities, exclusions, access/drop rules and ordering were recorded before any encoder outcomes. All12 candidates passed: no candidate was dropped, replaced or selected by cipher scores. The excluded reference IDs were1400/1342/5186/11940/13691/13920/36190/7000/45046: Great Expectations; Pride and Prejudice; both language editions of Kalevala; Seitsemän veljestä; Lastuja I–III; Kevät ja takatalvi; Välskärin kertomuksia1; and Koti-satuja Lapsille ja Nuorisolle. The new books are distinct original works, including separate sequels where applicable, rather than alternate URLs, translations or editions of those works. The12 books represent five English and four Finnish authors, with within-author clustering and some authors shared with the old bibliography.

Catalogues identified every selected work as English/Finnish text and public domain in the USA. Every original author died by1932. Only UTF-8 text was downloaded into owned ignored storage on2026-10-30, in12 sequential bounded requests with2-second spacing and no retries/alternate endpoints. The prospectively selected text endpoint was Project Gutenberg's [listed high-speed mirror](https://www.gutenberg.org/MIRRORS.ALL), following its [mirroring route](https://www.gutenberg.org/help/mirroring.html) and [robot-access policy](https://www.gutenberg.org/policy/robot_access.html); the human catalogue site was not scraped for text. No access denial was bypassed. [Frozen bibliography](../results/r63_fresh_book_replication_20261030/BIBLIOGRAPHY_FREEZE.json) and [acquisition/provenance](../results/r63_fresh_book_replication_20261030/BIBLIOGRAPHY.json) contain every landing/text URL, full raw/normalized SHA-256, byte size, retrieval time, language and work identity.

| Language / PG | Author (death) | Original work | Raw bytes | Normalized characters | Main blocks |
|---|---|---|---:|---:|---:|
'''
    for b in books:
        s=T['full']['books'][str(b['id'])]
        note+=f"| {b['language']} /[{b['id']}]({b['landing_url']}) | {b['author']} ({b['author_death']}) | {b['title']} ({b['first_publication']}) | {b['raw_bytes']:,} | {b['normalized_characters']:,} | {s['n']} |\n"
    note+='''
Normalization is exactly the inherited JavaScript rule: strip the first matching Gutenberg START line and first END marker; uppercase; replace maximal runs outside A–Z (EN) or A–ZÄÖÅ (FI) by one ASCII space; trim. There is no accent folding or extra title/contents removal. Python provenance normalization and the actual factory's JavaScript normalization matched for every book. Full pins remain in the bibliography and generated manifests.

The owned adapter copies84 authenticated completed644 closure files, replaces only book-data roots/selectors (`trial%9`→`trial%12` at the book sites) and corresponding language metadata, and exposes the existing `editedSource` function to bypass an otherwise unused TB3 encoding/measurement. Eight excluded trial checks reproduce the inherited complete source, original TC key and RA12 core exactly. Source RNG laws, rejection loops, keys and packet encoder are unchanged. [Exact adapter](../results/r63_fresh_book_replication_20261030/FACTORY_ADAPTER.json), [setup code](../results/r63_fresh_book_replication_20261030/prepare.py), [worker](../results/r63_fresh_book_replication_20261030/worker.cjs) and [frozen protocol](../results/r63_fresh_book_replication_20261030/PROTOCOL.json) record the details.

The TB3/A+BE3 source retains the manufactured opening tree,12% different-character substitutions, `.6` optional copied-motif membership, four forced motif copies and3-token child edits. Body lengths remain98/102/117/101/136/123/118/119/113. EN27 uses `ABCDEFGHIJKLMNOPQRSTUVWXYZ `; FI30 adds `ÄÖÅ` before space. Every body resets to the original83-card deck, empty delay queue and last=−1. R_6_3 retains six ordered disjoint rail pairs and delay3; K0 retains the original core8 actions, zero delay and its guard. Every paired block shares actual plaintext, original TC key/core and initial deck. EN and FI keep their distinct legal key dimensions; no actual key is crossed between languages.

Main allocation is1,024 blocks,512/language,85 or86/book in deterministic numeric-ID order. Trial bases707001000/707010000/707100000 separate adapter checks/pilot/main; each adds12×within-book ordinal plus bibliography slot. Inherited internal RNG constants remain unchanged. There is no post-encoder rejection or replacement. The instrument/source/allocation/power freeze preceded the natural pilot.

## Instrument, pilot and allocation

J5 requires passages/extras/known closures/noncommutation/triangle support≥18/13/69/119/25, zero triangle conflicts and no UNKNOWN closure. C5 adds no adjacent doubles,45≤S2≤95, positive actual opportunities in bins1–4 and5–8,144×early hits≤6×early opportunities and144×next hits≥8×next opportunities. Offsets remain report-only. All canonical partial maps are complete and physically checked against their passage cells. Closure search exhausts simple timed paths through length8 or certifies at least69; saturation is a lower bound, not an exact full count. Unequal bodies contribute only real positions after their actual first mismatch.

The own raw/opportunity and graph/floor/corner reducers import no producer measurement functions. Sixteen authenticated completed corner/noncorner originals matched saved644 rows and passed independent physical encode/decode before the fresh pilot; four also received literal slow discovery/second graph checks. Before pilot, the production1,024-block consumer exercised all four paired states, exact ties, identity/book swaps, unequal book sizes, missing arms/empty strata/language and strict allocation-versus-weight/deletion reversals. Scalar threshold boundaries passed then; their explicitly chained full-consumer check is the late qualification above. The separate full-size weighted-bootstrap/report rehearsal used planted estimates−1/256 allocation and−1/258 standardized; all point/deletion/2,000-bootstrap JSON and Markdown were independently rebuilt before pilot after the one disclosed format correction.
'''
    note+=f'''
The planning simulation passed2,000/2,000 positive allocations under P10=.20/P01=.05/P11=.05, lower exact95% power={power['positive']['exact95'][0]:.6f}>.80. Its zero-effect .125/.125 discordance control flagged22/2,000=1.10%, exact95%[{power['zero']['exact95'][0]:.6f},{power['zero']['exact95'][1]:.6f}]. Detection used the actual one-sided exact paired-test consumer at p<.01. These are conditional independent-whole-block laws, not guaranteed book-population power. [Power](../results/r63_fresh_book_replication_20261030/POWER.json).

The excluded32-block pilot was balanced16/language and covered all12 books. It had J5 R/K20/16 and C5 R/K4/3; those natural counts did not select books, release a weak/strong effect or tune anything. All64 originals passed physical replay and two raw routes; all64 received second graph checks, four slow discovery, two paired seed regeneration and full independent table/bootstrap replay. Twice the measured remaining forecast plus1,500-second delivery reserve was{P['twice_forecast_plus1500_reserve']:.1f}s versus{P['remaining_cap_seconds']:.1f}s remaining. [Pilot/runtime](../results/r63_fresh_book_replication_20261030/PILOT.json).

All1,024 main blocks were attempted and completed, yielding2,048 originals. Source construction used2,084 whole plans with1,060 opening-tree rejections before encoding, zero source-double rejections, zero caps and zero missing/undefined blocks. Source/key attempts, denominators and rejection totals remain visible per book in [allocation](../results/r63_fresh_book_replication_20261030/ALLOCATION.json). No source failure was silently projected as a pass. Planned worst-case completion bounds equal observed estimates because missingness is zero. Zero cap/missing/any-arm-double/UNKNOWN events in1,024 paired blocks have exact95% upper bound0.00359594; every zero paired-state event has its actual block-denominator bound in [zero-event bounds](../results/r63_fresh_book_replication_20261030/ZERO_EVENT_BOUNDS.json).

## Main comparison

| Scope | Pairs | J5 R / K0 | C5 R / K0 |00 /01 /10 /11 | Allocation difference | Equal-language/book difference [95%] |
|---|---:|---:|---:|---|---:|---|
'''
    for name,s,scope in [('All',full,'full'),('English',T['languages']['en'],'language:en'),('Finnish',T['languages']['fi'],'language:fi')]:
        note+=f"| {name} | {s['n']} | {s['arms']['R_6_3']['J5']} /{s['arms']['K0']['J5']} | {s['arms']['R_6_3']['C5']} /{s['arms']['K0']['C5']} | {' /'.join(str(s['states'][x]) for x in ('00','01','10','11'))} | {dec(s['allocation_difference'])} | {dec(s['equal_language_book_difference'])} {interval(B['intervals'][scope]['equal_language_book']['difference'])} |\n"
    note+=f'''
The standardized arm rates are{f(full['equal_language_book_arm_rates']['R_6_3']):.6f} R and{f(full['equal_language_book_arm_rates']['K0']):.6f} K0. Mean S2 is60.596680/82.958008; mean per-carrier E8 is0.210172/0.431598. The unweighted exact paired upper-tail p is{exact['new']['full']['one_sided_R_greater']:.9g}; the standardized conditional arm-swap p is{exact['new']['full']['standardized_conditional_test']['p']:.9g}. These exact conditional tests assume independent whole-block discordant arm exchangeability; they are not tests of a random literature population. [Exact tests](../results/r63_fresh_book_replication_20261030/EXACT_TESTS.json) preserve rational unweighted tail masses and full floating tails. Display-rounded JSON may show a tiny p as0; that is not a claim that its true tail mass is zero.

| Book | n | J5 R / K0 | C5 R / K0 |00/01/10/11 | Mean S2 R / K0 | Mean E8 R / K0 |
|---|---:|---:|---:|---|---:|---:|
'''
    for b in books:
        s=full['books'][str(b['id'])];r,k=(s['arms'][a] for a in ARMS)
        note+=f"| {b['id']} {b['title']} | {s['n']} | {r['J5']}/{k['J5']} | {r['C5']}/{k['C5']} | {'/'.join(str(s['states'][x]) for x in ('00','01','10','11'))} | {r['S2_mean']:.3f}/{k['S2_mean']:.3f} | {r['E8_mean']:.4f}/{k['E8_mean']:.4f} |\n"
    note+=f'''
The2,000 resamples retain both arms and all nine bodies together within fixed language/book strata; identical stratum draws feed all deletions. Intervals are pointwise percentiles, not simultaneous. Every single-book deletion remains positive: standardized range{dec(L['equal_book_deletion_range'][0])} to{dec(L['equal_book_deletion_range'][1])}. The single largest absolute leverage is **{largest:.6f}**, deleting **{largestnames}**, which lowers the contrast by{largest:.6f}; there are no other maximum ties or sign reversals. A separate exploratory book-within-language resampling interval is{interval(get(D/'BOOK_SENSITIVITY.json')['equal_language_book95'])}. With six purposively chosen books/language and shared authors, it is a sensitivity analysis, not population coverage. [All point/deletion tables](../results/r63_fresh_book_replication_20261030/TABLES.md), [full counts/opportunities](../results/r63_fresh_book_replication_20261030/TABLES.json), [bootstrap](../results/r63_fresh_book_replication_20261030/BOOTSTRAP.json), [leverage](../results/r63_fresh_book_replication_20261030/LEVERAGE.json) and [book sensitivity](../results/r63_fresh_book_replication_20261030/BOOK_SENSITIVITY.json).

The saved644 main packet/jobs/rows files match671's SHA-256/size pins. Recounting all8,192 R/K rows reproduces reference J5=2,244/1,974 and C5=758/128, EN365/63 and FI393/65, every book denominator/count and the exact standardized contrast{dec(comp['reference']['standardized_difference'])}. Replaying seed67120261030 reproduces the pooled671 contrast intervals: standardized{interval(comp['reference']['bootstrap']['equal_language_book']['difference'])}, allocation[+0.140869,+0.166748]. The new-minus-reference standardized contrast is **{dec(comp['new_minus_reference_standardized'])}**,95% **{interval(comp['new_minus_reference_standardized95'])}**, from independent old/new cohort bootstrap draws. The standardized arm changes are R{dec(comp['arm_rate_changes']['R_6_3']['point'])} [{', '.join(f'{x:+.6f}' for x in comp['arm_rate_changes']['R_6_3']['bootstrap95'])}] and K0{dec(comp['arm_rate_changes']['K0']['point'])} [{', '.join(f'{x:+.6f}' for x in comp['arm_rate_changes']['K0']['bootstrap95'])}].

The finite new-book contrast agrees in positive direction in both languages and remains of a similar observed scale; the estimated pooled change is−1.515 percentage points and its interval includes zero. No equivalence margin was specified, so this is not a proof of equal magnitudes. The Finnish standardized change is−0.041024 [−0.084735,+0.000067], while English is+0.010732 [−0.027000,+0.052417]. Old/new are unpaired, and differences can reflect the purposive source cohort (including verse in the old set) under the fixed source law, not causal mediation or a cipher-family likelihood. [Reference authentication](../results/r63_fresh_book_replication_20261030/REFERENCE_AUTHENTICATION.json) and [comparison](../results/r63_fresh_book_replication_20261030/REFERENCE_COMPARISON.json).

## Independent completion and preservation

All2,048 successful originals passed separately expressed card-position physical re-encryption and decode,2,103,296 characters in each direction, plus two independently expressed64-lag/opportunity routes. Sixteen distinct main pairs, eight/language and covering all12 books, were preselected before pilot/main outcomes for slow literal passage discovery, second graph/floor/corner and raw-lag checks; all32 packets matched. Their exact IDs are:

| Book / language | R packet | K0 packet |
|---|---|---|
'''
    for j in protocol['slow_audit']:note+=f"| {j['book']} /{j['language']} | {j['trial']}:R_6_3 | {j['trial']}:K0 |\n"
    note+='''
Eight distinct balanced main pairs were truly regenerated from seeds in initially empty owned storage:16 complete original objects matched, including source/key/ciphertext/canonical maps; their independent physical and row checks also passed. Main and reference point tables, every single-book deletion, all2,000 fixed-stratum bootstrap intervals, canonical JSON and Markdown were independently reconstructed from own saved rows. The separate book resampling was independently replayed. Public compact JSON has exactly the same values as the independently rebuilt generated canonical JSON; only whitespace differs. [Validation](../results/r63_fresh_book_replication_20261030/VALIDATION.json), [slow audit](../results/r63_fresh_book_replication_20261030/SLOW_AUDIT.json), [regeneration](../results/r63_fresh_book_replication_20261030/REGENERATION.json) and [canonical delivery](../results/r63_fresh_book_replication_20261030/DELIVERY_CANONICAL.json).

Source/key/encoder and canonical discovery ancestry remains shared with completed632/644/661; this is not an independently invented source or detector. The own measurement, physical-position replay, second graph route and independent consumer/quantile implementation establish the stated finite agreement. No632/661 result, family weight or original factory/corpus pin was revised.

Start2026-10-30T12:46:34Z, four-hour measured awake cap, UTC elapsed conservatively charged as awake on the owner-described never-sleeping Mac. One worker/numerical thread; no helper remains. The initial priority adjustment was denied by the sandbox; no system-setting workaround was attempted. Exact clock/stage timings, dependencies, bounded access and minor initial harness events are in [clock](../results/r63_fresh_book_replication_20261030/CLOCK.jsonl) and [environment](../results/r63_fresh_book_replication_20261030/ENVIRONMENT.json). All task/text/temp/cache/bulk writes are repository-local. No Eye input read/hash/fit, private fixture, historical answer, game/save, login, external post/contact, installation, other-process intervention, settings or power/event-log access occurred. Side-lane shared ledgers/maps/README/AGENTS remain unedited. [Reproduction](../results/r63_fresh_book_replication_20261030/REPRODUCE.md) and [bulk SHA-256/size manifest](../results/r63_fresh_book_replication_20261030/GENERATED_MANIFEST.json).

NEXT: Run an author-disjoint English/Finnish public-prose replication of the unchanged paired R_6_3/K0 C5 contrast, with a prospectively frozen bibliography and the same block and book uncertainty analyses.
'''
    note=note.replace('versus39','versus 39').replace('`60.0` versus`60`','`60.0` versus `60`')
    (ROOT/'notes/R63_FRESH_BOOK_REPLICATION_20261030.md').write_text(readable(note))
    pending=f'''| Step / Tier | Question | Result |
|---|---|---|
|707 /1|Fresh public prose books for unchanged R_6_3−K0 C5 contrast|12 new books,6EN/6FI; no SOURCE_BLOCKED.1024/1024 pairs complete, C5=181/39, J5=558/515, states811/32/174/7. Equal-language/book difference{dec(full['equal_language_book_difference'])},95%{interval(comp['new']['bootstrap']['equal_language_book']['difference'])}; reference{dec(comp['reference']['standardized_difference'])},{interval(comp['reference']['bootstrap']['equal_language_book']['difference'])}; change{dec(comp['new_minus_reference_standardized'])},{interval(comp['new_minus_reference_standardized95'])}. Max deletion leverage{largest:.6f}, PG13593 Yksin, no sign reversals.2048 physical originals/2103296 chars each direction;32 slow packets cover12books;16 complete objects seed-regenerate; main/reference point/deletion/bootstrap JSON+Markdown independently rebuild. Qualified: full serialized threshold integration late; scalar thresholds pre-pilot pass; zero-event bookkeeping corrected to paired-block unit; one pre-pilot canonical mean-format fix. No Eye fit, weight/key-bit change or recovery credit. [Report](../R63_FRESH_BOOK_REPLICATION_20261030.md).|

The contrast remained positive on the twelve new books in both languages, with a pooled estimate somewhat smaller than the nine-book reference and uncertainty that includes no cohort change. All planned blocks completed and the numerical/physical replays passed, while the report preserves the late serialized threshold-control qualification and bookkeeping correction.

NEXT: Run an author-disjoint English/Finnish public-prose replication of the unchanged paired R_6_3/K0 C5 contrast with a prospectively frozen bibliography and the same block/book uncertainty analyses.
'''
    (ROOT/'notes/pending/step707_IDEAS_ROWS.md').write_text(readable(pending))
    reproduce='''# Step707 reproduction

Use `/Users/vycdev/eyeloop/venv/bin/python -B`, Node with `--single-threaded --v8-pool-size=1`, one worker and one numerical thread. `common.py` sets OMP/OpenBLAS/MKL/NumExpr/Accelerate/BLIS thread limits before scientific imports. All storage must remain under this task's owned ignored `generated/` directory; never overwrite an earlier reproduction.

The completed factory closure is shared and authenticated by `FACTORY_ADAPTER.json`. `prepare.py` copies the exact84 paths listed in the completed644 freeze, verifies every pin, adapts only source books/selectors/metadata, and writes an owned factory. Keep the original public-source bytes named in `BIBLIOGRAPHY.json`: modern Gutenberg mirror text may change, and a changed hash is a source-pin failure, not permission to refresh a pin. `acquire.py` describes this run's prospective original acquisition, not a pin-changing recovery operation. No package installation was needed.

Initial sequence, from a fresh owned generated area, was: `acquire.py`; `prepare.py`; `worker.cjs equivalence` on `generated/adapter_precheck/jobs.json`; `authenticate.py`; `controls.py`; the separate `rebuild.py` full-allocation rehearsal; `run.py pilot`; `run.py main`; `validate.py`; `delivery_controls.py`; `closeout.py`. Commands use the Python interpreter above. The Node worker arguments are `MODE JOBS_JSON NEW_PACKETS_JSONL UNIX_DEADLINE`; jobs and exact seeds are committed in `PROTOCOL.json`. The historical hard-coded start/cap in `common.py` must be set to the new measured execution clock for a later full reproduction, without changing scientific seeds, quotas, source/key laws, thresholds or test settings. The main/pilot frozen code and owned factory copies are pinned in `INSTRUMENT_FREEZE.json`. Source corpus hashes are unchanged and every runtime Node invocation authenticates the actual normalization.

The initial independent canonical rehearsal failed only at byte serialization (`60.0` vs `60`); the single fix and replay are retained. Scalar threshold controls passed pre-pilot; explicit full1024 threshold integration in `delivery_controls.py` was late. That script also corrects preliminary per-packet zero-event bookkeeping to whole paired blocks and compacts the public TABLES JSON. These are required, disclosed parts of reproduction and do not revise any main row or model outcome.

Exact eight-pair/16-complete-object seed regeneration without a main rerun, using pinned existing texts and prepared owned factory:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/r63_fresh_book_replication_20261030/replay_seeds.py --dest results/r63_fresh_book_replication_20261030/generated/replay_707_fresh
```

The destination must not exist. This starts a fresh10-minute replay clock, keeps the same frozen trial IDs/source/key laws, physically encodes/decodes all16 objects and compares their complete JSONL SHA-256/size to the committed generated manifest. No Eye input or historical answer is needed. Main/reference bootstrap seeds are70720261030/67120261030; exploratory book and planning seeds are70720261031/70720261032. Every original body remains together with its paired arm when resampling.

`GENERATED_MANIFEST.json` lists all owned bulk files, including downloaded text, adapted factory, all original packets, rows, seed-regenerated objects, failed/control/rehearsal records and bootstrap index archives. Compact JSON/Markdown scientific values were independently rebuilt; `EXACT_TESTS.json` preserves small tail probabilities beyond display rounding.
'''
    (D/'REPRODUCE.md').write_text(readable(reproduce))
    stamp('delivery_render_checkpoint')
    manifest=[]
    for p in sorted(G.rglob('*')):
        if p.is_file():manifest.append(dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=sha(p)))
    put(D/'GENERATED_MANIFEST.json',dict(status='PASS',files=manifest,total_bytes=sum(x['bytes'] for x in manifest),file_count=len(manifest),scope='Only own generated directory; no prior corpus/factory/result mutated'))
    print('report/pending/manifests written',len(manifest),'bulk files',flush=True)

if __name__=='__main__':main()
