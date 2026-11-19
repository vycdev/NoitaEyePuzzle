"""Phase-one build, exact finite oracle and clamped trace comparison."""
from itertools import islice

from fg1412_common import runtime_packet
from rv1454_common import ASSETS, OUT, PYTHON, ROOT, WORK, checkpoint, child, load, pin, setup, write
from rv1454_pins import BASE, read_branches
from rv1454_toys import COUNT, TOYS, hash_set, native_keys

NATIVE = WORK / 'readvote'


def succeeded(record):
    assert record['returncode'] == 0 and record['watchdog'] is None, record
    return record


def build():
    source = WORK / 'readvote.cpp'
    directory = WORK / 'rv_build'
    patches = ROOT / 'scripts/rv1454_native.patch'
    succeeded(child(['/usr/bin/patch', '-s', '-o', source, WORK / 'build_frozen/rdr.cpp', patches],
                    directory / 'patch', 20))
    build_result = succeeded(child(['clang++', '-O3', '-std=c++17', '-Wno-deprecated-declarations',
                     '-I', WORK, '-I', ROOT / 'scripts', source, '-o', NATIVE],
                    directory / 'compile', 150))
    return build_result, [pin(source), pin(NATIVE)]


def compare_clamped():
    directory = WORK / 'rv_clamped'
    directory.mkdir(exist_ok=True)
    baseline = BASE / 'clamped_frozen/reader/native.json.expansions.jsonl'
    layout = WORK / 'clamped_frozen/layout.txt'
    packet = directory / 'input.txt'
    native = directory / 'native.json'
    runtime_packet(WORK / 'clamped_frozen/en0.txt', packet, 60, 'en', ASSETS, node_limit=155)
    record = succeeded(child([NATIVE, packet, native, '--reader-layout', layout, '--rv-prop', '--rv-vote'],
                             directory, 75))
    with baseline.open('rb') as f:
        expected = b''.join(islice(f, 150))
    with native.with_suffix('.json.expansions.jsonl').open('rb') as f:
        actual = b''.join(islice(f, 150))
    assert len(actual.splitlines()) == 150 and actual == expected, 'Clamped trace diverged'
    return dict(matched=150, baseline=pin(baseline), trace=pin(native.with_suffix('.json.expansions.jsonl')),
                child=record)


def compare_free():
    directory = WORK / 'rv_legacy'
    directory.mkdir(exist_ok=True)
    native = directory / 'native.json'
    reference = WORK / 'replay1452'
    command = [NATIVE, reference / 'input.txt', native, '--reader-observe', '--rd-free']
    record = succeeded(child(command, directory, 180))
    expected = (reference / 'first150.log').read_bytes()
    actual = b''.join(read_branches(native.with_suffix('.json.reader-events'), 150))
    assert actual == expected, 'Free trace diverged with both additions off'
    return dict(matched=150, child=record)


def compare_toys():
    fixture_script = ROOT / 'scripts/rv1454_toys.py'
    succeeded(child([PYTHON, '-B', fixture_script, 'generate'], WORK / 'rv_fixture', 60))
    cases = load(TOYS / 'fixtures.json')
    options = ['--rd-free', '--exact-keys', '--rv-prop']
    runs = []
    for i in range(COUNT):
        for arm in ('prop', 'combined'):
            directory = TOYS / str(i) / arm
            path = directory / 'native.json'
            extra = ['--rv-vote'] if arm == 'combined' else []
            record = succeeded(child([NATIVE, directory.parent / 'input.txt', path, *options, *extra],
                                     directory, 60))
            runs.append(dict(case=i, arm=arm, awake_seconds=record['awake_seconds'],
                             free_bytes=record['free_bytes'], sampled_peak_rss=record['sampled_peak_rss']))
    audit = succeeded(child([PYTHON, '-B', fixture_script, 'audit'], WORK / 'rv_oracle', 300))
    caught = None
    for i, case in enumerate(cases):
        directory = TOYS / str(i) / 'unsound'
        path = directory / 'native.json'
        record = succeeded(child([NATIVE, directory.parent / 'input.txt', path, *options, '--rv-unsound'],
                                 directory, 60))
        valid = load(directory.parent / 'prop/native.json')['solutions']
        rejected = load(path)['solutions']
        if {tuple(k) for k in valid} != {tuple(k) for k in rejected}:
            fixture = case['fixture']
            full = native_keys(valid, fixture)
            invalid = native_keys(rejected, fixture)
            assert invalid < full
            caught = dict(case=i, correct_keys=len(full), unsound_keys=len(invalid),
                          missing_key_digest=hash_set(full-invalid),
                          fixture=pin(directory.parent / 'input.txt'), child=record)
            break
    assert caught is not None, 'Toy suite did not catch the unsound return constraint'
    return dict(comparisons=load(TOYS / 'audit.json'), runs=runs, oracle=audit, unsound=caught,
                fixtures=pin(TOYS / 'fixtures.json'))


def main():
    setup()
    assert load(OUT / 'STAGE0.json')['status'] == 'PASS'
    checkpoint('STAGE1_START')
    compile_record, build_pins = build()
    clamped = compare_clamped()
    toy = compare_toys()
    free = compare_free()
    checkpoint('STAGE1', status='PASS', build=build_pins, compile=compile_record,
               clamped=clamped, free_disabled=free, **toy)


if __name__ == '__main__':
    main()
