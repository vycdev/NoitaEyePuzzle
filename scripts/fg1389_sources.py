"""Audit public-work metadata only, then reserve sources for the synthetic gate."""
import hashlib
import re
import sys
import unicodedata
from html import unescape
from urllib.parse import unquote
from urllib.request import Request, urlopen

sys.dont_write_bytecode = True
from fg1389_run import G, R, ROOT, checkpoint, clock, event, pin, read, remaining, start_stage

ROOTS = [ROOT, ROOT.with_name(ROOT.name + '-lane2'), ROOT.with_name(ROOT.name + '-lane3')]
RESULTS = {
    'ln': 'lnsrepair_1350_20261117',
    'rw': 'rowgate_1351_20261117',
    'cs': 'confsel_1356_20261117',
    'b2': 'bank2_1358_20261117',
    'pf': 'portfolio_1360_20261117',
    'tg': 'tcgrade_1361_20261117',
    'bf': 'bank2fresh_1362_20261117',
    'gr': 'grade1362_1372_20261117',
    'hw': 'heavymove_1321_20261111',
    'tt': 'tctime_1298_20261111',
    'wr': 'widerefill_1377_20261117',
}
SOURCE_FILES = {
    'ln': ('SOURCE_AUDIT.json', 'FRESH_SOURCES.json'),
    'rw': ('SOURCES.json',),
    'cs': ('SOURCE_AUDIT.json', 'FRESH_SOURCES.json'),
    'b2': ('FRESH_SOURCE_SELECTION.json',),
    'hw': ('RESERVATIONS.json',),
    'tt': ('LONGJOB_RESERVATIONS.json',),
}
PG_LINK = re.compile(r'gutenberg\.org/(?:ebooks|files|etext|cache/epub)/(\d+)(?=\b)', re.I)
STEP = re.compile(r'_(13[567]\d|138[0-8])_')
IDENTIFIER = re.compile(r'^(?:PG:\d+|WS:(?:en|fi):.+|Runeberg:.+)$', re.I)
SHA256 = re.compile(r'^[0-9a-f]{64}$')
# Catalog edition and aliases, selected without viewing any puzzle text.
CANDIDATES = (
    ('en0', 79210, 'Miss Mole', 'E. H. Young', 'London: Jonathan Cape, 1930',
     ('Miss Mole : A novel',), ('Emily Hilda Young',)),
    ('en1', 79658, 'The Fourth Plague', 'Edgar Wallace', 'Garden City: Doubleday, Doran, 1930',
     ('Red Hand', 'The Red Hand', 'La cuarta plaga', 'Die vierte Plage'),
     ('Richard Horatio Edgar Wallace',)),
    ('fi0', 78759, 'Olli Suurpää', 'Eino Leino', 'Helsinki: Otava, 1908',
     ('Olli Suurpää : Romaani', 'Kootut teokset X'), ('Eino Armas Leopold Lönnbohm',)),
    ('fi1', 79167, 'Yösalo', 'Jalmari Hahl', 'Helsinki: Kust.Oy Kirja, 2008 (1929 text)',
     ('Yösalo : romaani',), ()),
)


def norm(value):
    clean = unicodedata.normalize('NFKD', unescape(unquote(value)).lower())
    return ' '.join(re.findall(r'[a-z0-9]+', clean.encode('ascii', 'ignore').decode()))


def normalized_body(body):
    clean = unicodedata.normalize('NFKD', body.lower()).encode('ascii', 'ignore').decode()
    return ' '.join(re.sub('[^a-z]+', ' ', clean).split())


def descriptors(document):
    if isinstance(document, list):
        for child in document:
            yield from descriptors(child)
    elif isinstance(document, dict):
        identity = document.get('id')
        if isinstance(identity, str) and IDENTIFIER.fullmatch(identity):
            yield document
        for key, child in document.items():
            if key not in {'answer', 'answers', 'answer_seal', 'plaintext', 'key', 'ciphertext', 'crib',
                           'raw', 'attempts', 'fetch_attempts', 'errors', 'failed'}:
                yield from descriptors(child)


def strings(value):
    if isinstance(value, str):
        return [value]
    if isinstance(value, (int, float)):
        return [str(value)]
    if isinstance(value, list):
        return [item for part in value for item in strings(part)]
    return []


