"""Sequential CLI; every stage checks UTC before work and checkpoints afterward."""
import argparse
import json
import os
import platform
import sys
import time
from pathlib import Path

from common import (ROOT, GENERATED, START, CAP, RESERVE, SCIENTIFIC, blob, clock,
                    compare, dump, elapsed, empty, load, manifest, pins,
                    sequential_environment, utc, verify_sources)

sequential_environment()
import calculation as calc
import development
import exporter
import pipeline


def prepare():
    assert not (ROOT/'PROTOCOL.json').exists()
    prior = ROOT.parent/'protected_block_null_complete_audit_20261030'
    names = ['PROTOCOL.json', 'SOURCE_PINS.json', 'PRODUCT_PINS.json', 'REPRODUCE.md',
             'construction.py', 'tiny_oracle.py', 'direct_enumerator.py', 'trace.cjs',
             'inputs.py', 'contract.py', 'interpreter.py', 'block_null.cjs', 'encoders.cjs', 'audit.py']
    closure = {str(prior/name): blob(prior/name) for name in names}
    closure[str(ROOT.parents[1]/'notes/PROTECTED_BLOCK_NULL_COMPLETE_AUDIT_20261030.md')] = blob(ROOT.parents[1]/'notes/PROTECTED_BLOCK_NULL_COMPLETE_AUDIT_20261030.md')
    producer_pins = load(prior/'SOURCE_PINS.json')
    for name, item in producer_pins['pins'].items():
        closure[item['path']] = {k: item[k] for k in ('bytes', 'sha256')}
        assert blob(Path(item['path'])) == closure[item['path']]
    manifest393 = load(exporter.PRODUCER/'GENERATED_MANIFEST.json')
    entries = manifest393.get('files', manifest393.get('products', []))
    if not entries:
        entries = next(v for v in manifest393.values() if isinstance(v, list))
    item = next(x for x in entries if x['path'] == 'generated/main/main_packets.jsonl')
    closure[str(exporter.PRODUCER/item['path'])] = {k: item[k] for k in ('bytes', 'sha256')}
    dump(ROOT/'SOURCE_PINS.json', dict(read_only=closure,
        packet_policy='only manifest-authorized serialization; 444 project then original S/H + sampler receipt restriction',
        producer_read_only=True, no_plaintext_keys_scores_exported=True))
    protocol = dict(task=478, tier=1, start_utc=START, charged_awake_cap_seconds=CAP,
        deadline_utc='2026-10-30T08:25:33+00:00', delivery_reserve_seconds=RESERVE, workers=1, numerical_threads=1,
        synthesis_only=True, fixed='t <= OPEN[i], inclusive', OPEN=pipeline.ref.OPEN,
        protection='original H union only; saved-null H/S never exported or constraining',
        chain='unchanged tagged Mulberry32 floor-word path, exactly two calls per each of 2048 proposals; swaps P images at domain indices',
        horizons=list(pipeline.HORIZONS), selection='all64 ascending original identity; horizons by position only; keep duplicates',
        pilot='first two identities per language; all3 horizons, all9 bodies; 256 probes; pilot observations excluded from main',
        main_trials='512 if doubled forecast fits, else256 if fits; freeze before main; runtime-only selection',
        main_forecast='2 * (2 * 16 * measured_pilot_seconds * (main_trials/256) + 2 * measured_development_seconds) + 1200 <= remaining',
        seed_domains=dict(development=[478000000, 478099999], pilot=[478100000, 478199999], main=[478200000, 478299999]),
        seed_rule='main/pilot domain + ascending global original index*27 + horizon index*9 + body; dev478010000+kind*9+body; no seed search',
        auxiliary='descending indexed Fisher-Yates with unsigned32 rejection to largest multiple of n then modulo; independent of production tagged RNG',
        inference_model='conditional iid uniform auxiliary words and across trials; no deterministic tagged PRNG confidence coverage',
        confidence=dict(family=calc.FAMILY, alpha='1/20', tail=str(calc.TAIL),
                        cells='1728 main +108 excluded pilot +72 dev(n256,n512, four9-body instruments); repeated variables/nested streams need no independence for union bound',
                        method='outward dyadic Clopper-Pearson; scipy candidate, exact integer binomial-tail certification', grid=calc.GRID),
        exact_counter=dict(free_cap=calc.FREE_CAP, memo_state_cap=calc.MEMO_CAP,
                           status='UNKNOWN on either cap; exact capacity obstructions and all-orders certificates before cap'),
        c_bounds='intersect exact counts, or ceil(d*qL), floor(d*qU), witnessed distinct legal residual orders; unknown upper retained>=1',
        cap=100000, equations=['d_i=m_i!/product r_iv!', 'q_i=c_i/d_i', 'M(P)=product c_i', 'A_C(P)=product (1-(1-q_i)^C)'],
        aggregation='all cells/state rows and sampled within-original max/min ratios; no support-wide or stationary inference',
        floor_bound='iid uniform32 floor-index shuffle delta=sum_n r(n-r)/(n*2^32); q expanded by delta at fixed P; tagged PRNG and completed-packet TV unbounded',
        development='all six444 carriers exact plus full1027 position instruments q1/3,2/3,0,1; both planned sizes must detect twofold shift at all9 bodies using sampled intervals; full serialized route, semantic faults, caps, duplicates, empty rebuild',
        prior_exposure='444 complete note/code and known finite results exposed; no new outcome-blind claim',
        forbidden='Eye access;393 corner recount;228 regrade;428 continuation; mixing/uniform packet claims; plaintext/key/score export; sibling/inflight outputs; shared files; external posts; game/settings/other processes')
    dump(ROOT/'PROTOCOL.json', protocol)
    dump(ROOT/'ATTRIBUTION.json', dict(copies={'path_reference.py':'444/interpreter.py byte copy',
         'span_reference.py':'444/contract.py byte copy', 'whole_word_reference.py':'444/direct_enumerator.py byte copy',
         'carriers.py':'444/construction.py; only trial namespace changed', 'exporter.py':'444/inputs.py; restricted export and prior source path'},
         new='memoized DP, two fill checkers, exact binomial endpoint certificates, auxiliary probes, chain snapshots, aggregation, instruments, faults and rebuild controller',
         no_prior_oracle_execution=True))
    verify_sources()
    out = empty('input478')
    packets = exporter.export(out)
    dump(ROOT/'INPUT_EXPORT.json', dict(**load(out/'input.json'),
                                      lengths=list(map(len, packets[0]['S'])),
                                      identities=[dict(trial=p['trial'], language=p['language']) for p in packets]))
    return dict(projection=blob(out/'projection.jsonl'), originals=len(packets))


