"""Construct fixed new recovery controls and training-only context models."""
from collections import Counter
from datetime import datetime, timezone
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import random

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
ENCODER = ROOT / 'results/recency_natural_plant_v1/recency_natural_plant_v1.py'
REFS = [
    ('en', 'data/reference_texts/kalevala_english_pg5186.txt',
     'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017',
     'ABCDEFGHIJKLMNOPQRSTUVWXYZ'),
    ('fi', 'data/reference_texts/kalevala_finnish_pg7000.txt',
     '23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631',
     'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6'),
]
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(obj, handle, ensure_ascii=False, indent=2)
        handle.write('\n')


def legal(bodies, key):
    for body in bodies:
        memory = {}
        for label in body:
            symbol = key[label]
            if memory.get(symbol) == label:
                return False
            memory[symbol] = label
    return True


def main():
    pins = {p.relative_to(ROOT).as_posix(): sha(p.read_bytes())
            for p in [Path(__file__), ENCODER]}
    save('PREPARE_STARTED.json', {
        'utc': datetime.now(timezone.utc).isoformat(), 'pins': pins,
        'references': REFS, 'fixed_target_fractions': [0.7, 0.9],
        'target_recipe': 'For each language take exactly 914 normalized characters at floor(7N/10) and floor(9N/10). No target reselection.',
        'training_recipe': 'First floor(3N/5) normalized characters, overlapping counts of lengths1..6; windows stay inside training prefix.',
        'body_lengths': LENGTHS, 'encoder_seed': '2026100600 + case ordinal1..4; emission seed is that plus100000',
        'encoder_rule': 'Existing fixed-pool depth-one encoder: capped Hamilton allocation, seeded label shuffle, unused labels first for coverage, then uniform excluding last same-class label; reset last-memory eachbody.',
        'search_seeds': [10062001, 10062002, 10062003, 10062004],
        'baseline_menu': '12 restarts x200000 proposals, temperature20->0.05, swap0.2, fixed existing quadgram model; all8bodies fitted.',
        'evaluation': 'Freeze candidate selections before reading saved public constructed truth; report exact914character/all83label recovery, local ranks and ambiguities without changing threshold.',
        'scope': 'Synthetic controls only. No Eye or raw ninth access. Corpus regions differ but one book per language does not establish broad language generalization.',
    })
    save('PREPARE_EXECUTION.json', {'utc': datetime.now(timezone.utc).isoformat()})
    for path, digest in pins.items():
        assert sha((ROOT / path).read_bytes()) == digest
    spec = importlib.util.spec_from_file_location('fixed_encoder', ENCODER)
    encoder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(encoder)
    assert legal([[0, 1, 0]], [0, 0])
    assert not legal([[0, 2, 0]], [0, 0, 1])
    assert legal([[0], [0]], [0])
    probe = '*** START OF THE PROJECT GUTENBERG EBOOK TEST ***\nA e\u0308!\n*** END OF THE PROJECT GUTENBERG EBOOK TEST ***'
    assert encoder.normalize_pg(probe.encode('utf-8'), 'A\u00cb')[0] == 'A\u00cb'
    public, truth, model_rows = [], [], []
    for language, path, expected, alphabet in REFS:
        raw = (ROOT / path).read_bytes()
        assert sha(raw) == expected
        normalized, _ = encoder.normalize_pg(raw, alphabet)
        training_end = 3 * len(normalized) // 5
        training = [alphabet.index(c) for c in normalized[:training_end]]
        counts = Counter()
        for order in range(1, 7):
            counts.update(tuple(training[i:i+order]) for i in range(len(training)-order+1))
        model = {'format': 'context-rerank-ngram-v1', 'alphabet': alphabet,
                 'max_context': 5,
                 'counts': [{'tokens': list(tokens), 'count': count}
                            for tokens, count in sorted(counts.items())]}
        encoded = json.dumps(model, ensure_ascii=True, separators=(',', ':')).encode('ascii')
        compressed = gzip.compress(encoded, mtime=0)
        model_name = language + '.ngram.json.gz'
        with (OUT / model_name).open('xb') as handle:
            handle.write(compressed)
        model_rows.append({'language': language, 'file': model_name,
                           'sha256': sha(compressed), 'uncompressed_sha256': sha(encoded),
                           'training_end': training_end, 'normalized_length': len(normalized),
                           'training_sha256': sha(normalized[:training_end].encode('utf-8')),
                           'counts_by_order': {str(n): sum(v for k, v in counts.items() if len(k) == n) for n in range(1, 7)}})
        for numerator in [7, 9]:
            ordinal = len(public) + 1
            case_id = f'case_{ordinal:02d}'
            start = numerator * len(normalized) // 10
            target = normalized[start:start+sum(LENGTHS)]
            assert len(target) == sum(LENGTHS) and start > training_end
            bodies, at = [], 0
            for length in LENGTHS:
                bodies.append(target[at:at+length])
                at += length
            present, _, sizes = encoder.allocate(Counter(target), alphabet, [Counter(b) for b in bodies])
            seed = 2026100600 + ordinal
            labels = list(range(83))
            random.Random(seed).shuffle(labels)
            pools, key, index = {}, [None] * 83, 0
            for c in present:
                pools[c] = labels[index:index+sizes[c]]
                index += sizes[c]
                for label in pools[c]:
                    key[label] = alphabet.index(c)
            cipher, _, used = encoder.encode(bodies, present, sizes, pools, seed+100000)
            assert index == len(used) == 83 and None not in key
            assert legal(cipher, key)
            assert [''.join(alphabet[key[x]] for x in body) for body in cipher] == bodies
            public.append({'case_id': case_id, 'alphabet': alphabet, 'ciphertext_bodies': cipher})
            truth.append({'case_id': case_id, 'language': language, 'start': start,
                          'source_sha256': expected, 'key': key, 'plain_bodies': bodies})
    save('SOLVER_INPUT.json', {'format': 'fresh-recency-controls-v1', 'cases': public})
    save('CONSTRUCTED_TRUTH.json', {'format': 'public-constructed-controls-truth-v1', 'cases': truth})
    save('PREPARE_RESULT.json', {
        'status': 'PASS', 'models': model_rows,
        'fixture_sha256': sha((OUT / 'SOLVER_INPUT.json').read_bytes()),
        'truth_sha256': sha((OUT / 'CONSTRUCTED_TRUTH.json').read_bytes()),
        'cases': [{'case_id': c['case_id'], 'alphabet_size': len(c['alphabet']),
                   'events': sum(map(len, c['ciphertext_bodies'])), 'observed_labels': 83} for c in public],
        'new_eye_input_access': False,
    })
    print(json.dumps({'status': 'PASS', 'cases': len(public), 'model_files': [r['file'] for r in model_rows]}))


if __name__ == '__main__':
    main()
