"""Direct base-permutation audit of the nonempty synthetic tangent witness."""
import hashlib
import importlib.util
import json
from fractions import Fraction
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
PARENT = OUT.parent / 'review.py'
PARENT_SHA = 'b7421ea2ef9a53dd65a6259af149af61e7c52a7a7ec67b086c624dceafdb45c0'
TIMES = {0: {5,7,8}, 1: {3,4}, 2: {5,10}, 3: {0,2,6}, 4: {9}}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write_new(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, indent=2)
        stream.write('\n')


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


def main():
    if sha(PARENT.read_bytes()) != PARENT_SHA:
        raise ValueError('Parent direct-oracle source changed')
    write_new('STARTED.json', {'source_sha256': sha(Path(__file__).read_bytes()),
        'parent_review_sha256': PARENT_SHA, 'actual_input_access': False,
        'times': {str(k): sorted(v) for k,v in TIMES.items()}, 'prices': ['0','0','-1/2'],
        'menu': 'All120 five-label base permutations, plus the unchanged rational tangent evaluator; synthetic all-nonempty witness only.'})
    review = load('parent_direct_oracle', PARENT)
    if sha(review.WORKER.read_bytes()) != review.EXPECTED:
        raise ValueError('Tangent source changed')
    worker = load('tangent_nonempty_replay', review.WORKER)
    group = worker.load(worker.GROUP_PATH, 'group_nonempty_replay', worker.GROUP_SHA)
    exact, bases = review.all_bases(TIMES)
    base = group.evaluate(TIMES, 2)['grouped_bound']
    priced, fractional, _ = worker.priced_bound(TIMES, 2, (Fraction(0),Fraction(0),Fraction(-1,2)), group)
    if (base, priced, exact) != (3,4,4) or len(bases) != 120 or any(len(row['support']) < priced for row in bases):
        raise ValueError('Nonempty direct-oracle mismatch')
    write_new('result.json', {'status': 'PASS_NONEMPTY_DIRECT_BASE_ORACLE', 'unpriced': base,
        'priced': priced, 'fractional_before_ceiling': str(fractional), 'direct_exact': exact,
        'all_times_nonempty': True, 'all_bases': bases, 'actual_input_access': False,
        'limit': 'Five-label synthetic witness, not a full-size benchmark or second implementation of the priced dynamic program.'})
    write_new('COMPLETION.json', {'status': 'PASS_NONEMPTY_DIRECT_BASE_ORACLE',
        'source_sha256': sha(Path(__file__).read_bytes()),
        'result_sha256': sha((OUT/'result.json').read_bytes()), 'direct_base_permutations': 120})
    print('PASS_NONEMPTY_DIRECT_BASE_ORACLE: 3 -> 4 = exact4')


if __name__ == '__main__':
    main()
