"""Build the reader arms and verify exact sets and unchanged clamped branches."""
import hashlib
from itertools import islice

from fg1412_common import runtime_packet
from rd1452_common import ASSETS, OUT, PYTHON, ROOT, WORK, checkpoint, child, load, pin, setup
from rd1452_toys import COUNT, TOYS

NATIVE = WORK / 'rdr'
SCRIPT = ROOT / 'scripts'


def require_child(*args):
    receipt = child(*args)
    if receipt['returncode'] != 0 or receipt['watchdog']:
        raise RuntimeError(f"Child failed: {receipt['argv']}, see {args[1] / 'log'}")
    return receipt


def build():
    directory = WORK / 'build_frozen'
    source = directory / 'rdr.cpp'
    require_child(['patch', '-s', '-i', SCRIPT/'rd1452_native.patch', '-o', source,
                   WORK/'fast.cpp'], directory/'patch', 20)
    require_child(['clang++', '-O3', '-std=c++17', '-Wno-deprecated-declarations',
                   '-I', WORK, '-I', SCRIPT, source, '-o', NATIVE], directory/'compile', 90)
    return [pin(source), pin(NATIVE)]


def clamped_check():
    directory = WORK/'clamped_frozen'
    directory.mkdir(exist_ok=True)
    runtime = directory/'en0.txt'
    runtime_packet(WORK/'packets/en0.txt', runtime, 60, 'en', ASSETS, node_limit=155)
    readers = directory/'layout.txt'
    truth_readers = load(OUT/'STAGE0_PINS.json')['cases'][0]['readers']
    readers.write_text(' '.join(map(str, truth_readers))+'\n')
    first = directory/'original'/'native.json'
    second = directory/'reader'/'native.json'
    children = [
        require_child([WORK/'fast', runtime, first], first.parent, 75),
        require_child([NATIVE, runtime, second, '--reader-layout', readers], second.parent, 75),
    ]
    streams = []
    for path in (first, second):
        assert load(path)['status'] == 'NODE_LIMIT'
        events = path.with_suffix('.json.expansions.jsonl')
        with events.open('rb') as stream:
            streams.append(list(islice(stream, 150)))
    assert len(streams[0]) == len(streams[1]) == 150 and streams[0] == streams[1]
    return dict(matches=150, sha256=hashlib.sha256(b''.join(streams[0])).hexdigest(),
                children=children, packet=pin(runtime), explicit_layout=pin(readers))


def run():
    setup()
    assert load(OUT/'STAGE0.json')['status'] == 'PASS'
    checkpoint('STAGE1_START')
    binary = build()
    children = []
    tool = SCRIPT/'rd1452_toys.py'
    require_child([PYTHON, '-B', tool, 'generate'], WORK/'toy_generation', 30)
    for i in range(COUNT):
        for mode in ('spaced', 'free'):
            case = TOYS/str(i)
            run_dir = case/mode
            children.append(require_child([NATIVE, case/'input.txt', run_dir/'native.json',
                                           f'--rd-{mode}', '--exact-keys'], run_dir, 60))
    wrong = TOYS/'wrong_layout'
    receipt = require_child([NATIVE, wrong/'input.txt', wrong/'native.json', '--reader-layout',
                             wrong/'readers.txt'], wrong, 60)
    result = load(wrong/'native.json')
    assert result['status'] == 'UNSAT' and result['certified_completions'] == 0
    require_child([PYTHON, '-B', tool, 'audit'], WORK/'toy_audit', 180)
    comparison = clamped_check()
    cases = load(TOYS/'audit.json')
    checkpoint('STAGE1', status='PASS', build=binary, fixture=pin(TOYS/'fixtures.json'),
               toys=cases, toy_children=children, clamped=comparison,
               wrong_layout=dict(child=receipt, status=result['status'],
                                 input=pin(wrong/'input.txt'), reader_layout=pin(wrong/'readers.txt')))


if __name__ == '__main__':
    try:
        run()
    except Exception as exc:
        checkpoint('STAGE1', status='FAIL', error=repr(exc))
        raise
