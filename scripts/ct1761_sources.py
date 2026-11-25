"""Reserve a fresh paired English/Finnish prose cohort via step 1760's checks."""
import re
import subprocess
from unittest.mock import patch

import cz1759_sources as previous
import cz1760_sources as copytrim
from ct1761_run import OUT, WORK, checkpoint, seconds_left
from ft1578_runtime import ROOT, free_disk, read, verify

CANDIDATES = {
    'en': (
        (75548, 'A time of terror', 'Douglas Morey Ford'),
        (79439, 'The slave ship', 'Mary Johnston'),
        (79040, 'Kronstadt', 'Max Pemberton'),
        (79070, 'Meadow Brook', 'Mary Jane Holmes'),
        (79656, 'The best short stories of 1916', 'Edward J. O’Brien'),
        (80001, 'A bird in the hand', 'Randall Garrett'),
        (79922, 'Enough is enough', 'J. Anthony Ferlaine'),
    ),
    'fi': (
        (79289, 'Sirkus ja pyhimys', 'Joel Lehtonen'),
        (79729, 'Naurun loppu', 'Väinö Kolkkala'),
        (75595, 'Raakaleenkorjuu', 'Sheila Kaye-Smith'),
        (79718, 'Kaunis Ambrosine', 'Elinor Glyn'),
        (79754, 'Viisas Mary', 'Joseph Crosby Lincoln'),
        (79521, 'Erkki', 'W. Soini'),
    ),
}
RESERVATIONS = (*copytrim.RESERVATIONS, 'results/copytrim_1760_20261125/SOURCES.json')
ALIASES = {75595: ('Green apple harvest',), 79718: ('Ambrosine’s forty years',),
           79754: ('Wise Mary',), 79070: ('Meadow-Brook',)}
IDENTITY_PATTERNS = copytrim.identity_patterns


def patterns(number, title):
    return [*IDENTITY_PATTERNS(number, title),
            *(IDENTITY_PATTERNS(number, alias)[0] for alias in ALIASES.get(number, ()))]


def select():
    def invoke(args, **kwargs):
        free_disk()
        return subprocess.run(args, cwd=ROOT, check=True, timeout=max(1, seconds_left()), **kwargs)

    with patch.multiple(copytrim, OUT=OUT, WORK=WORK, CANDIDATES=CANDIDATES,
                        RESERVATIONS=RESERVATIONS, checkpoint=checkpoint, invoke=invoke,
                        identity_patterns=patterns), patch.object(previous, 'RECEIPTS', RESERVATIONS):
        books = copytrim.select()
    for spec in books.values():
        verify(spec['raw'])
        header = (ROOT / spec['raw']['path']).read_text(encoding='utf-8-sig').split('*** START OF', 1)[0]
        normalized = previous.normalize(header)
        assert previous.normalize(spec['title']) in normalized, spec['id']
        assert re.search(rf'(?:\bebook\s*#|/ebooks/){spec["id"]}\b', header, flags=re.I), spec['id']
        assert re.search(rf'^Language:\s*{"English" if spec["language"] == "en" else "Finnish"}\s*$',
                         header, flags=re.M), spec['id']
    assert len({spec['normalized_sha256'] for spec in books.values()}) == 4
    earlier = read(ROOT / 'results/copytrim_1760_20261125/SOURCES.json')['books'].values()
    assert not ({spec['id'] for spec in earlier} & {spec['id'] for spec in books.values()})
    checkpoint('SOURCE_CHECK', status='PASS', passed_ids=[spec['id'] for spec in books.values()],
               title_language_and_edition_in_headers=True, normalized_texts_distinct=True,
               source_receipt='SOURCES.json')
    return books