def evidence_record(row):
    identity = row['id']
    titles = set(strings(row.get('title')) + strings(row.get('title_aliases')))
    if identity.startswith('WS:'):
        slug = identity.split(':', 2)[2]
        titles.update([unquote(slug).replace('_', ' '), unquote(slug.split('/')[-1]).replace('_', ' ')])
    links = set(sum((strings(row.get(k)) for k in
                    ('url', 'catalog_url', 'provider_links', 'links', 'edition_url')), []))
    provider_ids = set()
    for alias in strings(row.get('aliases')) + strings(row.get('PG_aliases')):
        if alias.isdecimal():
            provider_ids.add('PG:' + str(int(alias)))
        elif IDENTIFIER.fullmatch(alias):
            provider_ids.add(alias)
        elif alias.startswith('http'):
            links.add(alias)
        else:
            titles.add(alias)
    provider_ids.update('PG:' + value for link in links for value in PG_LINK.findall(link))
    hashes = set(sum((strings(row.get(k)) for k in
                     ('normalized_body_sha256', 'original_body_sha256', 'body_sha256')), []))
    for part in ('body', 'raw'):
        if isinstance(row.get(part), dict):
            hashes.update(strings(row[part].get('sha256')))
    return {
        'ids': {identity} | provider_ids,
        'titles': titles,
        'authors': set(strings(row.get('author')) + strings(row.get('authors')) + strings(row.get('author_aliases'))),
        'editions': set(strings(row.get('edition')) + strings(row.get('original_publication'))),
        'languages': set(strings(row.get('language'))),
        'links': links,
        'hashes': {h for h in hashes if SHA256.fullmatch(h)},
    }


def file_under(root, label, name):
    return root / 'results' / RESULTS[label] / name


def collect():
    source_paths = set()
    proofs = {}

    def load(root, label, name):
        path = file_under(root, label, name)
        proofs[str(path)] = pin(path)
        return read(path)

    for root in ROOTS:
        for directory in (root / 'results').iterdir():
            if not directory.is_dir() or not STEP.search(directory.name):
                continue
            for pattern in ('SOURCES*.json', 'FRESH_SOURCES*.json'):
                source_paths.update(path for path in directory.glob(pattern) if path.is_file())
        for label, names in SOURCE_FILES.items():
            for name in names:
                path = file_under(root, label, name)
                if path.is_file():
                    source_paths.add(path)

    prior_1356 = load(ROOT, 'cs', 'FRESH_SOURCES.json')['books']
    input_1356 = load(ROOT, 'cs', 'FRESH_INPUTS.json')['rows']
    input_1360 = load(ROOT, 'pf', 'FREEZE.json')['cases']
    pre_metadata_1356 = load(ROOT, 'cs', 'FRESH_GENERATION_FREEZE.json')
    assert {row['tag']: row['input']['sha256'] for row in input_1360} == {
        row['tag']: row['input']['sha256'] for row in input_1356
    }, '1360 packet lineage differs from 1356'
    work_1360 = {}
    for case in pre_metadata_1356['cases']:
        works = [row for row in prior_1356 if row['language'] == case['language']]
        work_1360[case['tag']] = works[case['book_index']]['id']
    assert len(set(work_1360.values())) == 4
    work_1360['fresh_null_en'] = work_1360[pre_metadata_1356['null_matched']]

    manifest_1361 = load(ROOT, 'tg', 'JOB_PLAN.json')['cases']
    metadata_1298 = load(ROOT, 'tt', 'JOB_PROTOCOL.json')['cases']
    work_1361 = {row['tag']: row['book'] for row in metadata_1298}
    assert set(work_1361) == {row['tag'] for row in manifest_1361}
    assert len(set(work_1361.values())) == 4

    metadata_1351 = load(ROOT, 'rw', 'SOURCES.json')['books']
    metadata_1358 = load(ROOT, 'b2', 'FRESH_HANDOFF.json')['cases']
    existing = {row['tag']: row['id'] for row in metadata_1351}
    work_1362 = {tag: existing[tag] for tag in ('EN_b', 'FI_b')}
    work_1362.update({row['tag']: row['source']['id'] for row in metadata_1358
                      if isinstance(row['source'], dict)})
    assert len(set(work_1362.values())) == 4
    work_1362['gate_null'] = existing['EN_a']
    lane2, lane3 = ROOTS[1:]
    rb_pins = lane2 / 'results/bankrebuild_1388_20261117/INPUT_PINS.json'
    proofs[str(rb_pins)] = pin(rb_pins)
    rebuild = read(rb_pins)['rows']
    assert {row['tag'] for row in rebuild} == set(work_1362)
    handoff = {row['tag']: row['input']['sha256'] for row in metadata_1358}
    assert all(row['copy']['sha256'] == handoff[row['tag']] for row in rebuild)
    check_1384 = lane3 / 'results/annealseed_1384_20261117/SCOPE.json'
    proofs[str(check_1384)] = pin(check_1384)
    assert any('hw1321' in entry for entry in read(check_1384)['read_only_task_inputs'])

    rows_w4 = load(ROOT, 'wr', 'SOURCE_ALIAS.json')['plants']
    work_w4 = {row['tag']: row['source_id'] for row in rows_w4}
    required = set(work_1360.values()) | set(work_1361.values()) | set(work_1362.values()) | set(work_w4.values())
    groups = []
    for path in sorted(source_paths):
        receipt = pin(path)
        data = read(path)
        assert pin(path) == receipt, f'Metadata changed during audit: {path}'
        proofs[str(path)] = receipt
        label = str(path.relative_to(path.parents[2])) if path.is_relative_to(ROOT) else str(path)
        for row in descriptors(data):
            current = evidence_record(row)
            current['evidence'] = {label}
            intersecting = [g for g in groups if g['ids'] & current['ids'] or
                            (g['hashes'] & current['hashes'] and g['titles'] and current['titles'])]
            for group in intersecting:
                groups.remove(group)
                for key in current:
                    current[key].update(group[key])
            groups.append(current)
    assert required <= set().union(*(group['ids'] for group in groups)), 'Missing source-work record'

    return dict(
        works=[{key: sorted(value) for key, value in row.items()}
               for row in sorted(groups, key=lambda row: sorted(row['ids'])[0]) if row['titles']],
        inventory_metadata=[proofs[path] for path in sorted(proofs)],
        cohort_lineage={
            '1350, 1351, 1356, 1358': 'Direct fresh-work declarations and inherited exclusion inventories',
            '1360 and 1372 portfolio continuation': work_1360,
            '1361 long-run grading': work_1361,
            '1362, 1372 BANK2, 1388 rebuild': work_1362,
            '1377 and 1379 W4': work_w4,
            '1384 W4 and EN/FI initializers': 'Saved 1321 and 1379 development plants, already in inventory',
            'Other reused development and toy work': 'Inherited 1350/1351/1356 audits include the 1346 lineage and source reservations. Generated numeric toys have no public source work.',
        },
        scope='Public-work and public-source packet metadata in lane 1, lane 2, and lane 3. Inherited source exclusions are carried conservatively.',
        opened_historical_answer_files=False,
    )


