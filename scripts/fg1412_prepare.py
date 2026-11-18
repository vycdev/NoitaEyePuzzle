"""Audit the frozen decoder and create the separately sealed synthetic puzzle inputs."""
import argparse
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import shutil
import subprocess

from fg1412_common import (
    BUDGET, BULK, CASES, CUTOFFS, FLOOR, HARD_SECONDS, INTAKE, LENGTHS, MIN_CORRECT,
    MIN_PLANTS, PREFIXES, PRIOR, READERS, RECEIPTS, ROOT, TOTAL, UPSTREAM, awake, branch,
    committed, free_disk, load, own_environment, pin, require, runtime_packet,
    stage_receipt, utc, verify_pin, write,
)
from lb1394_common import evaluate_witness, parse_packet, prefix_graph

ASSETS = INTAKE / 'assets'
FAST = ROOT / 'results/nodecost2_1393_20261117/BUILD_fast.json'
LINEAGE = UPSTREAM / 'DECODER_LINEAGE.json'
PLAN = UPSTREAM / 'PLAN.json'
MODEL_PINS = PRIOR / 'GENERATION_FREEZE.json'


def bounded(argv, log, timeout):
    with log.open('w') as stream:
        subprocess.run(argv, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT,
                       check=True, timeout=timeout)


def compare_prefix(dev, binaries, build_flags):
    trial = BULK / 'prefix'
    trial.mkdir(exist_ok=True)
    packet, limit, records = trial / 'input.txt', 5500, 5000
    runtime_packet(dev, packet, 1800, 'en', ASSETS, node_limit=limit)
    runs = {}
    streams = []
    for label, binary in binaries.items():
        free_disk()
        output = trial / f'{label}.json'
        bounded([binary, packet, output], trial / f'{label}.log', 1825)
        report = load(output)
        stream = output.with_suffix('.json.expansions.jsonl')
        with stream.open('rb') as handle:
            prefix = [handle.readline() for _ in range(records)]
        require(report['status'] == 'NODE_LIMIT' and report['expanded'] == limit and
                all(line.endswith(b'\n') for line in prefix), f'{label} did not finish the fixed prefix')
        runs[label] = dict(binary=pin(binary), native=pin(output), branch_log=pin(stream),
                           prefix_sha256=hashlib.sha256(b''.join(prefix)).hexdigest(),
                           nodes=report['nodes'], seconds=report['elapsed_seconds'],
                           nodes_per_second=report['nodes'] / report['elapsed_seconds'])
        streams.append(prefix)
    mismatch = next((i for i, (old, new) in enumerate(zip(*streams, strict=True), 1) if old != new), None)
    choice = '1393' if mismatch is None else '1394'
    return dict(case='1389_en0', packet=pin(packet), fixed_branch_records=records,
                node_cap=limit, first_mismatch=mismatch, build_flags=build_flags,
                choice=choice, runs=runs)


