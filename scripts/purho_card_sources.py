"""Pinned, allowlisted public card-magic sources; no Eye input access."""
from __future__ import annotations
import hashlib
import itertools
import json
from pathlib import Path
import re
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/purho_card_magic_20261023'
GEN = OUT / 'generated'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def save(name, obj):
    p = OUT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('x', encoding='utf8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=True, indent=2)
        f.write('\n')


def main():
    records = json.loads((OUT / 'SOURCE_URLS.json').read_bytes())
    for r in records:
        p = GEN / 'public' / r['repo'] / r['path']
        b = p.read_bytes()
        blob = hashlib.sha1(f'blob {len(b)}\0'.encode() + b).hexdigest()
        r.update(bytes=len(b), sha256=sha(b), captured_git_blob=blob,
                 exact_blob_match=blob == r['git_blob'])
        # Connector text capture can normalize endings; retain the distinction.
    save('SOURCES.json', records)
    base = GEN / 'public/MemoBinTester/workdir'
    decks = {n: (base / n).read_text('utf8').splitlines() for n in
             ('mnemonica.txt', 'mnemonica_orig.txt', 'mnemonica_test.txt')}
    result = {}
    for name, cards in decks.items():
        bits = [not x.startswith(('ri', 'pa')) for x in cards]
        code = lambda i, j, k: int(bits[i % len(bits)]) + 2*int(bits[j % len(bits)]) + 4*int(bits[k % len(bits)])
        helpers = []
        for i, j, k in itertools.combinations(range(len(bits)), 3):
            values = [code(i+e, j+e, k+e) for e in range(8)]
            if len(set(values)) == 8:
                helpers.append(dict(offsets_zero_based=[i, j, k], codes=values))
        save('generated/helpers_' + name + '.json', helpers)
        result[name] = dict(cards=len(cards), distinct_cards=len(set(cards)),
                            red=sum(bits), black=len(bits)-sum(bits),
                            example_0_7_15=[code(e, 7+e, 15+e) for e in range(8)],
                            offset_triples_tested=len(list(itertools.combinations(range(len(bits)), 3))),
                            zero_duplicate_helpers=len(helpers), first_helpers=helpers[:5])
    save('MEMOBIN.json', dict(decks=result, original_equal=decks['mnemonica.txt']==decks['mnemonica_orig.txt'],
         order=decks['mnemonica.txt'], active='IsRed and GetAsNum; all increasing offset triples; eight cyclic shifts only',
         unused='IsPicture includes ranks1,11,12,13. IsHigherThan7 returns rank%2==0. Swap search commented out.',
         information_limit='3 binary observations encode at most8 values; not52 or83. Distinct code means position within a known eight-position run, not a globally unique stack position.'))
    manifest = json.loads((ROOT / 'results/card_trick_key_sweep_20261023/COMMUNITY_SEARCH.json').read_bytes())
    assert manifest['pin'] == '6dfd9022505e73b46e5481450cea65f2b9b0ef7f'
    query = re.compile(r'mnemonica|mnemonic|memori[sz]ed.{0,30}deck|memorised.{0,30}pack|MemoBin|tamariz|faro|purho|gummikana|card.magic', re.I)
    contexts, rows = [], []
    cache = ROOT / 'results/card_trick_key_sweep_20261023/generated/community'
    for entry in manifest['files']:
        assert entry['path'].startswith('corpus/threads/')
        b = (cache / entry['path']).read_bytes()
        assert sha(b) == entry['sha256']
        assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest() == entry['git_blob']
        lines = b.decode('utf8').split('\n')
        hits = [i for i, line in enumerate(lines) if query.search(line)]
        rows.append(dict(path=entry['path'], sha256=sha(b), bytes=len(b),
                         git_blob=entry['git_blob'], hit_lines=[i+1 for i in hits]))
        for i in hits:
            contexts.append('FILE '+entry['path']+' LINE '+str(i+1)+'\n'+'\n'.join(
                f'{j+1}: {lines[j]}' for j in range(max(0,i-4), min(len(lines),i+9))))
    (GEN / 'COMMUNITY_CONTEXT.txt').write_text('\n\n'.join(contexts), encoding='utf8', newline='\n')
    save('COMMUNITY.json', dict(pin=manifest['pin'], query=query.pattern, files=rows,
         total_hits=sum(len(x['hit_lines']) for x in rows),
         exact_manifest_source='results/card_trick_key_sweep_20261023/COMMUNITY_SEARCH.json',
         scope='All96 explicitly enumerated pinned public corpus/threads files; literal newline line numbers. No general Discord coverage claim.'))
    print(json.dumps(dict(sources=len(records), exact_blob_matches=sum(r['exact_blob_match'] for r in records),
        memo=result, community_files=len(rows), community_hits=sum(len(x['hit_lines']) for x in rows))))


def qr():
    pin='9143353e59238a7767b02d18c446f2e47172a6b5'
    named={'Source/qr_test.cpp':'0452700a97ff5766b91d6e27ec3c0d87109a0631',
           'Source/qr_parser.cpp':'50426ec8b0549342fe74750da424b16a5233e64b',
           'Source/qr_utils.h':'6d240dc3960e84a1c8801034d447498927f51da6'}
    rows=[]
    for path,blob in named.items():
        url=f'https://raw.githubusercontent.com/gummikana/qr_test/{pin}/{path}'
        request=urllib.request.Request(url,headers={'User-Agent':'NoitaEyePuzzle-public-source-audit'})
        with urllib.request.urlopen(request,timeout=30) as response:b=response.read()
        assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==blob
        target=GEN/'public/qr_test'/path;target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb') as f:f.write(b)
        rows.append(dict(path=path,url=url,bytes=len(b),git_blob=blob,sha256=sha(b)))
    save('QR_SOURCE_AUDIT.json',dict(pin=pin,files=rows,
        scope='Followed the public thread card-image reference after the literal screen; no additional cipher trials, image assets or execution.',
        active_path='QRTest::Init calls DoCard(test/t7.jpg,cards/h12.png,test_image.jpg). DoCard tries12 threshold/marker passes, locates four corner regions, fills and blurs marker areas, projects an externally selected card image through four triangles, composites, resizes to width800 and saves. The command-line path takes source/card/output image filenames.',
        limit='This active card-image compositing path does not select a card from a memorized deck, decode text, implement a faro, or supply an83-value cipher rule. Missing test/card images were not downloaded. The full general QR/image utility implementation was not validated.',
        regeneration='python -X utf8 scripts/purho_card_sources.py qr in a fresh output copy'))
    print(json.dumps(dict(source_files=len(rows),bytes=sum(r['bytes'] for r in rows))))


if __name__ == '__main__':
    qr() if len(sys.argv)>1 and sys.argv[1]=='qr' else main()
