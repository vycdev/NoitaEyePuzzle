"""Check the tracked experiment ledger and public-text provenance before any draw."""

import re
from subprocess import check_output
from unittest.mock import patch

from ft1578_runtime import ROOT, pin, write
from sw1853_run import OUT, WORK, checkpoint

ENGLISH = (
    (79960, 'The mysterious Miss Morrisot', 'Valentine Williams'),
    (79967, 'Home and garden', 'Gertrude Jekyll'),
    (79969, 'Inside the shell', 'Helen Rose Hull'),
    (79964, 'Mothers still', 'Helen Rose Hull'),
    (79947, 'Sixty-four, ninety-four!', 'Ralph Hale Mottram'),
    (79909, 'At the sign of the Blue Boar', 'Emma Leslie'),
    (79908, 'The sign of evil', 'Robert McNair Wilson'),
    (79906, 'By Allah who made tigers', 'Talbot Mundy'),
    (79755, 'Twilight', 'Annette Lyster'),
    (79742, 'The luck of Roaring Camp', 'Bret Harte'),
)
FINNISH = (
    (79956, 'Setä Samulin ylioppilaana', 'Margit Borg'),
    (79955, 'Rocambolen nuoruus', 'Ponson du Terrail'),
    (79949, 'Lumimyrskyssä', 'Adolf Schmitthenner'),
    (79948, 'Suomalaisen talonpojan elämänvaiheet', 'Zefanias Suutarla'),
    (79898, 'Jumalten ja ihmisten suosikit', 'Elsa Soini'),
    (79897, 'Ahkeruus ja rehellisyys', 'Chr. von Schmid'),
    (79754, 'Viisas Mary', 'Joseph Crosby Lincoln'),
    (79753, 'Puhdasta jälkeä', 'Väinö Kolkkala'),
    (79729, 'Naurun loppu', 'Väinö Kolkkala'),
    (79728, 'Maan suola', 'Väinö Kolkkala'),
    (79718, 'Kaunis Ambrosine', 'Elinor Glyn'),
    (79710, 'Auringon nousun maahan', 'Heikki Toppila'),
    (79199, 'Syylliset ja syyttömät', 'Lauri Haarla'),
    (79147, 'Valeriaanaa!', 'Kasperi Tanttu'),
    (78845, 'Julian päiväkirja', 'Peter Nansen'),
    (78769, 'Myrtti ja alppiruusu', 'Joel Lehtonen'),
    (78591, 'Kaunis sepänemäntä', 'Géza Gárdonyi'),
    (78554, 'Keveä kesäinen tarina', 'Albert Theodor Gnudtzmann'),
    (78487, 'Aamukellot', 'Kaarle Halme'),
    (78366, 'Taiteilijan lemmentarina', 'Vsevolod Mikhailovich Garshin'),
    (78200, 'Vanhempieni romaani', 'Arvid Järnefelt'),
    (78096, 'Hajamuistelmia pakolaiselämästä', 'Aatto Sirén'),
    (78018, 'Karavaani ja muita juttuja', 'Pentti Haanpää'),
    (77927, 'Tuuli käy heidän ylitseen', 'Pentti Haanpää'),
    (77491, 'Uponnut maailma', 'L. Onerva'),
    (77189, 'Susamel y.m. kertomuksia', 'Jonas Lie'),
    (76909, 'Vanhojen neitien talo', 'Sven Lidman'),
    (76840, 'Elettyjä pikkuseikkailuja', 'Knut Hamsun'),
    (76589, 'Mitä kylvää sitä niittää', 'Heikki Meriläinen'),
    (76508, 'Karu Kamarani', 'Heikki Välisalmi'),
    (76431, 'Omalla konnulla', 'Aapo Pärmänen'),
    (76325, 'Pyhäaamu Anttilan pihalla', 'Veera Roos'),
    (76259, 'Orvon onni', 'Heikki Meriläinen'),
    (76226, 'Opin sauna', 'Maila Talvio'),
    (76169, 'Pikakuvia Raja-Karjalasta', 'Ernst Lampén'),
    (76080, 'Muistojen mailta', 'Hilja Liinamaa-Pärssinen'),
    (76010, 'Kultahuntu', 'Hanna Cederholm'),
    (75902, 'Naamioitua rakkautta', 'Honoré de Balzac'),
    (75831, 'Viisi vuotta elämästäni', 'Alfred Dreyfus'),
    (75647, 'Kuin unta näkeväiset', 'Helene Christaller'),
    (75573, 'Nuorten tuomio', 'Lauri Haarla'),
    (75430, 'Lapsuudenkoti', 'Selma Lagerlöf'),
    (75259, 'Lankeemus', 'Emmanuel Bove'),
    (75162, 'Kotikaiho', 'Grazia Deledda'),
    (75046, 'Aseistettu rakkaus', 'Rafael Sabatini'),
    (74845, 'Illan varjot', 'Eduard von Keyserling'),
    (74715, 'Syyttäjät', 'L. Onerva'),
    (74634, 'Mestari Garp', 'Kaarle Halme'),
    (74387, 'Elämän harha', 'Hilja Pärssinen'),
    (74320, 'Henkensä uhalla', 'Martti Wuori'),
    (74279, 'Lukukammio', 'Ragnar Josephson'),
    (74028, 'Kultasydän', 'Selma Lagerlöf'),
)
CASES = ('pilot', 'fresh0', 'fresh1', 'floor')