def development_stage(tag):
    verify_sources()
    a, b = empty(tag+'_a'), empty(tag+'_b')
    begin = time.monotonic()
    result = development.run(a)
    seconds = time.monotonic()-begin
    begin = time.monotonic()
    development.run(b)
    rebuilt = compare(a, b)
    rebuild_seconds = time.monotonic()-begin
    receipt = dict(**result, primary_seconds=seconds, rebuild_seconds=rebuild_seconds,
                   comparison=rebuilt, reference=a.name, rebuild=b.name, products=manifest(a))
    dump(ROOT/'DEVELOPMENT.json', receipt)
    return {k: v for k, v in receipt.items() if k != 'products'}


def freeze():
    verify_sources()
    dev = load(ROOT/'DEVELOPMENT.json')
    assert dev['twofold_q_shift_detected'] and dev['comparison']['differences'] == []
    assert dev['semantic_faults']['missed'] == 0
    dump(ROOT/'FREEZE.json', dict(utc=utc(), scientific_code=pins(ROOT, SCIENTIFIC),
                                protocol=blob(ROOT/'PROTOCOL.json'), source_pins=blob(ROOT/'SOURCE_PINS.json'),
                                development=blob(ROOT/'DEVELOPMENT.json'), before_pilot=True))
    return dict(frozen=True)


