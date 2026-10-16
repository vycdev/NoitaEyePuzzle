#!/usr/bin/env python3
"""58 canonical JSON shape adapter; no scientific/model changes."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREP = ROOT / 'scripts/keyword_book_affine_prepare_adapter.py'
spec = importlib.util.spec_from_file_location('preserved58_prepare_adapter', PREP)
prep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prep)
m = prep.m
original_pinned, original_save = m.pinned, m.save


def pinned(path, inputs):
    raw = original_pinned(path, inputs)
    if path != m.PAYLOAD:
        return raw
    obj = m.json.loads(raw)
    names = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3',
             'east4', 'west4', 'east5')
    data = obj['messages']
    assert isinstance(data, dict) and set(data) == set(names)
    rows = [{'name': n, 'values': data[n]['values']} for n in names]
    assert tuple(len(r['values']) for r in rows) == (99, 103, 118, 102, 137, 124, 119, 120, 114)
    assert all(type(c) is int and 0 <= c < 83 for r in rows for c in r['values'])
    obj['messages'] = rows
    adapted = m.json.dumps(obj).encode()
    inputs.append({'transformation': 'Dictionary to fixed-order name/values rows only',
                   'original_SHA256': m.PINS[path], 'adapted_SHA256': m.sha(adapted),
                   'label_values_changed': 0, 'original_input_pin_retained': True})
    return adapted


def save(path, obj):
    if path.name == 'ACTUAL_STARTED.json':
        path = path.with_name('ACTUAL_STARTED_AFTER_SCHEMA_FIX.json')
    original_save(path, obj)


if __name__ == '__main__':
    errors = ROOT / m.DEFAULT
    expected = m.json.loads((errors / 'PREPARATION_ERROR.json').read_text())['source']['SHA256']
    adapter_expected = m.json.loads((errors / 'PAYLOAD_SCHEMA_ERROR.json').read_text())['adapter']['SHA256']
    assert m.sha(prep.PATH.read_bytes()) == expected
    assert m.sha(PREP.read_bytes()) == adapter_expected
    m.prepare, m.pinned, m.save = prep.prepare, pinned, save
    m.main()
