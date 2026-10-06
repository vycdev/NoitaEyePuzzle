"""Exact source screening with arbitrary, possibly repeated, reset symbols.

This changes only the injectivity premise of the prior 25-cell screen.
Equal register identities must emit equal characters; different identities
may emit the same character. Body resets and tap phases are independent.
"""
from datetime import datetime, timezone
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import re
import time

ROOT = Path(__file__).resolve().parents[1]
AKI_PATH = 'scripts/aki_25cell_source_screen.py'
AKI_SHA = 'cb791c618fc17bc35a1134bfdfac26b8cbe84d2b2529dbebb33d8ddf614fe7c5'
INPUT_PATH = 'scratch/luna_first_eight_input_v1.json'
INPUT_SHA = 'f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]
NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4']
SOURCES = {
    'english': {'path': 'data/reference_texts/kalevala_english_pg5186.txt',
                'sha256': 'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017'},
    'finnish': {'path': 'data/reference_texts/kalevala_finnish_pg7000.txt',
                'sha256': '23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631'},
}
CAP = 5000
SECONDS = 60


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write(out, name, obj):
    with (out / name).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(obj, stream, indent=2, ensure_ascii=False)
        stream.write('\n')


def load_aki():
    path = ROOT / AKI_PATH
    assert sha(path.read_bytes()) == AKI_SHA
    spec = importlib.util.spec_from_file_location('aki_repeated_dependency', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def equality_edges(labels):
    """One edge to the first occurrence is a sufficient equality basis."""
    first, edges = {}, []
    for index, label in enumerate(labels):
        if label in first:
            edges.append((first[label], index))
        else:
            first[label] = index
    return edges


def mapping(labels, window):
    if len(labels) != len(window):
        return None
    result = {}
    for label, char in zip(labels, window):
        if label in result and result[label] != char:
            return None
        result[label] = char
    return result


def scan(labels, source, deadline=None, cap=CAP):
    if not labels or cap < 1:
        raise ValueError('nonempty tape and positive cap required')
    edges = equality_edges(labels)
    width = len(labels)
    total = max(0, len(source) - width + 1)
    matches = []
    checked = 0
    for start in range(total):
        if checked % 1024 == 0 and deadline is not None and time.monotonic() >= deadline:
            return {'status': 'UNKNOWN_TIME_CAP', 'offsets_total': total,
                    'offsets_checked': checked, 'matches': matches}
        good = True
        for left, right in edges:
            if source[start + left] != source[start + right]:
                good = False
                break
        checked += 1
        if good:
            if len(matches) == cap:
                return {'status': 'UNKNOWN_MATCH_CAP', 'offsets_total': total,
                        'offsets_checked': checked, 'matches': matches,
                        'match_count_at_least': cap + 1}
            m = mapping(labels, source[start:start + width])
            assert m is not None
            matches.append({'offset': start, 'mapping': {str(k): v for k, v in sorted(m.items())}})
    return {'status': 'COMPLETE', 'offsets_total': total,
            'offsets_checked': checked, 'matches': matches}


def controls(out):
    out.mkdir(exist_ok=False)
    seed = 2026100631
    write(out, 'STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(),
        'driver_sha256': sha(Path(__file__).read_bytes()), 'aki_sha256': AKI_SHA,
        'seed': seed, 'tiny_cases': 500, 'full_source_length': 800000,
        'body_lengths': LENGTHS, 'full_phases': [0, 1, 2],
        'cap': CAP, 'seconds': SECONDS, 'input_or_public_corpus_access': False,
        'key': '25 entries cycling seven symbols, shuffled by seed; deliberately noninjective',
        'encoder': 'Each body starts with a seeded permutation of 0..82, then seeded uniform0..82 values; literal simulation supplies plaintext.',
    })
    begin = time.monotonic()
    aki = load_aki()
    rng = random.Random(seed)
    for _ in range(500):
        labels = [rng.randrange(5) for _ in range(rng.randint(1, 9))]
        source = ''.join(rng.choice('ABCD') for _ in range(rng.randint(0, 35)))
        expected = []
        for pos in range(max(0, len(source)-len(labels)+1)):
            w = source[pos:pos+len(labels)]
            if all(labels[i] != labels[j] or w[i] == w[j]
                   for i in range(len(labels)) for j in range(i)):
                expected.append(pos)
        got = scan(labels, source)
        assert got['status'] == 'COMPLETE'
        assert [m['offset'] for m in got['matches']] == expected
    assert mapping([0, 1, 0], 'AAA') == {0:'A', 1:'A'}
    assert mapping([0, 1, 0], 'AAB') is None
    assert scan([0], 'AAAA', cap=2)['status'] == 'UNKNOWN_MATCH_CAP'
    assert scan([0, 0], 'ABAB', deadline=time.monotonic()-1)['status'] == 'UNKNOWN_TIME_CAP'
    key = [chr(65 + i % 7) for i in range(25)]
    rng.shuffle(key)
    source = [rng.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ') for _ in range(800000)]
    offsets = [0, 100000, 200000, 300000, 400000, 500000, 600000, 800000-LENGTHS[-1]]
    bodies = []
    for i, width in enumerate(LENGTHS):
        values = list(range(83))
        rng.shuffle(values)
        values.extend(rng.randrange(83) for _ in range(width-83))
        phase = i % 3
        plain, _ = aki.simulate(key, values, phase)
        tape, _ = aki.label_tape(values, phase)
        assert tuple(key[x] for x in tape) == plain
        source[offsets[i]:offsets[i]+width] = plain
        bodies.append({'name': NAMES[i], 'values': values, 'phase': phase,
                       'tape': tape, 'plaintext': ''.join(plain), 'offset': offsets[i]})
    source = ''.join(source)
    scans = []
    deadline = time.monotonic() + SECONDS
    for body in bodies:
        for phase in range(3):
            tape, _ = aki.label_tape(body['values'], phase)
            result = scan(tape, source, deadline)
            assert result['status'] == 'COMPLETE', result['status']
            if phase == body['phase']:
                assert any(m['offset'] == body['offset'] and all(key[int(k)] == v for k,v in m['mapping'].items()) for m in result['matches'])
            scans.append({'name': body['name'], 'phase': phase, **result})
    write(out, 'plant.json', {'key': key, 'bodies': bodies, 'source_sha256': sha(source.encode()),
                              'source_seed': seed, 'source_length': len(source)})
    write(out, 'result.json', {'status':'PASS_SYNTHETIC', 'tiny_oracle_cases': 500,
        'full_scans': scans, 'known_windows_recovered': 8,
        'total_values': sum(len(b['values']) for b in bodies), 'every_body_contains_all83': True,
        'distinct_reset_characters':len(set(key)), 'elapsed_seconds':time.monotonic()-begin})
    write(out, 'COMPLETION.json', {'status':'PASS', 'result_sha256': sha((out/'result.json').read_bytes()),
                                  'actual_input_or_public_corpus_access':False})
    print(json.dumps({'status':'PASS_SYNTHETIC','tiny':500,'full_scans':24,'recovered_windows':8,'elapsed':time.monotonic()-begin}),flush=True)


def freeze(out):
    brief = (ROOT / 'scratch/luna_breadth_brief_v3.md').read_text(encoding='utf-8-sig')
    assert INPUT_SHA in re.findall(r'\b[a-fA-F0-9]{64}\b', brief)
    completion = ROOT / 'results/aki_repeated_reset_controls_v1/COMPLETION.json'
    assert json.loads(completion.read_text(encoding='utf-8'))['status'] == 'PASS'
    out.mkdir(exist_ok=False)
    write(out, 'STARTED.json', {'utc':datetime.now(timezone.utc).isoformat(),
        'driver_sha256':sha(Path(__file__).read_bytes()), 'aki_path':AKI_PATH, 'aki_sha256':AKI_SHA,
        'input_path':INPUT_PATH,'input_sha256_from_brief':INPUT_SHA,
        'sources':SOURCES,'normalizations':['letters_only','letters_collapsed_space'],
        'body_names':NAMES,'body_lengths':LENGTHS,'phase_menu':[0,1,2],
        'match_cap':CAP,'seconds_per_case':SECONDS,
        'positive_controls_sha256':sha(completion.read_bytes()),
        'model':'Pinned25cellpermutations, canonicalforwardtriples; arbitrary possibly repeated25cell reset contents and phase independently per body; equalidentity implies equalcharacter but differentidentities may coincide. Complete contiguous normalizedsource windows only.',
        'scope':'Reused isolatedfirsteight914events, not blind. Initial markers omitted. No ninth/key/content explanation. Zero complete witness closes only the namedsource/rules combinations, not a language or unknown text.',
    })
    print('FROZEN: no actual input or corpus access',flush=True)


def actual(out, case):
    protocol = json.loads((out/'STARTED.json').read_text(encoding='utf-8'))
    assert protocol['driver_sha256'] == sha(Path(__file__).read_bytes())
    assert protocol['aki_sha256'] == AKI_SHA and protocol['sources'] == SOURCES
    menu = [(language, policy) for language in SOURCES for policy in protocol['normalizations']]
    language, policy = menu[case]
    tag = language+'_'+policy
    write(out, tag+'_STARTED.json', {'utc':datetime.now(timezone.utc).isoformat(),
        'protocol_sha256':sha((out/'STARTED.json').read_bytes()),'case':case,'language':language,'normalization':policy})
    begin = time.monotonic()
    aki = load_aki()
    source_raw = (ROOT/SOURCES[language]['path']).read_bytes()
    assert sha(source_raw) == SOURCES[language]['sha256']
    source = aki.normalize_pg(source_raw.decode('utf-8'), policy)
    raw = (ROOT/INPUT_PATH).read_bytes()
    assert sha(raw) == protocol['input_sha256_from_brief'] == INPUT_SHA
    rows = json.loads(raw.decode('utf-8-sig'))['body_rows']
    aki.validate_body_rows(rows)
    assert [len(v) for _,v in rows] == LENGTHS
    bodies = []
    deadline = begin + SECONDS
    for name, values in rows:
        phases = []
        for phase in range(3):
            tape, _ = aki.label_tape(values, phase)
            phases.append({'phase':phase,'tape':tape,**scan(tape,source,deadline)})
        bodies.append({'name':name,'length':len(values),'phases':phases})
    complete = all(p['status']=='COMPLETE' for b in bodies for p in b['phases'])
    result = {'status':'COMPLETE' if complete else 'INCONCLUSIVE_CAP',
        'language':language,'normalization':policy,'source_sha256':sha(source_raw),
        'normalized_sha256':sha(source.encode()),'normalized_length':len(source),
        'input_sha256':sha(raw),'bodies':bodies,'elapsed_seconds':time.monotonic()-begin,
        'total_offsets':sum(p['offsets_total'] for b in bodies for p in b['phases']),
        'checked_offsets':sum(p['offsets_checked'] for b in bodies for p in b['phases']),
        'matches':sum(len(p['matches']) for b in bodies for p in b['phases']),
        'scope':protocol['scope']}
    write(out,tag+'_result.json',result)
    print(json.dumps({k:result[k] for k in ['status','language','normalization','elapsed_seconds','total_offsets','checked_offsets','matches']}),flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['controls','freeze','actual'])
    parser.add_argument('--out',required=True)
    parser.add_argument('--case',type=int,choices=range(4))
    args=parser.parse_args()
    out=(ROOT/args.out).resolve()
    assert out.is_relative_to(ROOT/'results')
    if args.mode=='controls': controls(out)
    elif args.mode=='freeze': freeze(out)
    else:
        if args.case is None: parser.error('--case required for actual')
        actual(out,args.case)
