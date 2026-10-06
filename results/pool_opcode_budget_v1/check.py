"""Tiny exhaustive controls for the additive non-pool-opcode budget."""
import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORDINARY = (0, 1, 2)
OPCODES = (3, 4)


def compatible_cyclic(row, a, b):
    projected = [x for x in row if x in (a, b)]
    return all(x != y for x, y in zip(projected, projected[1:]))


def compatible_shuffled(row, a, b):
    projected = [x for x in row if x in (a, b)]
    phase_bad = set()
    for rank, (x, y) in enumerate(zip(projected, projected[1:])):
        if x == y:
            phase_bad.add(rank % 2)
    return len(phase_bad) < 2


def graph(labels, row, compatible):
    return {(a, b): compatible(row, a, b)
            for a, b in itertools.combinations(labels, 2)}


def max_independent(labels, edges):
    best = ()
    for size in range(len(labels) + 1):
        for candidate in itertools.combinations(labels, size):
            if all(not edges[tuple(sorted((a, b)))]
                   for a, b in itertools.combinations(candidate, 2)):
                if len(candidate) > len(best):
                    best = candidate
    return best


def interleave(base, op_labels, gaps):
    items = [[] for _ in range(len(base) + 1)]
    for label, gap in zip(op_labels, gaps):
        items[gap].append(label)
    out = []
    for i in range(len(base) + 1):
        out.extend(items[i])
        if i < len(base):
            out.append(base[i])
    return out


def write_new(name, value):
    with (HERE / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2)
        f.write('\n')


def run():
    started = json.loads((HERE / 'STARTED.json').read_text(encoding='utf-8'))
    src_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    if started['source_sha256'] != src_hash:
        raise RuntimeError('frozen source hash mismatch')

    rows_checked = 0
    projection_checks = 0
    subset_checks = 0
    max_cases = 0
    rule_summaries = {'cyclic': {'cases': 0, 'max_certificate': 0},
                      'shuffled_bags': {'cases': 0, 'max_certificate': 0}}
    rules = {'cyclic': compatible_cyclic, 'shuffled_bags': compatible_shuffled}
    for n in range(5):
        for base in itertools.product(ORDINARY, repeat=n):
            for q in range(3):
                for op_set in itertools.combinations(OPCODES, q):
                    for op_order in itertools.permutations(op_set):
                        for gaps in itertools.product(range(n + 1), repeat=q):
                            row = interleave(base, op_order, gaps)
                            stripped = [x for x in row if x not in OPCODES]
                            if tuple(stripped) != base:
                                raise AssertionError('ordinary projection changed')
                            rows_checked += 1
                            labels = sorted(set(row))
                            op_observed = set(row) & set(OPCODES)
                            for rule, predicate in rules.items():
                                full = graph(labels, row, predicate)
                                cert = max_independent(labels, full)
                                bsize = len(cert)
                                rule_summaries[rule]['cases'] += 1
                                rule_summaries[rule]['max_certificate'] = max(
                                    rule_summaries[rule]['max_certificate'], bsize)
                                max_cases += 1
                                # Every way the cert might spend slots on known opcode
                                # labels loses at most q cert elements.
                                for r in range(len(op_observed) + 1):
                                    for chosen_opcodes in itertools.combinations(sorted(op_observed), r):
                                        ordinary_labels = sorted(set(labels) - set(chosen_opcodes))
                                        erased_row = [x for x in row if x not in chosen_opcodes]
                                        erased = graph(ordinary_labels, erased_row, predicate)
                                        for a, b in itertools.combinations(ordinary_labels, 2):
                                            if full[(a, b)] != erased[(a, b)]:
                                                raise AssertionError('ordinary pair relation changed')
                                            projection_checks += 1
                                        ordinary_cert = [x for x in cert if x not in chosen_opcodes]
                                        if len(ordinary_cert) < bsize - r:
                                            raise AssertionError('b-q cardinality failed')
                                        for a, b in itertools.combinations(ordinary_cert, 2):
                                            if full[(a, b)] or erased[(a, b)]:
                                                raise AssertionError('certificate lost incompatibility')
                                        subset_checks += 1

    # A state-changing opcode is explicitly outside the theorem: skipping B
    # between ordinary A outputs changes the projected ordinary stream AA.
    state_change_example = {'before': [0, 1], 'opcode': 4,
                           'after_state_changing_skip': [0, 4, 0],
                           'ordinary_projection': [0, 0],
                           'cyclic_pair_compatible_after_skip': False}
    if compatible_cyclic(state_change_example['ordinary_projection'], 0, 1):
        raise AssertionError('state-changing counterexample setup failed')

    result = {
        'status': 'PASS_EXHAUSTIVE_TINY_OPCODE_DELETION_CONTROLS',
        'ordinary_alphabet': list(ORDINARY),
        'opcode_alphabet': list(OPCODES),
        'base_streams': sum(3 ** n for n in range(5)),
        'interleaved_rows_checked': rows_checked,
        'rule_graph_cases': max_cases,
        'ordinary_pair_relation_checks': projection_checks,
        'certificate_subset_checks': subset_checks,
        'rules': rule_summaries,
        'state_changing_counterexample': state_change_example,
        'proof_scope': 'If a pairwise-incompatible certificate B has size b among observed labels and Q is the set of at most q opcode labels, then B\\Q has at least b-q ordinary labels. When opcode emissions do not consume, skip, or reset ordinary state, deleting them leaves each ordinary pair projection unchanged, so B\\Q remains pairwise incompatible and requires at least b-q distinct ordinary pools.',
        'limits': 'This is an additive necessary bound only. It does not identify opcodes, prove the certificate maximal, or cover opcodes that alter ordinary pool state, overloaded labels, changing membership, or other mechanisms.'
    }
    write_new('result.json', result)
    result_sha = hashlib.sha256((HERE / 'result.json').read_bytes()).hexdigest()
    write_new('COMPLETION.json', {'status': 'PASS', 'result_sha256': result_sha,
                                  'actual_input_access': False})
    print(json.dumps({'status': result['status'], 'rows': rows_checked,
                      'pair_checks': projection_checks, 'subset_checks': subset_checks}))


if __name__ == '__main__':
    run()
