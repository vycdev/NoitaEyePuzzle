"""Frozen first-eight screen for the once-per-length fixed-hold group bound."""
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
DEPENDENCIES = {
    'scripts/hold_length_group_bound.py': '3e8fc4e0eb6ada9699f8dfbea0670f39257cde3a948acb77fc4f47f903684b29',
    'scripts/hold_normalized_screen.py': '139767b09eb7d75feeda505eebaedb87478c2bba052834acd669d3df5a0cfadf',
    'scripts/hold_occupant_bound.py': 'beb119a63e88dc66e9840f1e0de443a3a3295cb0997bb04b92c8a3c7dda817d0',
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, indent=2)
        stream.write('\n')


def load(relative, name):
    path = ROOT / relative
    if sha(path.read_bytes()) != DEPENDENCIES[relative]:
        raise ValueError('Frozen dependency changed: ' + relative)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    if len(sys.argv) != 2:
        raise SystemExit('Usage: hold_length_group_screen.py FRESH_OUTPUT_DIR')
    output = Path(sys.argv[1])
    output.mkdir(parents=True, exist_ok=False)
    brief = (ROOT / 'scratch/luna_breadth_brief_v3.md').read_text(encoding='utf-8-sig')
    matches = re.findall(r'^SHA256:\s*([0-9a-f]{64})\s*$', brief, re.MULTILINE)
    if len(matches) != 1:
        raise ValueError('Expected literal input digest is ambiguous/missing')
    expected = matches[0]
    source_sha = sha(Path(__file__).read_bytes())
    write(output / 'STARTED.json', {
        'started_utc': datetime.now(timezone.utc).isoformat(), 'source_sha256': source_sha,
        'dependencies': DEPENDENCIES, 'expected_input_sha256_from_literal_brief': expected,
        'input': 'scratch/luna_first_eight_input_v1.json', 'actual_input_access_yet': False,
        'model': 'Common arbitrary reset deck, fixed hold h, common B fixing h. Emit selected card, swap with hold, apply B. One common nonempty support excluding hold; arbitrary base cycle partition.',
        'menu': 'One shared-first-card normalization; drop exactly one event per body and reset suffix time0 with identity frame/hold=common firstcard. Include all82 nonheld positions. Eight designated labels, decreasing |T| with numeric ties. Compute old single-cycle and corrected once-per-length group DP; no tuning.',
        'meaning': 'Exact lower bound for a necessary relaxation. No key/full assignment witness. Fillers may still be reused across different length groups. Reject support<s only if completed bound=s. Unequal prefixes NOT_APPLICABLE; exceptions/caps UNKNOWN.',
        'timeout_seconds': 60, 'external_timeout_required': True,
    })
    begun = time.monotonic()
    try:
        for path, digest in DEPENDENCIES.items():
            if sha((ROOT / path).read_bytes()) != digest:
                raise ValueError('Dependency mismatch before input access: ' + path)
        normalizer = load('scripts/hold_normalized_screen.py', 'normalizer')
        bound = load('scripts/hold_length_group_bound.py', 'group_bound')
        raw = (ROOT / 'scratch/luna_first_eight_input_v1.json').read_bytes()
        if sha(raw) != expected:
            raise ValueError('Isolated input digest mismatch')
        rows = json.loads(raw.decode('utf-8-sig'))['body_rows']
        if len(rows) != 8 or sum(len(values) for _, values in rows) != 914:
            raise ValueError('Input dimensions differ from frozen scope')
        if any(type(x) is not int or not 0 <= x < 83 for _, values in rows for x in values):
            raise ValueError('Invalid trigram/card label')
        result = normalizer.normalize(rows, 83)
        if result['status'] == 'APPLICABLE':
            times = {int(x): set(ts) for x, ts in result['time_sets'].items()}
            if set(times) != set(range(83)) - {result['hold']}:
                raise ValueError('Incomplete normalized position dictionary')
            result['bound'] = bound.evaluate(times, 8)
            result['status'] = 'BOUND_COMPLETED'
        elapsed = time.monotonic() - begun
        if elapsed > 60:
            raise TimeoutError('Declared computation cap exceeded')
        result.update(input_sha256=expected, elapsed_seconds=elapsed,
                      scope='First-eight necessary bound only; markers omitted, ninth absent, reused data, no key/plaintext.')
        write(output / 'result.json', result)
        write(output / 'COMPLETION.json', {'status': result['status'], 'source_sha256': source_sha,
              'result_sha256': sha((output / 'result.json').read_bytes()), 'elapsed_seconds': elapsed,
              'actual_input_read': True, 'dependencies': DEPENDENCIES})
        summary = {key: result[key] for key in ('status', 'hold', 'suffix_events', 'observed_frame_labels', 'elapsed_seconds') if key in result}
        if 'bound' in result:
            summary.update(individual=result['bound']['individual_bound'], grouped=result['bound']['grouped_bound'],
                           path=result['bound']['group_path'])
        print(json.dumps(summary))
    except Exception as error:
        write(output / 'ERROR.json', {'status': 'UNKNOWN_ERROR', 'type': type(error).__name__,
              'message': str(error), 'elapsed_seconds': time.monotonic() - begun})
        raise


if __name__ == '__main__':
    main()
