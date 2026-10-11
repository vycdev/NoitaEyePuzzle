"""Prepare literal generated opening guesses; never open ciphertext or run a cipher."""
import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path

INPUT_PATHS = (
    'notes/CRIB_ATTACK_PLAN.md',
    'results/plaintext_alphabets_20261011/ALPHABETS.json',
    'results/tier1_base83_alphabet_bodies_20261011/ALPHABETS.json',
    'results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json',
    'results/kalevala_opening_cribs_20261011/COMPACT_PREFIXES.json',
)

# Separate exact guesses, not a decoder-side case conversion. Accents and spaces
# are retained; Kalevala remains a proper name in the sentence-case hypothesis.
LITERALS = (
    ('G01', 'TERVETULOA MATKAAJA', 'Tervetuloa matkaaja', 'tervetuloa matkaaja'),
    ('G02', 'HYV\u00c4\u00c4 P\u00c4IV\u00c4\u00c4, ETSIJ\u00c4',
     'Hyv\u00e4\u00e4 p\u00e4iv\u00e4\u00e4, etsij\u00e4',
     'hyv\u00e4\u00e4 p\u00e4iv\u00e4\u00e4, etsij\u00e4'),
    ('G03', 'NOIDAN SALAINEN VIESTI', 'Noidan salainen viesti', 'noidan salainen viesti'),
    ('G04', 'KOLMISILM\u00c4N SALAISUUS', 'Kolmisilm\u00e4n salaisuus',
     'kolmisilm\u00e4n salaisuus'),
    ('G05', 'WELCOME TO THE WORLD', 'Welcome to the world', 'welcome to the world'),
    ('G06', 'GREETINGS, TRAVELLER', 'Greetings, traveller', 'greetings, traveller'),
    ('G07', 'A MESSAGE FOR YOU', 'A message for you', 'a message for you'),
    ('G08', 'THE SONG OF KALEVALA', 'The song of Kalevala', 'the song of kalevala'),
)


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def prepare(root, out):
    # Refuse to overwrite a historical preparation or source pin.
    if out.exists():
        raise SystemExit('Use a fresh output directory; existing artifacts are immutable.')
    raw = {name: (root / name).read_bytes() for name in INPUT_PATHS}
    parsed = {name: json.loads(blob.decode('utf-8-sig')) for name, blob in raw.items()
              if name.endswith('.json')}
    old_table = {
        key: (text.strip(), int(length))
        for key, text, length in re.findall(
            r'\| (G\d{2}) \| [^|]+ \| ([^|]+?) \| (\d+) \| GENERATED GUESS \|',
            raw[INPUT_PATHS[0]].decode('utf-8-sig'))
    }
    assert set(old_table) == {row[0] for row in LITERALS}
    alphabets = parsed[INPUT_PATHS[1]]['alphabets'] + parsed[INPUT_PATHS[2]]['alphabets']
    assert len(alphabets) == 30 and len({a['id'] for a in alphabets}) == 30
    assert all(len(a['characters']) == len(set(a['characters'])) == 83 for a in alphabets)
    old = [(item['id'], item['text']) for item in parsed[INPUT_PATHS[3]]['cribs']]
    old += [(item['id'], item['text']) for item in parsed[INPUT_PATHS[4]]['cribs']]
    old += [(key, value[0]) for key, value in old_table.items()]
    hypotheses, guesses, totals = [], [], {'nominal': 0, 'eligible': 0,
                                         'overlength': 0, 'unsupported': 0}
    for parent, upper, sentence, lower in LITERALS:
        assert old_table[parent] == (upper, len(upper))
        for case, text in [('SENTENCE', sentence), ('LOWER', lower)]:
            assert text == unicodedata.normalize('NFC', text)
            assert len(text) == len(upper) and text != upper
            assert text.upper() == upper
            aliases = [key for key, old_text in old if old_text == text]
            assert not aliases, (parent, case, aliases)
            gid = parent + '-' + case
            eligible = [a['id'] for a in alphabets if set(text) <= set(a['characters'])]
            guesses.append({
                'id': gid, 'parent': parent, 'case': case, 'text': text,
                'length_codepoints': len(text), 'UTF8_sha256': sha(text.encode('utf-8')),
                'codepoints': [f'U+{ord(ch):04X}' for ch in text],
                'provenance': 'GENERATED GUESS; not a sourced Noita quote',
                'rule': 'Exact declared NFC literal; no cipher-side case transform',
                'eligible_alphabet_ids': eligible, 'prior_exact_text_aliases': aliases,
            })
            for group, members, capacity in [
                ('G24', ['east1', 'west1', 'east2'], 24),
                ('G20', ['east4', 'west4', 'east5'], 20),
            ]:
                support = []
                for alphabet in alphabets:
                    missing = sorted(set(text) - set(alphabet['characters']))
                    disposition = ('OVERLENGTH' if len(text) > capacity else
                                   'UNSUPPORTED' if missing else 'ELIGIBLE')
                    totals['nominal'] += 1
                    totals[disposition.lower()] += 1
                    support.append({'alphabet': alphabet['id'], 'status': disposition,
                                    'unsupported_characters': missing})
                hypotheses.append({'id': gid + '-' + group, 'guess_id': gid,
                                   'group': group, 'members': members, 'capacity': capacity,
                                   'text': text, 'length_codepoints': len(text),
                                   'support': support})
    assert len(guesses) == 16 and len(hypotheses) == 32
    assert totals['nominal'] == sum(totals[k] for k in ['eligible', 'overlength', 'unsupported'])
    source = Path(__file__).read_bytes()
    pins = {name: {'bytes': len(blob), 'raw_sha256': sha(blob)} for name, blob in raw.items()}
    out.mkdir(parents=True)
    save(out / 'GUESSES.json', {
        'schema': 'generated-literal-case-cribs-v1', 'status': 'READY; source-only preparation',
        'historical_GEN8_unchanged': True, 'alphabet_catalog': 'P83-001..030',
        'normalization': 'Exact NFC literals; preserve internal spaces/punctuation/accents',
        'case_is_not_a_decoder': True, 'guesses': guesses, 'hypotheses': hypotheses,
    })
    save(out / 'RESULT.json', {
        'status': 'READY; no ciphertext access or cipher result',
        'date': '2026-10-11', 'counts': totals, 'new_literal_guesses': 16,
        'group_hypotheses': 32, 'exact_prior_text_aliases': 0,
        'cipher_trials': 0, 'key_derivations': 0, 'decoded_outputs': 0,
        'unsupported_not_repaired': True, 'overlong_not_trimmed': True,
        'provenance': 'GENERATED GUESS; neither source evidence nor recovered plaintext',
        'limits': 'Prepare for future attempts only. Case changes are not a blanket fixed-book cipher alias; check each actual model separately.',
        'input_pins': pins, 'script': {'path': 'scripts/prepare_sentence_case_cribs.py',
                                    'bytes': len(source), 'raw_sha256': sha(source)},
        'regeneration': 'python -X utf8 scripts/prepare_sentence_case_cribs.py --root . --out results/FRESH_SENTENCE_CASE_CRIBS',
        'dependencies': 'Python3.11+ standard library; no PRNG or network',
    })
    print(json.dumps({'literal_guesses': 16, 'group_hypotheses': 32, 'counts': totals,
                      'cipher_trials': 0, 'ciphertext_access': False}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path('.'))
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    prepare(args.root, args.out)
