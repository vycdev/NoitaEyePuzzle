"""Reserve fresh public-domain works and replay the frozen 1398 plant protocol."""
import argparse
from collections import Counter
import hashlib
from pathlib import Path
import random
import re
import subprocess
from urllib.request import Request, urlopen

import fg1389_run as prior_generator
import fg1389_sources as inventory
from lb1394_common import evaluate_witness, parse_packet, prefix_graph
from fg1412_common import (
    BUDGET, BULK, CASES, INTAKE, LENGTHS, PREFIXES, PRIOR, READERS, RECEIPTS, ROOT,
    TOTAL, UPSTREAM, branch, committed, free_disk, load, own_environment, pin, require,
    stage_receipt, verify_pin, write,
)

BOOKS = (
    (78045, 'The happiness of Hazelbrook', "Charlotte Grace O'Brien", 1908,
     ('Hazelbrook', 'The happiness of Hazel Brook'), ("Charlotte O'Brien", 'O’Brien, Charlotte Grace'),
     'https://www.gutenberg.org/cache/epub/78045/pg78045-images.html'),
    (77959, 'The gold of Ophir', 'D. Howard Gwinn', 1898,
     ('Gold of Ophir',), ('David Howard Gwinn', 'Gwinn, D. Howard'), 'https://lccn.loc.gov/98002172'),
    (74503, 'Aunuksen helmi', 'Simo Eronen', 1919,
     ('Aunuksen helmi: Romaani',), ('Eronen, Simo',),
     'https://kansalliskirjasto.finna.fi/Record/helka.993311953506253'),
    (76529, 'Vitsa-Matti', 'Heikki Meriläinen', 1904,
     ('Vitsa Matti', 'Vitsa-Matti: Tosiperäinen kertomus'), ('Meriläinen, Heikki',),
     'https://www.gutenberg.org/cache/epub/76529/pg76529-images.html'),
)
HISTORICAL = ROOT / 'results/freshgate716_1389_20261117'
GUARD = ROOT / 'results/guard38_1404_20261118'


def fetch_book(tag, book):
    pg, title, author, year, titles, authors, bibliography = book
    case_dir = BULK / 'sources'
    case_dir.mkdir(exist_ok=True)
    raw_path, body_path = case_dir / f'pg{pg}.txt', case_dir / f'{tag}_body.txt'
    digits = '/'.join(str(pg)[:-1])
    urls = (f'https://www.gutenberg.org/cache/epub/{pg}/pg{pg}.txt',
            f'https://gutenberg.pglaf.org/{digits}/{pg}/{pg}-0.txt')
    errors = []
    for url in urls:
        free_disk()
        try:
            request = Request(url, headers={'User-Agent': 'Public prose puzzle research'})
            with urlopen(request, timeout=20) as response:
                raw = response.read(4_000_001)
            require(1000 < len(raw) <= 4_000_000, 'Unexpected edition length')
            text = raw.decode('utf-8-sig').replace('\r\n', '\n')
            bounds = [re.search(r'\*\*\*\s*' + marker + r' OF .*?\*\*\*', text, re.I)
                      for marker in ('START', 'END')]
            require(all(bounds) and bounds[0].end() < bounds[1].start(), 'Missing edition delimiters')
            start, end = bounds
            header, body = text[:start.start()], text[start.end():end.start()]
            marker = inventory.norm(start.group())
            require(marker.endswith(f'ebook {pg}') or inventory.norm(title) in marker,
                    'Edition marker differs from catalog')
            for field, expected in (
                ('Title', (title, *titles)), ('Author', (author, *authors)),
                ('Language', ('English' if tag.startswith('en') else 'Finnish',)),
                ('Original publication', (str(year),)),
            ):
                value = re.search(r'^' + field + r':[ \t]*(.+)$', header, re.M | re.I)
                require(not value or any(inventory.norm(item) in inventory.norm(value.group(1))
                                         for item in expected), f'{field} differs from catalog')
            raw_path.write_bytes(raw)
            body_path.write_text(body)
            return dict(tag=tag, id=f'PG:{pg}', title=title, author=author, year=year,
                        title_aliases=list(titles), author_aliases=list(authors), PG_aliases=[pg],
                        language=tag[:2], catalog_url=f'https://www.gutenberg.org/ebooks/{pg}',
                        catalog_rights='Public domain in the USA', bibliography=bibliography,
                        fetch_url=url, fetch_failures=errors, raw=pin(raw_path), body=pin(body_path),
                        normalized_body_sha256=hashlib.sha256(inventory.normalized_body(body).encode()).hexdigest())
        except (OSError, UnicodeError, ValueError) as exc:
            errors.append(dict(url=url, error=str(exc)))
    raise RuntimeError(f'PG:{pg} could not be fetched and validated: {errors}')


