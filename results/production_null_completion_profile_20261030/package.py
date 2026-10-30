"""Delivery-only copies of frozen products; no new probes, fits or intervals.

The six language/horizon TSVs copy fields from the frozen serialized main cells.
The numerical report itself is copied byte-for-byte, never rewritten here.
"""
import json
import platform
import shutil
import sys
from pathlib import Path

from common import ROOT, GENERATED, blob, clock, dump, load, manifest, sequential_environment, utc, verify_sources

sequential_environment()


def main():
    clock('delivery_package', 'before', delivery=True)
    verify_sources()
    main_receipt = load(ROOT/'MAIN.json')
    pilot = load(ROOT/'PILOT.json')
    dev = load(ROOT/'DEVELOPMENT.json')
    rebuild = load(ROOT/'REBUILD.json')
    assert rebuild['differences'] == 0
    source = GENERATED/main_receipt['tag']
    assert manifest(source) == main_receipt['products']
    for old, new in [('summary.json', 'SUMMARY.json'), ('per_P.tsv', 'PER_P.tsv'),
                     ('numerical_report.md', 'NUMERICAL_REPORT.md')]:
        shutil.copyfile(source/old, ROOT/new)
    development = GENERATED/dev['reference']
    for old, new in [('toy_summary.json', 'TOY_RESULTS.json'),
                     ('instrument_summary.json', 'INSTRUMENTS.json'),
                     ('semantic_fault_summary.json', 'FAULTS.json')]:
        shutil.copyfile(development/old, ROOT/new)
    zero = development/'impossible_256'
    packet = json.loads((zero/'projection.jsonl').read_text().splitlines()[0])
    first = json.loads((zero/'cells.jsonl').read_text().splitlines()[0])
    dump(ROOT/'ZERO_FILL_INSTRUMENT.json', dict(original=packet, first_body=first,
         certificate=load(zero/'impossible_cap.json'),
         scope='artificial full-size instrument; not one of the64 sampled production originals'))
    cells = [json.loads(line) for line in (source/'cells.jsonl').read_text().splitlines()]
    tables = []
    header = ['trial', 'language', 'horizon', 'body', 'successes', 'trials', 'd_exact',
              'q_lower_exact_rational', 'q_upper_exact_rational', 'c_lower', 'c_upper',
              'count_status', 'c_exact', 'distinct_positive_witnesses', 'seed']
    for language in ('en', 'fi'):
        for horizon in (0, 256, 2048):
            filename = f'CELLS_{language}_{horizon}.tsv'
            rows = []
            for c in cells:
                if c['language'] != language or c['horizon'] != horizon:
                    continue
                obs, b = c['observation'], c['bounds']
                rows.append([c['trial'], language, horizon, c['body'], obs['successes'], obs['trials'], c['d'],
                             *b['q_interval'], *b['c_interval'], c['exact']['status'], c['exact']['c'],
                             obs['distinct_positive_witnesses'], obs['seed']])
            assert len(rows) == 288
            (ROOT/filename).write_text('\t'.join(header)+'\n'+''.join('\t'.join(map(str, r))+'\n' for r in rows))
            tables.append(filename)
    states = load(source/'per_P.json')
    dump(ROOT/'DUPLICATES.json', [r for r in states if r['duplicate_of'] is not None])
    import numpy
    import scipy
    dump(ROOT/'ENVIRONMENT.json', dict(python=sys.version, executable=sys.executable,
         platform=platform.platform(), machine=platform.machine(), numpy=numpy.__version__, scipy=scipy.__version__,
         workers=1, numerical_threads=1, installation='none'))
    s = load(source/'summary.json')
    note = ROOT.parents[1]/'notes/PRODUCTION_NULL_COMPLETION_PROFILE_20261030.md'
    note.write_text(f'''# Production-size protected-block completion profile — step478

**No readable text was sought or produced.** All64 synthetic originals were measured at proposal horizons0,256,2048:192 design positions,191 distinct (original,P) states and1 retained repeat. There are884,736 main auxiliary trials across1,728 body/state cells, with318,964 legal fills and a positive legal-fill witness in every cell. No sampled cell has zero probe successes or a proved zero completion count.

The practical finding is twofold. Under the declared iid ideal-index probe model, simultaneous95% bounds imply **packet failure <= exp(-1728.033274315859)** at C=100000 for every selected state, equivalently **A_C >= 1-exp(-1728.033274315859)**. Multiplicity varies detectably within46 of64 originals across the three selected positions;18 remain uncertain at this resolution. These are sampled-state and model-conditional statements. They provide no production mixing certificate, deterministic-PRNG confidence guarantee, uniform-completed-packet certificate, whole-support range, or Eye/null p-value regrade.

## Authorization, input closure and clock

Owner/orchestrator Tier1, step478, lane5. Conservative start2026-10-30 04:25:33 UTC; four-hour charged-awake deadline08:25:33 UTC, with1,200 seconds reserved for delivery. The nonsleeping Mac's UTC elapsed is charged as awake time. One sequential worker and one numerical thread were used, with the explicitly requested /Users/vycdev/eyeloop/venv/bin/python. `CLOCK.jsonl` contains stage-before and checkpoint receipts. The science/rebuild completed within the same cap; receipt timings below exclude the initial implementation time, which remains charged from the conservative start.

`SOURCE_PINS.json` names the exact read-only closure. Producer393's only packet input is the manifest-authorized lane6 serialization,3,441,960 bytes, SHA-256802682b1920d81671edc9429f295fdb2d20e5b57f05623d79ce7611780b144f4. The copied444 answer-free exporter reauthenticates its seven producer pins and grouping/projection contract, then restricts the output to original identity/language/S/H and the sampler's tagged path receipt. No plaintext, keys, scores, saved-null S or saved-null H are exported. The restricted projection is1,026,653 bytes, SHA-256f9ee002ec6e413f006cf0423181b48e4aa1d038af31495a747e545ed60d35d93.

Only original H defines protection. Fixed sites are t<=OPEN[i], inclusive, OPEN=[24,24,24,5,9,5,20,20,20]. P[old]=new, and proposals swap images at domain indices. The original tagged Mulberry32 floor-word chain is reconstructed without modifying proposals, feasibility, cap or sampler. All64 final P/accepted-count pairs match saved sampler metadata. Horizons are selected by position alone, and the repeated P remains a separate design position with an independent auxiliary seed tag. Saved-null H never constrains any construction.

## Finite calculation, intervals and scope

For each fixed P/body, d=m!/product_v r_v! is computed by exact factorials and checked independently by incremental combinations. The primary counter memoizes (position,previous,residual counts), with a16-free-position size ceiling and2,048-state memo ceiling. Exact symbol-capacity obstructions and all-orders certificates run before either ceiling. A separate whole-word Cartesian enumerator calibrates the counter. Two independently written legal-fill checkers agree on every probe; legal residual orders are retained as explicit positive witnesses. Unknown enumeration status remains UNKNOWN even when probe intervals are narrow.

Under ideal indexed shuffling, q=c/d because each distinct residual order has the same indexed permutation multiplicity. M(P)=product_i c_i counts completions at a fixed annotation P. A distinct packet can have multiple compatible P. Success conditioning weights a horizon law mu(P) by A_C(P)=product_i[1-(1-q_i)^C], after which ideal annotated packet mass divides by M(P); distinct-packet mass sums compatible annotations. This study does not estimate mu or a completed-packet distribution.

Auxiliary descending Fisher–Yates uses unbiased below(n): reject unsigned32-bit words outside the largest multiple of n, then take modulo n. Development, excluded pilot and main have disjoint478xxxxxx seed domains. These deterministic streams make the observations reproducible. Confidence statements assume independent uniform auxiliary words/trials and do not assert coverage for literal tagged PRNG outputs or translate to literal production-PRNG cap probabilities.

The predeclared family has1,908 cells:1,728 main,108 excluded pilot and72 development instrument measurements at256/512 probes. Bonferroni alpha=.05 gives each binomial tail1/76320. SciPy only locates candidate Clopper–Pearson endpoints; outward dyadics on denominator2^40 are certified by exact integer binomial-tail inequalities. No independence across family cells is needed for the union bound. Count intervals intersect these q bounds with exact d, exact counts when available and observed distinct positive witnesses. Log2 M bounds sum integer-count logs with1e-10 outward display allowance. Cap failure retains a log-space union upper bound with1e-8 numerical allowance. Rounded floating A=1 is never interpreted as exact success probability1.

## Prospective rehearsal, pilot and reconstruction

All six444 finite carriers agree exactly:30 feasible permutations, seven components,1,672 annotations and483 distinct packets, including zero-fill,96-versus6 multiplicities and disconnected singleton components. They were exposed completed examples, not new blind discoveries. The full1,027-position instruments have exact q=1/3,2/3,0,1. At both256 and512 trials, the sampled simultaneous binomial intervals distinguish the exact twofold q change in all nine bodies, without using the exact-q override. Exact first-success sums check cap conditioning at C=1,2,3. A positive one-attempt cap, an impossible full-size reachable one-swap base, artificial enumeration caps, UNKNOWN numerical reports, duplicate states and a forced below(83) word rejection are exercised.

All11 serialized semantic faults are detected: wrong original H, fixed endpoint, residual bag, q denominator, count, q interval, non-involutive P direction, canonical endpoint contract, summary, per-P table and numerical prose. Fault products are rehashed before semantic checks. The complete artificial serialized export->base/residual->q/count->interval->aggregation->prose route and an empty rebuild agree on151 scientific files. Its final primary/rebuild times are{dev['primary_seconds']:.3f}/{dev['rebuild_seconds']:.3f}s; the separate prepilot standalone entry point also reproduces151 files in{load(ROOT/'PREPILOT_STANDALONE_REBUILD.json')['seconds']:.3f}s. `FREEZE.json` seals scientific code and protocol before pilot; no frozen scientific code changes afterward.

Pilot IDs393100002/393100003 en and393100000/393100001 fi cover all12 states/108 cells at256 probes in{pilot['seconds']:.3f}s. Pilot observations are excluded. Runtime alone freezes512 main probes/cell: the doubled main-plus-rebuild forecast plus1,200s delivery reserve is3,054.355s against13,337.038s remaining. Main takes{main_receipt['seconds']:.3f}s. The independent empty reconstruction reauthenticates and reexports the input, regenerates main, excluded pilot and all artificial products, and compares all numerical tables/prose: **{rebuild['files']} files, zero differences, {rebuild['seconds']:.3f}s**. It uses frozen code and new owned destinations, rather than retained numerical inputs; it is reconstruction independence, not a second independently authored statistical estimator.

## Measurements and limits

Main observed q-hat ranges from 24/512=.046875 to 1. The simultaneous q-interval envelope is [.017131884103946504,1]. There are 26 exact body counts (17 DP,9 all-orders certificates); 1,590 size caps and 112 memo caps remain UNKNOWN. Every cell has a direct positive witness, so no sampled zero-completion base is claimed. The artificial full-size zero-fill carrier retains its original S/H, legal P, capacity obstruction and one-swap reachability witness in `ZERO_FILL_INSTRUMENT.json`; it is not a production probability estimate.

Per-P simultaneous log2 M intervals lie within the overall envelope[1411.8544220766037,3133.371982371609], with no infinite main bounds. Every original has a reported interval for its three-position maximum/minimum M ratio. Forty-six intervals have a lower bound above1;18 include1. Their log2 ratio interval envelope is[0,52.16502165285192]. This sampled envelope is not a whole-support range or TV bound. `SUMMARY.json` retains all64 individual ratio intervals, and `PER_P.tsv` retains all192 state intervals and failure bounds.

Under independent uniform32-bit floor words at fixed P, one-shuffle TV from ideal indices is at most delta=sum_n r_n(n-r_n)/(n*2^32), r_n=2^32 mod n. The maximum sampled delta is2.898445743313466e-7. Expanding each q interval by its exact rational delta gives packet failure <=exp(-1728.003784649147) at every selected state. This is a finite-word surrogate bound with explicit assumptions; tagged PRNG error, chain mixing and conditional completed-packet TV remain unbounded here.

Every main cell's successes/trials, exact d, rational q/count interval, exact/UNKNOWN status, positive witness count and seed are copied into six `CELLS_language_horizon.tsv` files. A separate CSV writer reproduces all six tables from the empty reconstruction's cells, without reading the original tables; `TABLE_REBUILD.json` records zero differences for all 1,728 rows. Full bases, residual histograms, exact-zero proofs, legal witness orders, dyadic interval certificates and floor-word bounds remain in sealed, ignored `cells.jsonl`, with hashes/sizes and exact regeneration commands. The frozen numerical prose follows verbatim below. Compact receipts are under `results/production_null_completion_profile_20261030/`; `REPRODUCE.md` gives the complete standalone empty-rebuild command.

No Eye read/hash/fit,393 corner recount, queue228 conditional regrade, new null law, recovery gate, source-family claim, sibling/in-flight output, private fixture, game/save/login, installation, external post/contact, other-process intervention, system/power setting or event log is involved. Step428's stop and444's limited conclusion are preserved. Shared IDEAS/README/AGENTS/maps are untouched; the handoff goes only to the owned pending file.

'''+(source/'numerical_report.md').read_text()+'''

NEXT: Derive and validate the exact quotient chain on protected-label images using fresh synthetic packets.
''')
    pending = ROOT.parents[1]/'notes/pending/step478_IDEAS_ROWS.md'
    pending.write_text('''The synthetic completion study found legal fillings at every sampled production state and very small cap-failure bounds under its declared independent-shuffle model. Completion multiplicities vary across sampled states, but these measurements do not establish a uniform packet law, mixing, or any Eye result; no readable text appeared.

| Tier | Hypothesis / expected observation | Test | Result | Numerical receipt |
|---|---|---|---|---|
| 1 | Production protected-block bases might materially change completion success and multiplicity. | Fixed64 synthetic originals, horizons0/256/2048,9 bodies,512 auxiliary probes per cell; pilot excluded; simultaneous conditional intervals. | UNCLEAR for production packet law; sampled multiplicity variation detected, no cipher SIGNAL or readable text. | 192 positions/191 distinct states;884,736 trials/318,964 legal;1,728 positive cells; zero proved zeros; conditional worst failure<=exp(-1728.0333);46/64 sampled ratio intervals exclude1,18 uncertain. |
| 1 | Exact short-body counts and negative instruments should detect construction/count/report faults. | Six444 carriers plus1,027-position q=1/3,2/3,0,1 instruments; whole-word second enumeration, two legal checkers,256/512 sensitivity. | NOTHING new about the cipher; calibration passes,428 stop/444 limited result preserved. | 30 feasible P,7 components,1,672 annotations/483 packets;11/11 semantic faults detected; exact twofold q shift detected in all9 bodies at both sizes;26 exact production counts,1,702 UNKNOWN caps. |
| 1 | The frozen route should reproduce from the read-only answer-free projection in empty storage. | Reauthenticate/reexport and rebuild main, excluded pilot, all artificial measurements, tables and prose. | NOTHING new about the cipher; zero reconstruction differences. | See REBUILD.json for exact file count/runtime; pilot14.133s, main279.012s; one worker/thread; shared ledgers/maps unchanged. |

Report: notes/PRODUCTION_NULL_COMPLETION_PROFILE_20261030.md. Receipts: results/production_null_completion_profile_20261030/. No Eye access,393 recount,228 regrade, new law, fitted recovery, deterministic-PRNG confidence claim or production mixing claim.

NEXT: Derive and validate the exact quotient chain on protected-label images using fresh synthetic packets.
''')
    dump(ROOT/'PRODUCT_PINS.json', dict(main=main_receipt['products'], pilot=pilot['products'], development=dev['products'],
         delivery_copies={name: blob(ROOT/name) for name in tables+['SUMMARY.json', 'PER_P.tsv', 'NUMERICAL_REPORT.md', 'TOY_RESULTS.json', 'INSTRUMENTS.json', 'FAULTS.json', 'ZERO_FILL_INSTRUMENT.json', 'DUPLICATES.json']}))
    dump(ROOT/'GENERATED_MANIFEST.json', dict(files=manifest(GENERATED),
         canonical=dict(main=main_receipt['tag'], pilot=pilot['tag'], development=dev['reference']),
         noncanonical='earlier development iterations and empty rebuilds retained separately',
         regeneration='REPRODUCE.md; reconstruct.py NEW_UNIQUE_TAG'))
    dump(ROOT/'PACKAGE.json', dict(utc=utc(), cells=len(cells), tables=tables,
         report=str(note.relative_to(ROOT.parents[1])), pending=str(pending.relative_to(ROOT.parents[1])),
         numerical_prose_copied_exactly=blob(ROOT/'NUMERICAL_REPORT.md') == blob(source/'numerical_report.md'),
         scientific_code_rechecked=True, no_new_inference=True))
    clock('delivery_package', 'checkpoint', delivery=True)
    print(json.dumps(load(ROOT/'PACKAGE.json'), sort_keys=True))


if __name__ == '__main__':
    main()
