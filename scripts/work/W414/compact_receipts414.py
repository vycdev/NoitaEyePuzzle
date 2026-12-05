"""Encode proof DAG receipts losslessly so their raw files stay untracked."""

from base64 import b64encode
from hashlib import sha256
from lzma import compress

from run414 import RESULTS, load, save
from robust414 import GENERATED, compact_cover


def compact(pin):
    if pin['directory'] == 'compact':
        return
    name = pin['name']
    raw = GENERATED / f'{name}.json'
    if not raw.exists() and (RESULTS / f'{name}_compact.json').exists():
        data = compact_cover(pin)
        assert len(data) == pin['bytes'] and sha256(data).hexdigest() == pin['sha256']
        return
    data = raw.read_bytes() if raw.exists() else compact_cover(pin)
    assert len(data) == pin['bytes'] and sha256(data).hexdigest() == pin['sha256']
    receipt = {'source': pin, 'encoding': 'xz-base64', 'certificate': b64encode(compress(data)).decode()}
    if len(receipt['certificate']) >= 950_000:
        print(name, 'raw receipt kept in generated storage', flush=True)
        return
    save(f'{name}_compact', receipt)
    assert compact_cover(pin) == data
    print(name, len(data), 'raw bytes', len(receipt['certificate']), 'encoded bytes', flush=True)


if __name__ == '__main__':
    short_search = load('short_search')
    for source in (short_search['complete_cover'], short_search['frontier'], load('frontier_zero_search')['proof_pin']):
        compact(source)
    if (RESULTS / 'budget_eight_search.json').exists():
        compact(load('budget_eight_search')['proof_pin'])
    if (RESULTS / 'finish_eight_search.json').exists():
        for face in load('finish_eight_search')['faces']:
            compact(face['proof_pin'])
