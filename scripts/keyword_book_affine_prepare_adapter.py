#!/usr/bin/env python3
"""Source-schema repair for58, preserving the original executed driver."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / 'scripts/tier1_keyword_book_affine.py'
spec = importlib.util.spec_from_file_location('immutable58', PATH)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def prepare(out):
    m.guard()
    inputs = []
    mod = m.base_module(inputs)
    models = m.json.loads(m.pinned(m.PACK, inputs))
    assert len(models) == 24
    classes, books = {}, []
    for word in m.WORDS:
        B = m.book(word)
        key = m.canonical(B)
        representative = classes.setdefault(key, word)
        books.append({'word': word, 'book': B, 'canonical': list(key),
                      'representative': representative,
                      'raw_label_class': key == tuple(range(83))})
    ready, deficient = [], []
    for row in models:
        text = row['text']
        assert len(text) == 98 and m.sha(text.encode()) == row['UTF8_SHA256']
        letters, ranks = m.source_coefficients(mod, text)
        assert letters == row['active_letters']
        if 'source_ranks' in row:
            assert ranks == row['source_ranks']
        assert all(set(text) <= set(mod.ALPHABETS[a]) for a in row['membership_aliases'])
        row = dict(row, ranks58=ranks, old_raw_label_contradictions_transfer=False)
        (ready if ranks == [2 * len(letters)] * 2 else deficient).append(row)
    m.save(out / 'BOOKS.json', books)
    m.save(out / 'generated/MODELS.json', ready)
    m.save(out / 'MODEL_METADATA.json', [{k: v for k, v in row.items() if k != 'text'}
                                        for row in ready + deficient])
    m.save(out / 'INPUTS_PREPARE.json', inputs)
    result = {'time': m.now(), 'literal_words': len(books),
              'affine_input_book_classes': len(classes),
              'non_raw_representatives': [b['word'] for b in books if
                                         b['representative'] == b['word'] and not b['raw_label_class']],
              'source_models': len(models), 'full_rank': len(ready),
              'rank_deficient_UNTESTED': [r['id'] for r in deficient],
              'formerly_prefix_closed_now_full_rank': [r['id'] for r in ready if
                                                      r['transferred_prior_contradictions']],
              'canonical_payload_accesses': 0, 'actual_cipher_batches': 0}
    m.save(out / 'PREPARE.json', result)
    print(m.json.dumps(result), flush=True)


if __name__ == '__main__':
    # Verify the preserved implementation before loading any scientific input.
    expected = m.json.loads((ROOT / m.DEFAULT / 'PREPARATION_ERROR.json').read_text())['source']['SHA256']
    assert m.sha(PATH.read_bytes()) == expected
    m.prepare = prepare
    m.main()