def stage0(start):
    RECEIPTS.mkdir(exist_ok=True)
    start_path = RECEIPTS / 'START.json'
    if not start_path.exists():
        initial = datetime.fromisoformat(start.replace('Z', '+00:00'))
        offset = (datetime.now(timezone.utc) - initial).total_seconds()
        write(start_path, dict(start_utc=initial.isoformat(), start_awake=awake() - offset,
                               first_free_bytes=79200000 * 1024, awake_limit=HARD_SECONDS, worker_slots=1))
    stage_receipt('STAGE0_START')
    own_environment(BULK)
    ASSETS.mkdir(parents=True, exist_ok=True)
    plan = load(PLAN)
    prior_choice = load(PRIOR / 'FRESH_CHOICE.json')
    historical_plan, = [row for row in prior_choice['inventory_pins'] if ROOT / row['path'] == PLAN]
    verify_pin(historical_plan)
    check = [plan['decoder_freeze'], plan['rule_freeze']]
    decoder = load(ROOT / verify_pin(plan['decoder_freeze'])['path'])
    rule = load(ROOT / verify_pin(plan['rule_freeze'])['path'])
    lineage = load(LINEAGE)
    flags = ['-O3', '-std=c++17', '-Wno-deprecated-declarations']
    require(lineage['build_flags'] == flags == load(UPSTREAM / 'STAGE0_PINS.json')['build_flags'],
            '1394 build flags differ from lineage')
    require(plan['runtime_flags'] == decoder['flags'] == lineage['flags'] == [] and
            plan['search_mode'] == decoder['experiment'] == 'frequent' and
            plan['threads_per_child'] == decoder['threads'] == 1 and
            plan['beam_width'] == decoder['beam_width'] == 20000 and
            plan['beam_bytes'] == decoder['beam_bytes'] == 256 << 20,
            '1394 invocation, thread or beam pin mismatch')
    require(tuple(plan['cutoffs_seconds']) == tuple(plan['requested_cutoffs_seconds']) == CUTOFFS and
            plan['budget_seconds'] == BUDGET and plan['decision']['correct_required'] == MIN_CORRECT and
            (rule['chosen_rule'], rule['k'], rule['R2_agreement'], rule['readability_floor']) ==
            ('R2', 20, .98, FLOOR), '1394 cutoff or R2 pin mismatch')
    check += [decoder[k] for k in ('source', 'adapter', 'runner', 'rule')]
    check += [load(UPSTREAM / 'R2_AUDIT.json')['pinned_rule_runner']]
    for item in check:
        verify_pin(item)
    assets = []
    for upstream, frozen in zip(plan['assets'], [decoder['binary'], *decoder['tables']], strict=True):
        source = ROOT / upstream['path']
        verify_pin(upstream)
        verify_pin(frozen, source)
        if source.name == 'refill':
            verify_pin(lineage['actual'], source)
            target = BULK / 'refill1394'
        else:
            target = ASSETS / source.name
        shutil.copy2(source, target)
        assets.append(verify_pin(upstream, target))
    dev, = (row for row in plan['cases'] if row['case'] == '1389_en0')
    dev_input = ROOT / verify_pin(dev['input'])['path']
    answer = ROOT / 'generated/lb1394/answers/1389_en0.json'
    upstream_backup = load(UPSTREAM / 'BULK_MANIFEST.json')
    historical_answer, = [row for row in upstream_backup['files'] if ROOT / row['path'] == answer]
    verify_pin(historical_answer)
    text = evaluate_witness(load(answer), parse_packet(dev_input))
    require(len(text) == TOTAL, '1389 witness has the wrong character count')
    fast = load(FAST)
    patches = [fast['patch'], *fast['headers']]
    for item in patches:
        verify_pin(item)
    sibling = ROOT.with_name('NoitaEyePuzzle') / fast['binary']['path']
    candidate = BULK / 'refill1393'
    if sibling.exists():
        verify_pin(fast['binary'], sibling)
        verify_pin(fast['source'], sibling.with_name('fast.cpp'))
        shutil.copy2(sibling, candidate)
    else:
        source = BULK / 'fast.cpp'
        bounded(['patch', '-s', '-o', source, ROOT / decoder['source']['path'],
                 '-i', ROOT / fast['patch']['path']], BULK / 'patch.log', 20)
        verify_pin(fast['source'], source)
        bounded(['clang++', *flags, '-I', ROOT / 'scripts', source, '-o', candidate],
                BULK / 'build.log', 120)
    verify_pin(fast['binary'], candidate)
    benchmark = compare_prefix(dev_input, {'1394': BULK / 'refill1394', '1393': candidate}, flags)
    winner = BULK / ('refill' + benchmark['choice'])
    shutil.copy2(winner, ASSETS / 'refill')
    selected = verify_pin(benchmark['runs'][benchmark['choice']]['binary'], ASSETS / 'refill')
    stage_receipt('STAGE0', status='PASS', plan=historical_plan, lineage=pin(LINEAGE),
                  verified=check, step1394_assets=plan['assets'], fast_build=pin(FAST),
                  fast_dependencies=patches, selected_asset=selected, benchmark=benchmark,
                  active_assets=[selected, *assets[1:]], full_key_replay=dict(case='1389_en0',
                  messages=9, characters=len(text), independent_pull_and_push=True))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['stage0'])
    parser.add_argument('start')
    args = parser.parse_args()
    try:
        stage0(args.start)
    except Exception as exc:
        stage_receipt('STAGE0', status='FAIL', reason=str(exc))
        raise