def study(tag, pilot=False):
    verify_sources()
    assert (ROOT/'FREEZE.json').exists()
    n = 256 if pilot else load(ROOT/'MAIN_FREEZE.json')['trials']
    out = empty(tag)
    begin = time.monotonic()
    summary = pipeline.run_study(out, n, pilot)
    receipt = dict(tag=tag, trials_per_cell=n, seconds=time.monotonic()-begin,
                   counts={k: summary[k] for k in ('originals', 'states', 'body_state_cells', 'trials')},
                   products=manifest(out))
    dump(ROOT/('PILOT.json' if pilot else 'MAIN.json'), receipt)
    return {k: v for k, v in receipt.items() if k != 'products'}


def choose():
    verify_sources()
    pilot = load(ROOT/'PILOT.json')
    dev = load(ROOT/'DEVELOPMENT.json')
    remaining = CAP-elapsed()
    forecasts = {str(n): 2*(2*16*pilot['seconds']*(n/256)+2*(dev['primary_seconds']+dev['rebuild_seconds']))+RESERVE for n in (256, 512)}
    n = next((n for n in (512, 256) if forecasts[str(n)] < remaining), None)
    assert n is not None, 'TIME_LIMIT: doubled main+rebuild forecast cannot fit'
    receipt = dict(utc=utc(), trials=n, forecasts_seconds=forecasts, remaining_seconds=remaining,
                   policy='runtime-only; pilot excluded; all64 and all3 horizons fixed before data',
                   pilot_seconds=pilot['seconds'], development_seconds=dev['primary_seconds']+dev['rebuild_seconds'])
    dump(ROOT/'MAIN_FREEZE.json', receipt)
    return receipt


def rebuild(tag):
    verify_sources()
    main, pilot, dev = load(ROOT/'MAIN.json'), load(ROOT/'PILOT.json'), load(ROOT/'DEVELOPMENT.json')
    base = empty(tag)
    receipts = {}
    begin = time.monotonic()
    for name, old, trials, ispilot in [('main', main['tag'], main['trials_per_cell'], False),
                                      ('pilot', pilot['tag'], 256, True)]:
        clock('rebuild_'+name, 'before', delivery=True)
        dest = base/name
        dest.mkdir()
        pipeline.run_study(dest, trials, ispilot)
        receipts[name] = compare(GENERATED/old, dest)
        # Compare also to the committed original product seal, not only local files.
        expected = main['products'] if name == 'main' else pilot['products']
        assert manifest(dest) == expected, 'frozen manifest mismatch'
        clock('rebuild_'+name, 'checkpoint', delivery=True)
    clock('rebuild_development', 'before', delivery=True)
    dest = base/'development'
    dest.mkdir()
    development.run(dest)
    receipts['development'] = compare(GENERATED/dev['reference'], dest)
    assert manifest(dest) == dev['products']
    clock('rebuild_development', 'checkpoint', delivery=True)
    receipt = dict(seconds=time.monotonic()-begin, empty_destination=tag, comparisons=receipts,
                   files=sum(x['files'] for x in receipts.values()), differences=0,
                   rebuilt_from='reauthenticated original-only read-only projection; no retained numerical input',
                   source_pins_rechecked=True, frozen_code_rechecked=True)
    dump(base/'REBUILD.json', receipt)
    dump(ROOT/'REBUILD.json', receipt)
    return receipt


def main():
    p = argparse.ArgumentParser()
    p.add_argument('stage', choices=['prepare', 'development', 'freeze', 'pilot', 'choose', 'main', 'rebuild'])
    p.add_argument('tag', nargs='?')
    args = p.parse_args()
    clock(args.stage, 'before', delivery=args.stage == 'rebuild')
    begin = time.monotonic()
    functions = dict(prepare=prepare, development=lambda: development_stage(args.tag or 'development478'),
                     freeze=freeze, pilot=lambda: study(args.tag or 'pilot478', True), choose=choose,
                     main=lambda: study(args.tag or 'main478'), rebuild=lambda: rebuild(args.tag or 'rebuild478'))
    result = functions[args.stage]()
    clock(args.stage, 'checkpoint', delivery=args.stage == 'rebuild')
    print(json.dumps(dict(stage=args.stage, total_seconds=time.monotonic()-begin, result=result), sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
