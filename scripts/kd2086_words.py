"""Restore the published portion of the October dictionary without game files."""

import json
import sys
import unicodedata
from urllib.request import urlopen
from xml.etree import ElementTree

from kd2086_run import ROOT, WORK, check, environment, pin, read, stage_clock

OCT = ROOT / 'results/dictionary_key_sweep_20261023'
LOCAL = WORK / 'dictionary'
AZ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
FI = frozenset(AZ + 'ÅÄÖ')


def normalize(word):
    return unicodedata.normalize('NFC', word).upper()


def saved_words(name, words, expected):
    normalized = sorted({word for raw in words if raw and set(word := normalize(raw)) <= FI})
    path = LOCAL / f'{name}.txt'
    path.write_bytes(('\r\n'.join(normalized)+'\r\n').encode('utf-8'))
    receipt = pin(path)
    assert (len(normalized), receipt['sha256']) == (expected['count'], expected['sha256']), name
    return receipt | {'count': len(normalized)}


def retrieve(record, filename):
    path = LOCAL / filename
    if not path.exists():
        with urlopen(record['url'], timeout=30) as stream:
            payload = stream.read(35_000_001)
        assert len(payload) <= 35_000_000
        path.write_bytes(payload)
    receipt = pin(path)
    assert receipt['sha256'] == record['sha256'], filename
    return path.read_bytes()


def restore():
    import re

    sys.path.insert(0, str(WORK / 'deps'))
    from wordfreq import iter_wordlist

    environment(WORK/'tmp')
    deadline = stage_clock(2)
    LOCAL.mkdir(exist_ok=True)
    history = read(OCT / 'WORD_SOURCES.json')
    sources = history['sources']
    pair_pins = read(OCT/'PAIR_PROTOCOL.json')['word_lists']
    restored = {}
    missing = {}
    for name, filename, definition in (
        ('english_dwyl', 'dwyl_english.txt', lambda raw: raw.decode().splitlines()),
        ('finnish_kotus', 'kotus.xml', lambda raw: (node.text for node in ElementTree.fromstring(raw).iter('s'))),
    ):
        check(deadline)
        record = next(record for record in history['inputs'] if record.get('url', '').endswith('/' + {
            'english_dwyl': 'words_alpha.txt', 'finnish_kotus': 'kotus-sanalista_v1.xml'}[name]))
        try:
            restored[name] = saved_words(name, definition(retrieve(record, filename)), sources[name])
        except (OSError, AssertionError) as error:
            missing[name] = f'{type(error).__name__}: {error}'
    for lang, ed in (('en', 'english_pg5186'), ('fi', 'finnish_pg7000')):
        check(deadline)
        name = f'wordfreq_{lang}'
        words = list(iter_wordlist(lang))
        restored[name] = saved_words(name, words, sources[name])
        frequent = []
        seen = set()
        for raw in words:
            word = normalize(raw)
            if word and set(word) <= FI and word not in seen:
                frequent.append(word)
                seen.add(word)
                if len(frequent) == 5000:
                    break
        path = LOCAL/f'frequent_{lang}.json'
        path.write_text(json.dumps(frequent, ensure_ascii=True), encoding='utf-8')
        restored[f'frequent_{lang}'] = pin(path)
        assert len(frequent) == 5000 and pin(path)['sha256'] == pair_pins[lang]['sha256']
        public_book = ROOT/f'data/reference_texts/kalevala_{ed}.txt'
        tokens = re.findall(r'[A-Za-zÅÄÖåäö]+',
                            unicodedata.normalize('NFC', public_book.read_text(encoding='utf-8-sig')))
        name = f'kalevala_{lang}'
        restored[name] = saved_words(name, tokens, sources[name])
    for name in ('game_translation_0', 'game_translation_1', 'game_october', 'game_current'):
        missing[name] = 'Exact archived game/translation source edition absent in this clone.'
    (LOCAL/'provenance.json').write_text(json.dumps(dict(restored=restored, missing=missing),
                                                   indent=2)+'\n', encoding='utf-8')
    print('Restored', sorted(restored), 'unavailable', missing, flush=True)


if __name__ == '__main__':
    restore()