def query_aliases(books):
    query = []
    for pg, title, author, _, titles, authors, _ in books:
        query.append(rf'(^|[^0-9a-f]){pg}([^0-9a-f]|$)')
        for alias in (title, *titles, author, *authors):
            for spelling in (alias, inventory.norm(alias)):
                words = re.findall(r'[^\W_]+', spelling)
                query.append(r'\b' + r'[\W_]+'.join(map(re.escape, words)) + r'\b')
    regex = '|'.join(dict.fromkeys(query))
    areas = ['notes', 'scripts', 'data/reference_texts/README.md']
    result = subprocess.run(['rg', '-il', '-g', '*.md', '-g', '*.py', '-g', '*.json',
                             '-g', '!fg1412_*', regex, *areas], cwd=ROOT, text=True,
                            capture_output=True, timeout=90)
    require(result.returncode in (0, 1), result.stderr)
    require(not result.stdout, f'Candidate alias was already recorded: {result.stdout.strip()}')
    return dict(areas=areas, regex=regex, matches=[])


def source_inventory():
    prior_choice_path = PRIOR / 'FRESH_CHOICE.json'
    choice = load(prior_choice_path)
    for entry in choice['inventory_pins']:
        verify_pin(entry)
    inherited = load(HISTORICAL / 'USED_WORKS.json')['works']
    require(len(inherited) == choice['inherited_work_groups'] == 50, '1398 inventory group mismatch')
    explicit = [prior_choice_path, HISTORICAL / 'FRESH_CHOICE.json', GUARD / 'FRESH_SOURCES.json',
                GUARD / 'CALIBRATION_SOURCES.json', ROOT / 'results/confsel_1356_20261117/FRESH_SOURCES.json',
                ROOT / 'results/rung716_1346_20261117/PROTOCOL.json',
                ROOT / 'results/tctime_1298_20261111/PROTOCOL.json']
    added = [inventory.evidence_record(row) for path in explicit for row in inventory.descriptors(load(path))]
    named = set(choice['excluded_candidates']) | set(choice['long_job_works'].values()) | set(choice['portfolio_works'].values())
    excluded = named | {work for row in [*inherited, *added] for work in row['ids']}
    require(len(choice['books']) == 4 and len(load(GUARD / 'FRESH_SOURCES.json')['books']) == 4 and
            len(load(GUARD / 'CALIBRATION_SOURCES.json')['books']) == 4, 'Source inventory is incomplete')
    return [*inherited, *added], excluded, [pin(path) for path in explicit] + choice['inventory_pins']


