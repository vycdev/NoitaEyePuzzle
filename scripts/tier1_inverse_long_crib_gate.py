#!/usr/bin/env python3
"""45: exactly98-character inverse-J crib usefulness, public controls only."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_inverse_long_crib_gate_20261016'
ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 '
LETTERS = ALPHABET[:-1]
INV = [0] + [pow(i, -1, 83) for i in range(1, 83)]
NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
THRESHOLD = {'cases_required': 3, 'total_novel_characters_per_case': 24, 'longest_novel_span_per_case': 12}
PUBLIC = {
 'EN_SOURCE': 'THE OLD TRAVELLER WALKED THROUGH THE FOREST AND LISTENED TO THE WIND AMONG THE TREES '
              'HE CARRIED A SMALL LANTERN AND A BOOK OF STORIES FROM HIS HOME '
              'WHEN EVENING CAME HE FOUND A QUIET PLACE BESIDE THE RIVER AND WAITED FOR THE FIRST STARS '
              'IN THE MORNING HE WOULD CROSS THE WATER AND FOLLOW THE ROAD TOWARD THE MOUNTAINS',
 'EN_TAIL': 'THROUGH THE OPEN WINDOW WE COULD HEAR THE CHILDREN PLAYING IN THE GARDEN '
            'A WOMAN BROUGHT FRESH BREAD TO THE TABLE WHILE HER BROTHER PREPARED THE BOAT '
            'THEIR FRIENDS WOULD ARRIVE BEFORE THE SUN REACHED THE TALL PINE TREE '
            'EVERYONE HAD A DIFFERENT STORY TO TELL ABOUT THE LONG WINTER '
            'AFTER THE MEAL THEY GATHERED THEIR BAGS AND FOLLOWED A NARROW PATH TO THE SHORE '
            'THERE WAS STILL PLENTY OF TIME TO RETURN BEFORE THE RAIN BEGAN',
 'FI_SOURCE': 'VANHA TIET\u00c4J\u00c4 KULKI METS\u00c4SS\u00c4 JA KUUNTELI TUULTA PUIDEN LATVOISSA '
              'H\u00c4N KANTOI PIENT\u00c4 LYHTY\u00c4 JA KIRJAA JOSSA OLI TARINOITA KOTIKYL\u00c4ST\u00c4 '
              'ILLALLA H\u00c4N L\u00d6YSI RAUHALLISEN PAIKAN JOEN RANNALTA JA ODOTTI ENSIMM\u00c4ISI\u00c4 T\u00c4HTI\u00c4 '
              'AAMULLA H\u00c4N AIKOI YLITT\u00c4\u00c4 VEDEN JA JATKAA MATKAA KOHTI VUORIA',
 'FI_TAIL': 'VAPAA TUULI PUHALSI AVOIMESTA IKKUNASTA JA LAPSET LEIKKIV\u00c4T PUUTARHASSA '
            'NAINEN TOI TUORETTA LEIP\u00c4\u00c4 P\u00d6YT\u00c4\u00c4N KUN H\u00c4NEN VELJENS\u00c4 VALMISTELI VENETT\u00c4 '
            'YST\u00c4V\u00c4T SAAPUISIVAT ENNEN KUIN AURINKO NOUSISI KORKEAN M\u00c4NNYN YL\u00c4PUOLELLE '
            'JOKAISELLA OLI OMA TARINANSA PITK\u00c4ST\u00c4 TALVESTA '
            'ATERIAN J\u00c4LKEEN HE KOKOSIVAT TAVARANSA JA SEURASIVAT KAPEAA POLKUA RANTAAN '
            'HEILL\u00c4 OLI VIEL\u00c4 AIKAA PALATA TAKAISIN ENNEN SATEEN ALKUA'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, obj):
    path.write_bytes((json.dumps(obj, ensure_ascii=True, indent=2) + '\n').encode('ascii'))


class Lazy:
    def __init__(self):
        self.permutation = list(range(84)); self.a, self.b, self.c, self.d = 1, 0, 0, 1

    def coordinate(self, x):
        if x == 83:
            numerator, denominator = self.a, self.c
        else:
            numerator, denominator = (self.a * x + self.b) % 83, (self.c * x + self.d) % 83
        return numerator * INV[denominator] % 83 if denominator else 83

    def finite(self):
        return [self.permutation[self.coordinate(i)] for i in range(83)]

    def step(self, j):
        aa, cc = (self.a * j + self.b) % 83, (self.c * j + self.d) % 83
        u = aa * INV[cc] % 83 if cc else 83
        w = self.a * INV[self.c] % 83 if self.c else 83
        emitted = self.permutation[u]; assert emitted != 83
        self.permutation[u], self.permutation[w] = self.permutation[w], self.permutation[u]
        self.a, self.b, self.c, self.d = aa, self.a, cc, self.c
        assert self.permutation[self.coordinate(83)] == 83
        return emitted, u == 83


def physical_encode(text, v, book):
    deck, cipher, states = list(book), [], []
    for ch in text:
        j = (ALPHABET.index(ch) + v) % 83; cipher.append(deck[j])
        deck = [deck[(j + INV[i]) % 83] for i in range(83)]; states.append(tuple(deck))
    return cipher, states


def compile_crib(text, cipher, v):
    lazy = Lazy(); slot_to_card, card_to_slot = {}, {}
    for t, (ch, card) in enumerate(zip(text, cipher, strict=True)):
        slot, _ = lazy.step((ALPHABET.index(ch) + v) % 83)
        if slot in slot_to_card and slot_to_card[slot] != card:
            return None, {'event': t, 'kind': 'SLOT_HAS_TWO_CARDS'}
        if card in card_to_slot and card_to_slot[card] != slot:
            return None, {'event': t, 'kind': 'CARD_HAS_TWO_SLOTS'}
        slot_to_card[slot], card_to_slot[card] = card, slot
    return slot_to_card, None


def forced_read(cipher, v, partial):
    known_inverse = {card: slot for slot, card in partial.items()}; origins = list(range(83)); text, stop = [], None
    for t, card in enumerate(cipher):
        if card not in known_inverse:
            stop = {'kind': 'UNBOUND_CARD', 'text_index': t, 'canonical_index': t + 1, 'card': card}; break
        j = origins.index(known_inverse[card]); p = (j - v) % 83
        if p >= len(ALPHABET):
            stop = {'kind': 'UNUSED_PLAINTEXT_ID', 'text_index': t, 'canonical_index': t + 1, 'id': p}; break
        text.append(ALPHABET[p]); origins = [origins[(j + INV[i]) % 83] for i in range(83)]
    # Reencrypt without filling any initial-book entry.
    origins, replay = list(range(83)), []
    for ch in text:
        j = (ALPHABET.index(ch) + v) % 83; replay.append(partial[origins[j]])
        origins = [origins[(j + INV[i]) % 83] for i in range(83)]
    assert replay == cipher[:len(text)]
    return ''.join(text), stop


def normalize(text, mode):
    upper = unicodedata.normalize('NFC', text).upper()
    return ''.join(ch for ch in upper if ch in LETTERS) if mode == 'L' else ' '.join(''.join(ch if ch in LETTERS else ' ' for ch in upper).split())


def lcp(left, right):
    return next((i for i, (x, y) in enumerate(zip(left, right)) if x != y), min(len(left), len(right)))


def plaintexts(language, mode):
    source = normalize(PUBLIC[language + '_SOURCE'], mode); continuation = normalize(PUBLIC[language + '_TAIL'], mode)
    assert source[:2] == continuation[:2] and source[2] != continuation[2]
    result = {'east1': source[:98]}
    for index, (name, length) in enumerate(zip(NAMES, LENGTHS, strict=True)):
        if name == 'east1':
            continue
        prefix = source[:24] if name in ('west1', 'east2') else continuation[:20] if name in ('east4', 'west4', 'east5') else ''
        tail = continuation[17 * index:] + continuation[:17 * index]
        result[name] = (prefix + tail)[:length]
        assert len(result[name]) == length and set(result[name]) <= set(ALPHABET)
    return result


def run(args):
    out = args.out.resolve()
    if out.exists():
        raise RuntimeError('Fresh output path required; no control resampling.')
    out.mkdir(parents=True); generated = out / 'generated'; generated.mkdir()
    source = Path(__file__).read_bytes(); (generated / 'SOURCE_SNAPSHOT.py').write_bytes(source)
    began = time.monotonic(); lazy = Lazy(); physical = list(range(83)); poles, steps, ranks = 0, 0, set()
    initial_cuts = [0] + list(range(83)) + [0, 0, 82, 1]
    for t in range(344):
        if t < len(initial_cuts):
            j = initial_cuts[t]
        elif lazy.c and t % 3 == 0:
            j = -lazy.d * INV[lazy.c] % 83
        else:
            j = (37 * t + 11) % 83
        ranks.add(j); expected = physical[j]; emitted, pole = lazy.step(j)
        physical = [physical[(j + INV[i]) % 83] for i in range(83)]
        assert emitted == expected and lazy.finite() == physical and sorted(physical) == list(range(83))
        poles += pole; steps += 1
    assert len(ranks) == 83 and poles > 0
    cases, public_packet = [], []
    for seed, (language, mode) in zip(range(45300, 45304), (('EN', 'S'), ('FI', 'S'), ('EN', 'L'), ('FI', 'L')), strict=True):
        rng = random.Random(seed); book = list(range(83)); rng.shuffle(book)
        v = rng.choice([v for v in range(83) if all((p + v) % 83 for p in range(len(ALPHABET)))])
        texts = plaintexts(language, mode); wire = {}; full_state_checks = 0
        for name in NAMES:
            cipher, states = physical_encode(texts[name], v, book); wire[name] = cipher; check = Lazy()
            for t, ch in enumerate(texts[name]):
                slot, _ = check.step((ALPHABET.index(ch) + v) % 83)
                assert book[slot] == cipher[t] and [book[x] for x in check.finite()] == list(states[t]); full_state_checks += 1
            assert all(a != b for a, b in zip(cipher, cipher[1:]))
            metadata = [rng.randrange(83)] + cipher; assert metadata[1:] == cipher
        assert min(lcp(wire['east1'], wire[n]) for n in ('west1', 'east2')) >= 24
        assert min(lcp(wire['east4'], wire[n]) for n in ('west4', 'east5')) >= 20
        fits, partial = [], None
        for candidate_v in range(83):
            candidate, failure = compile_crib(texts['east1'], wire['east1'], candidate_v)
            if failure is None:
                fits.append(candidate_v)
                if candidate_v == v:
                    partial = candidate
        assert partial is not None and all(book[slot] == card for slot, card in partial.items())
        assert len(partial) == len(set(wire['east1'])) and len(partial) < 83
        original_partial = dict(partial); readings = []
        for name in NAMES:
            decoded, stop = forced_read(wire[name], v, partial)
            assert decoded == texts[name][:len(decoded)]
            known = min(98, lcp(wire['east1'], wire[name])); assert decoded[:known] == texts['east1'][:known]
            novel = decoded[known:]
            readings.append({'message': name, 'decoded_prefix_characters': len(decoded), 'source_shared_mask': known,
                'novel_characters': len(novel), 'novel_text': novel, 'stop': stop, 'exact_true_prefix_and_reencryption': True})
        assert partial == original_partial
        total = sum(r['novel_characters'] for r in readings if r['message'] != 'east1')
        longest = max(r['novel_characters'] for r in readings if r['message'] != 'east1')
        useful = total >= THRESHOLD['total_novel_characters_per_case'] and longest >= THRESHOLD['longest_novel_span_per_case']
        cases.append({'public_seed': seed, 'language': language, 'normalization': mode, 'true_v': v,
            'known_E1_characters': 98, 'book_entries_identified': len(partial), 'unbound_book_entries': 83 - len(partial),
            'all83_offset_fit_set': fits, 'true_partial_map_exact': True, 'full_key_recovered': False,
            'finite_full_state_checks': full_state_checks, 'total_novel_characters': total, 'longest_novel_span': longest,
            'usefulness_threshold_pass': useful, 'message_readings': readings})
        public_packet.append({'seed': seed, 'language': language, 'normalization': mode, 'B': book, 'v': v, 'texts': texts, 'cipher': wire})
    save(generated / 'PUBLIC_FIXTURES.json', public_packet); save(out / 'CASES.json', cases)
    passed = sum(r['usefulness_threshold_pass'] for r in cases)
    result = {'status': 'USEFULNESS_PASS' if passed >= THRESHOLD['cases_required'] else 'USEFULNESS_FAIL_STOP',
        'is_SIGNAL': False, 'time': time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime()), 'elapsed_seconds': time.monotonic() - began,
        'threshold': THRESHOLD, 'case_passes': passed, 'case_count': 4, 'all_forced_characters_exact': True,
        'novel_character_totals': [r['total_novel_characters'] for r in cases],
        'longest_novel_spans': [r['longest_novel_span'] for r in cases],
        'bound_book_counts': [r['book_entries_identified'] for r in cases],
        'projective_zero_pole_steps': steps, 'projective_pole_hits': poles, 'all83_cuts_checked': True,
        'exact_full_keys_recovered': 0, 'blind_fitted_key_gate_credit': 0, 'canonical_message_accesses': 0,
        'Kalevala_source_accesses': 0, 'limits': 'Public known-key propagation/usefulness, not unknown-key recovery.98 known characters never identify every B entry here. No real-source/cipher experiment executed.'}
    save(out / 'RESULT.json', result)
    save(out / 'MANIFEST.json', {'source': {'path': Path(__file__).relative_to(ROOT).as_posix(), 'bytes': len(source), 'SHA256': sha(source)},
        'artifacts': [{'path': p.relative_to(out).as_posix(), 'bytes': p.stat().st_size, 'SHA256': sha(p.read_bytes())}
                      for p in sorted(out.rglob('*')) if p.is_file()], 'dependencies': 'Python3.12 standard library; authored public fixtures/seeds embedded in source',
        'regeneration': 'python scripts/tier1_inverse_long_crib_gate.py --out ' + out.relative_to(ROOT).as_posix() + '/generated/reproduction',
        'note': 'Fresh output only; no private inputs or actual cipher/source access. All fixtures are public/given, not blind.'})
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--out', type=Path, default=OUT)
    run(parser.parse_args())