def fetch_edition(book, tag):
    assert remaining(1) > 35
    path = G / 'books' / f'{tag}_PG{book}.txt'
    if not path.exists():
        digits = '/'.join(str(book)[:-1])
        urls = (f'https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt',
                f'https://gutenberg.pglaf.org/{digits}/{book}/{book}-0.txt')
        for url in urls:
            try:
                clock('fetch_' + tag, launch=True)
                with urlopen(Request(url, headers={'User-Agent': 'Public prose puzzle research'}), timeout=20) as response:
                    raw = response.read(4_000_001)
                assert 1000 < len(raw) <= 4_000_000
                text = raw.decode('utf-8-sig')
                assert re.search(r'\*\*\*\s*START OF .*?\*\*\*', text, re.I)
                path.write_bytes(raw)
                event('FETCH', tag=tag, url=url, raw=pin(path))
                break
            except (OSError, UnicodeError, AssertionError) as exc:
                event('FETCH', tag=tag, url=url, error=str(exc))
    if not path.exists():
        raise RuntimeError(f'Public text unavailable via both allowed routes for PG:{book}')
    raw = path.read_text(encoding='utf-8-sig')
    bounds = [re.search(r'\*\*\*\s*' + mark + r' OF .*?\*\*\*', raw, re.I) for mark in ('START', 'END')]
    assert all(bounds) and bounds[0].end() < bounds[1].start()
    header, body = raw[:bounds[0].start()], raw[bounds[0].end():bounds[1].start()]
    body_path = G / 'books' / f'{tag}_body.txt'
    body_path.write_text(body)
    return header, bounds[0].group(), pin(path), pin(body_path), hashlib.sha256(normalized_body(body).encode()).hexdigest()