def freeze_sources():
    stage_receipt('STAGE1_START')
    require(load(RECEIPTS / 'STAGE0.json')['status'] == 'PASS', 'Stage 0 pin check must pass')
    require(not (RECEIPTS / 'GENERATION_FREEZE.json').exists(), 'Preserve existing generation freeze')
    own_environment(BULK)
    old_works, excluded, inventory_pins = source_inventory()
    alias_audit = query_aliases(BOOKS)
    books = []
    for tag, candidate in zip(CASES[:4], BOOKS, strict=True):
        book = fetch_book(tag, candidate)
        candidate = inventory.evidence_record(book)
        require(not (candidate['ids'] & excluded), f'Prior catalog record for {tag}')
        for old in [*old_works, *(inventory.evidence_record(row) for row in books)]:
            require(not (candidate['hashes'] & set(old['hashes']) or
                         inventory.title_keys(candidate['titles']) & inventory.title_keys(old['titles']) or
                         {inventory.norm(name) for name in candidate['authors']} &
                         {inventory.norm(name) for name in old['authors']}), f'Prior work or author alias for {tag}')
        books.append(book)
    write(RECEIPTS / 'FRESH_CHOICE.json', dict(books=books, alias_audit=alias_audit,
          excluded_ids=sorted(excluded), inventory_pins=inventory_pins,
          pending_rows=[pin(path) for path in sorted((ROOT / 'notes/pending').glob('*_IDEAS_ROWS.md'))],
          metadata_revision=branch(['rev-parse', 'HEAD']).decode().strip(), chosen_before_draws=True))
    rule = load(UPSTREAM / 'PLAN.json')
    decoder = load(ROOT / verify_pin(rule['decoder_freeze'])['path'])
    historical = load(PRIOR / 'GENERATION_FREEZE.json')
    model_pins = historical['source_model_pins'] + [historical['prior_generator'],
                    pin(ROOT / 'scripts/fg1412_sources.py'), pin(ROOT / 'scripts/fg1389_sources.py')]
    for spec in model_pins:
        verify_pin(spec)
    write(RECEIPTS / 'GENERATION_FREEZE.json', dict(
        choices=pin(RECEIPTS / 'FRESH_CHOICE.json'), solver=pin(RECEIPTS / 'RUN_FREEZE.json'),
        source_model_pins=model_pins, framing=decoder['plant_protocol'],
        cases=[dict(case=book['tag'], id=book['id'], source_seed=1_412_003_000_000 + index,
                    key_seed=11_412_003_000_000 + index, search_seed=1_412_004_000 + index)
               for index, book in enumerate(books)],
        null_seed=1_412_005_000, null_search_seed=1_412_004_004,
        null_recipe=historical['null_recipe'], no_eye_input=True))
    stage_receipt('STAGE1_FROZEN', status='PASS', works=[book['id'] for book in books])


def serialize(path, nones_packet, seed):
    crib = [[-1 if x is None else x for x in row] for row in nones_packet['crib']]
    ct = nones_packet['ciphertext']
    states, edges, obs = prefix_graph(ct, crib)
    projection = dict(nones_packet, crib=crib)
    language = projection['language']
    moves = [tuple(range(29))] + [(-1,) * 29] * 26
    tokens = lambda values: ' '.join(map(str, values))
    lines = [tokens((29, 27, 4, BUDGET, 0, seed, 0)), tokens((-1,) * 29)]
    lines += [tokens(row) for row in moves]
    lines += [tokens((states, len(edges), len(obs))), *map(tokens, edges + obs), '0', '', str(len(ct))]
    lines += [tokens((len(cards), *cards, *known)) for cards, known in zip(ct, crib, strict=True)]
    assets = (INTAKE / 'assets').relative_to(ROOT)
    lines += [str(assets / f'lm_{language}.bin'), '0', '-', str(assets / f'S_{language}.bin'),
              '20000', '- 0 frequent']
    path.write_text('\n'.join(lines) + '\n')
    return parse_packet(path)


def audit_null(original, control, seed):
    rng = random.Random(seed)
    require(original['crib'] == control['crib'], 'Null crib differs')
    for parent, null, n in zip(original['ciphertext'], control['ciphertext'], PREFIXES, strict=True):
        suffix = parent[n:]
        perm = list(range(len(suffix)))
        for _ in range(100000):
            for i in range(len(perm) - 1, 0, -1):
                j = rng.randrange(i + 1)
                perm[i], perm[j] = perm[j], perm[i]
            shuffled = tuple(suffix[i] for i in perm)
            if shuffled != suffix and shuffled[0] != parent[n-1] and all(a != b for a, b in zip(shuffled, shuffled[1:])):
                break
        else:
            raise ValueError('Null shuffle replay exhausted')
        require(null == parent[:n] + shuffled and Counter(null[n:]) == Counter(suffix),
                'Null ciphertext failed independent permutation replay')


