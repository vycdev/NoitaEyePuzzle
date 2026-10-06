"""Review three explicitly named synthetic branches; never open Eye input."""
import ast
from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path
import re
from types import SimpleNamespace
import unicodedata

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
PHASE = 'results/variable_framing_design_v1/phase_screen_v2.py'
RECENCY = 'scripts/recency_selection_design_attempt02.py'
RESET = 'results/register_reset_design_v1/attempt_05/'
SOURCE_PATHS = [PHASE, RECENCY, RESET+'run.py',
    'scripts/aki_25cell_source_screen.py', 'scripts/aki_substitution_calibration_v3.py']


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(relative):
    path = (ROOT / relative).resolve()
    assert path.is_relative_to(ROOT) and path.parts[len(ROOT.parts)] != 'scratch'
    return path.read_bytes()


def js(relative):
    return json.loads(read(relative))


def save(name, value):
    with (OUT/name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2, ensure_ascii=True)
        f.write('\n')


def functions_only(relative, names, namespace=None):
    tree = ast.parse(read(relative).decode('utf-8-sig'))
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in nodes} == set(names)
    env = {} if namespace is None else namespace
    exec(compile(ast.Module(body=nodes, type_ignores=[]), relative, 'exec'), env)
    return env


def framing_inverse(plain, perm, reverse, period, phase):
    chunks = []
    remaining = plain[:]
    take = phase or period
    while remaining:
        block, remaining = remaining[:take], remaining[take:]
        for place in (25, 5, 1):
            chunks.extend(value // place % 5 for value in block)
        take = period
    if reverse:
        chunks.reverse()
    values = []
    for i in range(0, len(chunks), 3):
        digits = [0, 0, 0]
        for j in range(3):
            digits[perm[j]] = chunks[i+j]
        values.append(sum(v*p for v, p in zip(digits, (25, 5, 1))))
    return values


def memory_oracle(word, partition, r):
    memories = {group: [] for group in partition}
    for value in word:
        memory = memories[partition[value]]
        if value in memory:
            return False
        memory.append(value)
        if len(memory) > r:
            memory.pop(0)
    return True


def main():
    reset_start = js(RESET+'STARTED.json')
    pins = [{'path': p, 'sha256': sha(read(p))} for p in SOURCE_PATHS]
    public_pins = list(reset_start['sources'].values())
    save('REVIEW_STARTED.json', {
        'utc': datetime.now(timezone.utc).isoformat(),
        'source': {'path': str(Path(__file__).relative_to(ROOT)), 'sha256': sha(Path(__file__).read_bytes())},
        'sources': pins, 'public_targets': public_pins,
        'scope': 'Post-result independent source/control review. Public text only after this exclusive marker. No Eye input, private fixture, ninth or raw corpus.',
        'framing_menu': 'All six slot permutations, two directions, periods 1..n, q=0..B-1 for n=1..20; plus 84 full-125-triple cases.',
        'recency_menu': 'All three-symbol words lengths 0..7, five set partitions, r=1..3; compare projection checker with explicit memory simulation.',
        'reset_target': 'Pinned normalization and exact floor(80%):next914; independently verify distinct character supports only. Do not repeat bounded encoder.'})
    phase_start = js('results/variable_framing_design_v1/attempt_06/STARTED.json')
    phase_end = js('results/variable_framing_design_v1/attempt_06/COMPLETION.json')
    assert sha(read(PHASE)) == phase_start['source_sha256']
    assert sha(read('results/variable_framing_design_v1/attempt_06/result.json')) == phase_end['result_sha256']
    assert sha(read(RESET+'run.py')) == reset_start['driver_sha256']
    reset_result = js(RESET+'result.json')
    assert reset_result['started_sha256'] == sha(read(RESET+'STARTED.json'))
    assert reset_result['driver_sha256'] == reset_start['driver_sha256']
    assert sha(read('scripts/aki_25cell_source_screen.py')) == reset_start['aki_source_sha256']
    assert sha(read('scripts/aki_substitution_calibration_v3.py')) == reset_start['helper_source_sha256']
    recency_start = js('results/recency_selection_design_v1/attempt_02/STARTED.json')
    for source in recency_start['sources']:
        relative = Path(source['path']).relative_to(ROOT).as_posix()
        assert sha(read(relative)) == source['sha256']

    candidate = functions_only(PHASE, ['candidate'])['candidate']
    framing_cases = 0
    for n in range(1, 21):
        plain = [(37*i+11*n) % 125 for i in range(n)]
        for perm in itertools.permutations(range(3)):
            for reverse in (False, True):
                for period in range(1, n+1):
                    for phase in range(period):
                        encoded = framing_inverse(plain, perm, reverse, period, phase)
                        assert candidate(encoded, perm, reverse, period, phase) == plain
                        framing_cases += 1
    full = list(range(125))
    full_cases = 0
    for period in (1, 7, 19, 125):
        for phase in sorted({0, period-1}):
            for perm in itertools.permutations(range(3)):
                for reverse in (False, True):
                    assert candidate(framing_inverse(full, perm, reverse, period, phase), perm, reverse, period, phase) == full
                    full_cases += 1
    # B=1 has only one phase, hence 84 full-domain cases.
    assert full_cases == 84

    projected = functions_only(RECENCY, ['pool_projection_ok'])['pool_projection_ok']
    partitions = [(0,0,0), (0,0,1), (0,1,0), (0,1,1), (0,1,2)]
    recency_cases = 0
    for n in range(8):
        for word in itertools.product(range(3), repeat=n):
            for partition in partitions:
                for r in (1,2,3):
                    got = projected(word, partition, r)
                    assert got == memory_oracle(word, partition, r)
                    if any(word[i] == word[j] and j-i-1 < r for i in range(n) for j in range(i+1,n)):
                        assert not got
                    recency_cases += 1
            if all(word[i-1] != word[i] for i in range(1,n)):
                assert projected(word, (0,0,0), 1)
    for a,b in itertools.permutations(range(3), 2):
        for partition in partitions:
            if projected((a,b,a), partition, 1):
                assert partition[a] == partition[b]

    pg = functions_only('scripts/aki_25cell_source_screen.py', ['pg_inner_text'], {'re': re})
    norm = functions_only('scripts/aki_substitution_calibration_v3.py', ['normalize_public'], {'unicodedata': unicodedata})
    language_checks = []
    for saved in reset_result['languages']:
        spec = reset_start['sources'][saved['language']]
        raw = read(spec['path'])
        assert sha(raw) == spec['sha256']
        alphabet = spec['alphabet']
        assert len(alphabet) == len(set(alphabet)) == 25 and '\ufffd' not in alphabet
        normalized = norm['normalize_public'](raw, alphabet, SimpleNamespace(pg_inner_text=pg['pg_inner_text']))
        offset = len(normalized)*4//5
        target = normalized[offset:offset+914]
        assert len(target) == 914 and offset == saved['target_start']
        assert len(normalized) == saved['normalized_length']
        counts = []; pos = 0
        for body in saved['body_results']:
            text = target[pos:pos+body['length']]; pos += len(text)
            assert sorted(set(text)) == body['plaintext_characters']
            counts.append(len(set(text)))
            assert counts[-1] == body['distinct_plaintext_characters'] < 25
        assert pos == 914
        combined = len(set(target))
        assert combined == saved['combined_distinct_emitted_register_identities'] < 25
        assert 'literal_replay' not in saved and 'values_by_body' not in saved
        language_checks.append({'language': saved['language'], 'per_body_support': counts,
            'combined_support': combined, 'target_sha256': sha(target.encode('utf-8')),
            'full_25_identity_coverage': 'IMPOSSIBLE_FOR_THIS_FIXED_TARGET_UNDER_A_BIJECTION',
            'encoder_replay': 'NOT_EXECUTED_OR_PERSISTED'})
    result = {'status': 'PASS_SCOPED_REVIEW', 'framing_roundtrips': framing_cases,
        'full_125_domain_roundtrips': full_cases, 'recency_oracle_comparisons': recency_cases,
        'fixed_public_targets': language_checks,
        'limits': ['Only synthetic controls and public target supports; no actual Eye input was opened.',
            'Recency prior marker pins notes but not its own control source; this is a post-result independent source check.',
            'Framing attempt05 menu minima are invalid: two reversals canceled. Attempt06 corrects the candidate only.',
            'Register attempt05 reports completed beams, but did not execute or persist literal replay for its below-25 outcomes.',
            'Register encoder work after the known coverage failure was unnecessary and is not key recovery.'],
        'new_eye_exclusion': False, 'plaintext_recovered': False}
    save('REVIEW_RESULT.json', result)
    save('REVIEW_COMPLETION.json', {'status': result['status'],
        'result': {'path': str((OUT/'REVIEW_RESULT.json').relative_to(ROOT)), 'sha256': sha((OUT/'REVIEW_RESULT.json').read_bytes())}})
    print(json.dumps(result))


if __name__ == '__main__':
    main()