def title_keys(titles):
    result = set()
    for title in titles:
        clean = title.replace('$b', '').strip()
        result.add(norm(clean))
        result.add(norm(re.split(r'[/:;]|\s\([^)]+\)', clean, maxsplit=1)[0]))
    return {key for key in result if key}


def reserve(inventory):
    books = []
    for tag, pg, title, author, edition, aliases, author_aliases in CANDIDATES:
        header, marker, raw, body, normalized_hash = fetch_edition(pg, tag)
        language = 'English' if tag.startswith('en') else 'Finnish'
        # The rights-clean PGLAF source sometimes begins with only an ID marker.
        # In that case the catalog's verified attribution supplies the absent fields.
        marker_is_id = bool(re.fullmatch(r'\*\*\* START OF THE PROJECT GUTENBERG EBOOK ' + str(pg) + r' \*\*\*',
                                         marker, re.I))
        for field, valid in (
            ('Language', bool(re.search(r'^Language:[ \t]*' + language + r'[ \t]*$', header, re.M | re.I))),
            ('Title', bool(re.search(r'^Title:[ \t]*' + re.escape(title), header, re.M | re.I))),
            ('Author', any(norm(name) in norm(header) for name in (author,) + author_aliases)),
        ):
            present = bool(re.search('^' + field + ':', header, re.M | re.I))
            assert valid if present else marker_is_id or norm(title) in norm(marker), (tag, field)
        catalog_edition = re.search(r'^Original publication:[ \t]*(.+)$', header, re.M | re.I)
        if catalog_edition:
            actual = norm(catalog_edition.group(1))
            assert set(re.findall(r'\b\d{4}\b', actual)) & set(re.findall(r'\b\d{4}\b', edition)), (tag, 'edition year')
        selected = dict(tag=tag, id=f'PG:{pg}', title=title, title_aliases=list(aliases),
                        author=author, author_aliases=list(author_aliases), edition=edition,
                        edition_header=catalog_edition.group(1).strip() if catalog_edition else None,
                        metadata_basis='Official Project Gutenberg catalog and edition text ID marker'
                                       if marker_is_id else 'Official catalog and edition text header',
                        language=tag[:2], catalog_url=f'https://www.gutenberg.org/ebooks/{pg}',
                        PG_aliases=[pg], raw=raw, body=body, normalized_body_sha256=normalized_hash)
        record = evidence_record(selected)
        for old in inventory['works'] + [evidence_record(other) for other in books]:
            overlap = (record['ids'] & set(old['ids']) or record['hashes'] & set(old['hashes']) or
                       title_keys(record['titles']) & title_keys(old['titles']))
            if overlap:
                raise RuntimeError(f'Catalog, title, or edition digest reuse for {tag}: {sorted(overlap)}')
        books.append(selected)
    return books


def stage1():
    if (R / 'STAGE1_START.json').is_file():
        previous = read(R / 'STAGE1.json')
        assert previous['status'] != 'PASS' and remaining(1) > 0
        attempt = R / 'STAGE1_ATTEMPT01.json'
        assert not attempt.exists()
        (R / 'STAGE1.json').rename(attempt)
        event('CORRECTIONS', stage=1, reason='PGLAF edition strips attribution header. Match the '
              'numeric eBook marker to the verified Gutenberg catalog, as the 1358 source loader did.')
    else:
        start_stage(1)
    try:
        assert read(R / 'STAGE0.json')['status'] == 'PASS'
        inventory = collect()
        checkpoint('USED_WORKS', **inventory, excluded_work_groups=len(inventory['works']))
        books = reserve(inventory)
        assert remaining(1) > 0
        checkpoint('FRESH_CHOICE', books=books, null=dict(tag='null_en0', matched_to='en0',
                   source_id=books[0]['id'], recipe='Same-packet suffix shuffle, with prefixes and suffix multisets preserved'),
                   inventory=pin(R / 'USED_WORKS.json'), prior_work_groups_excluded=len(inventory['works']),
                   checks='Catalog ID, normalized main title and aliases, known authors and editions, raw/body/normalized digests',
                   chosen_without_drawing_messages=True)
        checkpoint('STAGE1', status='PASS', works=len(inventory['works']),
                   choice=pin(R / 'FRESH_CHOICE.json'), metadata_files=len(inventory['inventory_metadata']))
    except Exception as exc:
        checkpoint('STAGE1', status='BLOCKED_SOURCE_AUDIT', reason=str(exc))
        raise


if __name__ == '__main__':
    stage1()