def generate(replay_dir=None):
    freeze_path = RECEIPTS / 'GENERATION_FREEZE.json'
    committed(freeze_path)
    freeze = load(freeze_path)
    for spec in [freeze['choices'], freeze['solver'], *freeze['source_model_pins']]:
        verify_pin(spec)
    books = load(RECEIPTS / 'FRESH_CHOICE.json')['books']
    protocol = freeze['framing']
    model = prior_generator.model_source(protocol)
    require(tuple(model['readers'](29)) == READERS == tuple(protocol['readers']) and
            tuple(protocol['lengths']) == LENGTHS and tuple(protocol['known_prefixes']) == PREFIXES and
            sum(PREFIXES) == 449, '1398 framing mismatch')
    packet_dir = (INTAKE if replay_dir is None else replay_dir) / 'packets'
    answers = (BULK if replay_dir is None else replay_dir) / 'answers'
    packet_dir.mkdir(parents=True)
    answers.mkdir(mode=0o700)
    manifest_rows = []
    for entry, book in zip(freeze['cases'], books, strict=True):
        free_disk()
        case = entry['case']
        require(entry['id'] == book['id'] and case == book['tag'], 'Source reservation mismatch')
        body = ROOT / verify_pin(book['body'])['path']
        text, offsets = model['source'](body.read_text(), entry['source_seed'])
        key, tries = model['keygen'](entry['key_seed'], 29)
        ciphertext = model['encrypt'](text, key, 29)
        packet = dict(ciphertext=ciphertext, language=book['language'], readers=list(READERS),
                      crib=[row[:n] + [None] * (len(row)-n) for row, n in zip(text, PREFIXES, strict=True)])
        if case == 'en0':
            null, attempts = prior_generator.match_null(packet, freeze['null_seed'])
        filename = packet_dir / f'{case}.txt'
        packed = serialize(filename, packet, entry['search_seed'])
        states, edges, obs = model['prefix'](packet)
        require((states, edges, obs) == prefix_graph(packed['ciphertext'], packed['crib']), '1398 prefix graph differs')
        require(all(a != b for row in ciphertext for a, b in zip(row, row[1:])), 'Adjacent repeated card')
        witness = dict(key, plaintext=text, source_id=book['id'], draw_offsets=offsets, row_rejections=tries)
        require(len(evaluate_witness(witness, packed)) == TOTAL and model['decrypt'](ciphertext, key, 29) == text,
                f'{case} independent pull and push replay failed')
        answer = answers / f'{case}.json'
        write(answer, witness)
        answer.chmod(0o600)
        manifest_rows.append(dict(case=case, language=book['language'], source_id=book['id'], input=pin(filename),
                                  answer=pin(answer), known=449, roundtrip_messages=9))
    null_file = packet_dir / 'null_en0.txt'
    audit_null(parse_packet(packet_dir / 'en0.txt'), serialize(null_file, null, freeze['null_search_seed']),
               freeze['null_seed'])
    manifest_rows.append(dict(case='null_en0', language='en', input=pin(null_file), matched_to='en0',
                              null_replay_messages=9, suffix_shuffle_attempts=attempts))
    if replay_dir is not None:
        sealed = load(RECEIPTS / 'SEALED_INPUTS.json')
        for reference, regenerated in zip(sealed['rows'], manifest_rows, strict=True):
            require(reference['case'] == regenerated['case'], 'Regenerated packet order changed')
            for field in ('input', 'answer') if 'answer' in reference else ('input',):
                verify_pin(reference[field], ROOT / regenerated[field]['path'])
        return
    require(not (RECEIPTS / 'SEALED_INPUTS.json').exists(), 'Preserve existing input seal')
    write(RECEIPTS / 'SEALED_INPUTS.json', dict(rows=manifest_rows, generation=pin(freeze_path),
          run_freeze=freeze['solver'], answers_sealed=True, decode_started=False,
          plant_pull_push_messages=36, null_shuffle_replay_messages=9, packet_replay_messages=45))
    stage_receipt('STAGE1', status='PASS', inputs=pin(RECEIPTS / 'SEALED_INPUTS.json'),
                  plants=4, nulls=1, independent_pull_push_messages=36, independent_null_replay_messages=9)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['freeze', 'generate', 'reproduce'])
    parser.add_argument('--replay-dir', type=Path)
    args = parser.parse_args()
    if args.command == 'reproduce':
        require(args.replay_dir is not None and args.replay_dir.resolve().is_relative_to(BULK) and
                not args.replay_dir.exists(), 'Supply a fresh replay directory under the task generated tree')
        generate(args.replay_dir.resolve())
    else:
        try:
            freeze_sources() if args.command == 'freeze' else generate()
        except Exception as exc:
            stage_receipt('STAGE1', status='FAIL', phase=args.command, reason=str(exc))
            raise