def ledger():
    paths = ('notes/IDEAS.md', 'data/research-map.json')
    search = re.compile(r'free.?site|free.?reader|sites? withheld|reader.{0,20}withheld|'
                        r'unknown sites?|W4|W8|whole text|1849', re.I)
    prior = {
        '1577/1580/1587/1591/1594/1595/1604': '29-card W4 or wider work, including unrestricted sites and family F',
        '1611': '83 cards, fixed floor layout, triple-return screen',
        '1778': '83-card whole-text English W4 with sites withheld at intake. It gave the exact reader '
                'three fixed banks and capped with zero keys. The new exact search also changes the bank.',
        '1783': 'Whole-text handoff and fresh attempts used L1249. The archived W4 English '
                'bank was an input to the wrong-law L1249 local-repair diagnostic.',
        '1784/1791/1801/1812/1821/1825/1829/1837': '83-card W4, bank supplied',
        '1795–1830 free-site series/1836/1849': '83 cards, sites withheld or refuted, L1249 rows',
    }
    revision = check_output(['git', 'rev-parse', 'origin/main'], cwd=ROOT, text=True).strip()
    records = {}
    for path in paths:
        data = check_output(['git', 'show', f'{revision}:{path}'], cwd=ROOT, text=True)
        lines = [i for i, line in enumerate(data.splitlines(), 1) if search.search(line)]
        records[path] = dict(lines_scanned=len(data.splitlines()), matching_lines=len(lines))
    return dict(exact_duplicate=False, main_revision=revision, ledger=records, earlier_work=prior,
                target='83 cards, nine messages, whole supplied text, independent W4 moves and free sites')


def sources():
    import sn1801_sources as history
    import sw1791_floor as downloader

    old_allowed = history.allowed

    def allowed(path):
        if 'sw1853_' in path or 'sitesw4_1853' in path or path == 'notes/pending/step1853_IDEAS_ROWS.md':
            return False
        if history.RESTRICTED.search(path):
            return False
        return (old_allowed(path) or path in ('README.md', 'data/research-map.json')
                or path.startswith('scripts/') and path.endswith(('.py', '.cpp', '.cjs', '.md'))
                or bool(re.fullmatch(r'results/[^/]+/(?:STAGE0|INTAKE|START|[A-Z_]*INPUTS)\.json', path)))

    def audit_checkpoint(label, **fields):
        return checkpoint('BOOKS_' + label, **fields)

    options = [('en', ENGLISH, 'English'), ('fi', FINNISH, 'Finnish')]
    before = {str(row[0]): dict(id=row[0], title=row[1]) for _, rows, _ in options for row in rows}
    with patch.multiple(history, WORK=WORK, OUT=OUT, allowed=allowed), \
            patch.object(history.panel, 'checkpoint', audit_checkpoint), \
            patch.object(downloader, 'WORK', WORK):
        review = history.audit(before, 'CANDIDATE', require_clear=False)
        found, failures = {}, {}
        for language, rows, label in options:
            chosen = []
            for row in rows:
                if review[str(row[0])] or (chosen and any(x['author'] == row[2] for x in chosen)):
                    continue
                try:
                    record = downloader.fetch_book((*row, label))
                except OSError as error:
                    failures[str(row[0])] = str(error)
                    continue
                chosen.append(record)
                if len(chosen) == len(CASES):
                    break
            if len(chosen) < len(CASES):
                raise OSError((language, len(chosen), failures))
            found.update({f'{stage}-{language}': row for stage, row in zip(CASES, chosen, strict=True)})
        assert len({row['normalized_sha256'] for row in found.values()}) == len(found)
        history.audit(found, 'SELECTED')
    write(OUT / 'BOOKS.json', dict(books=found, fetch_failures=failures,
                                 catalogue='https://mirrors.xmission.com/gutenberg/GUTINDEX.ALL',
                                 id_title_audit=pin(OUT / 'BOOKS_CANDIDATE_SOURCES.json'),
                                 hash_audit=pin(OUT / 'BOOKS_SELECTED_SOURCES.json')))
