"""Reconstruct the four published W438 heads from public source records only."""
from pathlib import Path

from audit_run import opening_mask
from ft1578_runtime import ROOT, pin, read, verify, write
from source_replay import public_book, reconstruct
from sz1996_practice import digest
from verify_build import GATE, RESULTS, utc


def main():
    menu_file = GATE / 'menu.json'
    freeze = read(GATE / 'freeze.json')
    verify(freeze['menu'])
    menu = read(menu_file)
    assert menu['book'] == freeze['book']
    verify(menu['book'])
    frame_source = menu['frame']
    assert frame_source['field'] == 'geometry.frame'
    frame = read(ROOT / frame_source['path'])['geometry']['frame']
    assert digest(frame) == frame_source['digest']
    book = public_book()
    runos = list(book)[16:25]
    assert runos == ['XVII', 'XVIII', 'XIX', 'XX', 'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV']
    details = []
    for entry in menu['entries']:
        label = f"{menu['namespace']}/development/source-draw/{entry['draw']}"
        continuation, _, splits = reconstruct(book, runos, label, entry['source'], frame)
        heads = [row[:30] for row in continuation]
        assert heads == entry['heads']
        alphabet = 'abcdefghijklmnopqrstuvwxyz '
        assert opening_mask([[alphabet.index(ch) for ch in row] for row in heads]) == entry['mask']
        details.append(dict(template=entry['index'], label=label, head_cells=sum(map(len, heads)),
                            source_windows=len(entry['source']['windows']), fork_overwrites=len(splits)))
    assert sum(row['head_cells'] for row in details) == 1080
    write(RESULTS / 'menu_source.json', dict(utc=utc(), menu=pin(menu_file), frame=frame_source,
                                            replay_code=pin(ROOT / 'scripts/work/W438/source_replay.py'),
                                            verifier=pin(Path(__file__)), book=menu['book'],
                                            details=details, historical_answers_opened=0))


if __name__ == '__main__':
    main()
