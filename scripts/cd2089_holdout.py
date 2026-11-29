"""Check the pilot book split against the archived reader panels."""

from pathlib import Path
import shutil
from urllib.request import urlopen

from ft1578_runtime import ROOT, environment, free_disk, pin, read, write
from cd2089_banks import OUT, WORK
from cd2089_run import PANEL, checkpoint

REPLACEMENTS = dict(EN1=(79636, 'Mr. Mulliner speaking'), EN2=(78565, 'A mirror of Shalott'),
                    FI1=(79174, 'Historiallisia kertomuksia'), FI2=(79081, 'Tyttö ruusutarhassa ynnä muita novelleja'))


def archived_books():
    seedjoin = ROOT / 'results/seedjoin_1999_20261128/FREEZE.json'
    joinlow = ROOT / 'results/joinlow_1966_20261128/FREEZE.json'
    plan = read(PANEL)
    ids = {item['id'] for panel in (plan['A'], plan['B']) for item in panel['books'].values()}
    ids.update(item['id'] for item in read(seedjoin)['books'].values())
    ids.update(int(Path(item['path']).stem[2:]) for item in read(joinlow)['fresh_books'].values())
    return ids, [pin(path) for path in (seedjoin, joinlow, PANEL)]


def setup():
    checkpoint('HOLDOUT_START', status='RUNNING')
    target = OUT / 'PILOT_PLAN.json'
    plan = read(target)
    seen, archives = archived_books()
    overlaps = {tag: book['id'] for tag, book in plan['books']['plants'].items() if book['id'] in seen}
    assert overlaps.keys() == REPLACEMENTS.keys() and {item[0] for item in REPLACEMENTS.values()}.isdisjoint(seen)
    local = WORK / 'books'
    local.mkdir(exist_ok=True)
    replacements = {}
    for tag, (bid, title) in REPLACEMENTS.items():
        free_disk()
        path = local / f'pg{bid}.txt'
        digits = '/'.join(str(bid)[:-1])
        url = f'https://mirrors.xmission.com/gutenberg/{digits}/{bid}/{bid}-0.txt'
        if not path.exists():
            with urlopen(url, timeout=30) as response:
                data = response.read(2_000_001)
            assert 30_000 <= len(data) <= 2_000_000
            path.write_bytes(data)
        data = path.read_text(encoding='utf-8-sig')
        language = 'English' if tag.startswith('EN') else 'Finnish'
        assert '*** START OF THE PROJECT GUTENBERG EBOOK' in data
        assert '*** END OF THE PROJECT GUTENBERG EBOOK' in data
        replacements[tag] = dict(id=bid, title=title, file=pin(path), lex_limit=12 if language == 'English' else 16,
                                 url=url, catalog=f'https://www.gutenberg.org/ebooks/{bid}')
    archive = WORK / 'holdout_audit_excluded'
    archive.mkdir(exist_ok=False)
    for old in [target, OUT / 'PILOT_PACKETS.json', WORK / 'pilot_packets', WORK / 'pilot_answers',
                WORK / 'pilot30', WORK / 'pilot30.jsonl']:
        shutil.move(old, archive / old.name)
    plan['books']['plants'].update(replacements)
    assert len({book['id'] for book in plan['books']['plants'].values()}) == 8
    assert set(book['id'] for book in plan['books']['plants'].values()).isdisjoint(seen)
    plan['holdout_audit'] = dict(archive_pins=archives, archived_book_ids=sorted(seen), replaced=overlaps,
                                selection='Source identity only, with the original per-sheet seed and size retained.')
    write(target, plan)
    checkpoint('HOLDOUT', status='CORRECTED_BEFORE_PRIMARY_PILOT', previous_book_ids=overlaps,
               replacements=replacements, archive=pin(archive / 'PILOT_PACKETS.json'))


if __name__ == '__main__':
    environment(WORK / 'tmp')
    setup()
