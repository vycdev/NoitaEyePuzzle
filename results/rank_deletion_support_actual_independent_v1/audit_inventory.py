"""Independent first-eight target-set inventory audit; no cipher search."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
STARTED = HERE / 'STARTED.json'
INPUT = ROOT / 'scratch' / 'luna_first_eight_input_v1.json'
PRODUCER = ROOT / 'results' / 'rank_deletion_support_actual_v1' / 'COMPLETION.json'
INPUT_SHA256 = 'f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'
POLICIES = (
    ('all_body_symbols_are_outputs', lambda seq: list(seq)),
    ('first_body_symbol_is_seed_forward', lambda seq: list(seq[1:])),
    ('first_body_symbol_is_seed_reverse', lambda seq: list(seq[:-1])),
)


def sha_bytes(blob: bytes) -> str:
    return hashlib.sha256(blob).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def exclusive_json(path: Path, value: dict) -> None:
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, indent=2)
        stream.write('\n')


def check_started() -> dict:
    if not STARTED.is_file():
        raise RuntimeError('fresh STARTED marker missing; actual inputs remain unread')
    marker = json.loads(STARTED.read_text(encoding='utf-8'))
    expected = {
        'source_sha256': sha_file(Path(__file__)),
        'input_path': 'scratch/luna_first_eight_input_v1.json',
        'input_sha256': INPUT_SHA256,
        'producer_completion_path': 'results/rank_deletion_support_actual_v1/COMPLETION.json',
        'body_count': 8,
        'event_count': 914,
        'label_range': [0, 82],
        'policy_names': [name for name, _ in POLICIES],
        'operation': 'independent per-body set counts and pooled union only; no search',
        'scope': 'isolated first-eight inventory; no ninth/raw/corpus/private data',
    }
    for key, value in expected.items():
        if marker.get(key) != value:
            raise RuntimeError(f'STARTED mismatch in {key}')
    return marker


def independent_counts(body_rows: list) -> list[dict]:
    records = []
    for name, select in POLICIES:
        pooled = set()
        per_body = []
        for body_name, sequence in body_rows:
            selected = list(select(sequence))
            distinct = set(selected)
            pooled.update(distinct)
            per_body.append({
                'name': body_name,
                'outputs': len(selected),
                'distinct_targets': len(distinct),
            })
        targets = sorted(pooled)
        count = len(targets)
        records.append({
            'policy': name,
            'pooled_distinct_targets': count,
            'pooled_target_labels': targets,
            'arbitrary_fixed_rankbook_lower_bound': (count + 1) // 2,
            'contiguous_fixed_rankbook_lower_bound': max(0, count - 1),
            'per_body': per_body,
        })
    return records


def main() -> None:
    # Verify the protocol/source hash before the first input or producer-result
    # read/hash. STARTED was written separately after parsing the approved brief.
    marker = check_started()

    input_blob = INPUT.read_bytes()
    input_hash = sha_bytes(input_blob)
    if input_hash != INPUT_SHA256 or input_hash != marker['input_sha256']:
        raise RuntimeError('isolated input identity mismatch')
    data = json.loads(input_blob.decode('utf-8-sig'))
    rows = data.get('body_rows')
    if not isinstance(rows, list) or len(rows) != 8:
        raise RuntimeError('expected exactly eight body_rows')
    names = [row[0] for row in rows if isinstance(row, list) and len(row) == 2]
    if len(names) != 8 or len(set(names)) != 8:
        raise RuntimeError('body names are malformed or duplicated')
    if any(not isinstance(row[1], list) for row in rows):
        raise RuntimeError('body labels must be arrays')
    event_count = sum(len(sequence) for _, sequence in rows)
    if event_count != 914:
        raise RuntimeError(f'expected 914 body events; got {event_count}')
    if any(type(label) is not int or label < 0 or label > 82
           for _, sequence in rows for label in sequence):
        raise RuntimeError('input contains a label outside 0..82')

    independent = independent_counts(rows)

    # Only after STARTED and input identity are verified do we read the saved
    # producer numeric result, for direct comparison of counts and sets.
    producer_blob = PRODUCER.read_bytes()
    producer_hash = sha_bytes(producer_blob)
    producer = json.loads(producer_blob.decode('utf-8-sig'))
    if producer.get('status') != 'COMPLETE' or producer.get('input_sha256') != INPUT_SHA256:
        raise RuntimeError('producer result status or input identity mismatch')
    saved = producer.get('records')
    if not isinstance(saved, list) or len(saved) != len(POLICIES):
        raise RuntimeError('producer result does not contain the three policies')
    if saved != independent:
        raise RuntimeError('producer counts/labels/per-body rows differ from independent tally')
    if any(row['pooled_distinct_targets'] != 83
           or row['arbitrary_fixed_rankbook_lower_bound'] != 42
           or row['contiguous_fixed_rankbook_lower_bound'] != 82
           or row['pooled_target_labels'] != list(range(83))
           for row in independent):
        raise RuntimeError('independent inventory does not imply reported 42/82 bounds')

    result = {
        'status': 'PASS',
        'source_sha256': sha_file(Path(__file__)),
        'started_sha256': sha_file(STARTED),
        'input_sha256': input_hash,
        'producer_completion_sha256': producer_hash,
        'body_count': len(rows),
        'event_count': event_count,
        'independent_policy_records': independent,
        'comparison': 'All three producer policy records match independently reconstructed per-body counts, pooled labels, and lower bounds byte-for-value.',
        'derived_bounds': {
            'arbitrary_fixed_rankbook_minimum': 42,
            'contiguous_fixed_rankbook_minimum': 82,
            'target_labels': list(range(83)),
        },
        'scope': 'Only isolated first-eight input and named producer completion were read; no cipher search or ninth/raw/corpus/private data.',
    }
    exclusive_json(HERE / 'result.json', result)
    completion = {
        'status': 'PASS', 'source_sha256': result['source_sha256'],
        'started_sha256': result['started_sha256'], 'input_sha256': input_hash,
        'producer_completion_sha256': producer_hash,
        'policies_independently_matched': len(independent),
        'all83_targets_each_policy': True,
        'bounds': {'arbitrary': 42, 'contiguous': 82},
        'scope': result['scope'],
    }
    exclusive_json(HERE / 'COMPLETION.json', completion)
    print(json.dumps(completion, indent=2))


if __name__ == '__main__':
    main()
