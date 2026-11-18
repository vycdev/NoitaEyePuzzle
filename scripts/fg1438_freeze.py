"""Audit public source aliases and freeze the fresh synthetic 3/8 panel."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

import fg1412_sources as generation
from fg1438_prepare import (
    BULK, INTERNAL, LAUNCH_COMMIT, OLD, PACKETS, PREFIXES, RECEIPTS,
    ROOT, TOTAL, adapt_generator, awake, checkpoint, free_disk, load, model, packet_for,
    pin, prior, relative_pin, require, setup_tree, stage_start, utc, verify_pin, write,
)
from lb1394_common import prefix_graph

NAME = RECEIPTS.name
CHOICE = RECEIPTS / 'FRESH_CHOICE.json'
TREE = BULK / 'launch_tree'
BOOKS = (
    (78976, 'The show girl', 'Max Pemberton', 1909, ('Show girl',), ('Pemberton, Max',)),
    (79291, 'The mysterious locket', 'Ruth Lynn', 1909,
     ('Mysterious locket', 'Ermyn', 'The child of St. Elvis'), ('Lynn, Ruth',)),
    (77355, 'Kotiliedeltä', 'Pekka Komonen', 1890,
     ('Koti liedeltä',), ('Komonen, Pekka',)),
    (79308, 'Kangastusta', 'Kyllikki Malisto', 1925,
     ('Kangastusta: Aamu, Päivä, Ilta, Yö',), ('Malisto, Kyllikki', 'Kyllikki Malin', 'Malin, Kyllikki')),
)
WATCH = ROOT / 'results/longjob/generated/REQUEST.json'
ANSWER_DIR = BULK / 'answers'
SEAL = RECEIPTS / 'SEALED_INPUTS.json'
INVENTORY = generation.inventory
META = re.compile(r'(?:^|_)(?:SOURCE[S]?|BOOK[S]?|CORPUS|WORK[S]?|CHOICE|RESERVATION[S]?|TITLE|CATALOG(?:UE)?)(?:_|\.|\d)', re.I)


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, timeout=90)


def excluded(path):
    return any('1436' in part or '1437' in part or '1438' in part for part in path.parts)


def tracked_metadata():
    for name in git('ls-files', '-z', '--', 'results', 'data/reference_texts').decode().split('\0'):
        path = Path(name)
        if not name or excluded(path) or len(path.parts) != 3 or {'answers', 'generated'} & set(path.parts):
            continue
        if path.suffix == '.json' and (META.search(path.name) or
                                      ('gate' in path.parent.name and any(word in path.name
                                          for word in ('FREEZE', 'PROTOCOL', 'SEALED_INPUTS')))):
            yield ROOT / path


def alias_inventory():
    inherited, reserved, bases = generation.source_inventory()
    paths = list(tracked_metadata())
    records = list(inherited)
    metadata_pins = []
    for path in paths:
        require(not path.is_symlink(), f'Unexpected public metadata link: {path}')
        raw = path.read_bytes()
        metadata_pins.append(dict(path=str(path.relative_to(ROOT)), bytes=len(raw),
                                  sha256=hashlib.sha256(raw).hexdigest()))
        records.extend(INVENTORY.evidence_record(row) for row in INVENTORY.descriptors(json.loads(raw)))
    reserved |= {code for record in records for code in record['ids']}
    require({'PG:78045', 'PG:77959', 'PG:74503', 'PG:76529'} <= reserved,
            'The fg1412 quartet is missing from the audit')
    local = ['notes', 'scripts', 'data/reference_texts/README.md']
    args = ['rg', '-il', '-g', '*.{md,py,json,txt,tsv,cjs,js}', '-g', '!**/*143[678]*']
    raw_queries = []
    for pg, title, author, _, titles, authors in BOOKS:
        terms = [title, author, *titles, *authors]
        raw_queries.append(rf'(^|[^0-9a-f]){pg}([^0-9a-f]|$)')
        for term in {*terms, *map(INVENTORY.norm, terms)}:
            words = re.findall(r'[^\W_]+', term)
            raw_queries.append(r'\b' + r'[\W_]+'.join(map(re.escape, words)) + r'\b')
    query = '|'.join(sorted(set(raw_queries)))
    found = subprocess.run([*args, query, *local], cwd=ROOT, text=True,
                           capture_output=True, timeout=90)
    require(found.returncode in (0, 1), found.stderr)
    require(not found.stdout, f'Candidate alias in prior notes or scripts: {found.stdout}')
    write(BULK / 'SOURCE_METADATA_PINS.json', metadata_pins)
    return records, reserved, dict(inherited_record_count=len(inherited), inherited_pins=bases,
              metadata_files=len(paths), metadata_pinlist=pin(BULK / 'SOURCE_METADATA_PINS.json'),
              descriptor_count=len(records), excluded_source_ids=sorted(reserved),
              text_audit=dict(paths=local, query=query, matches=[]),
              git_head=git('rev-parse', 'HEAD').decode().strip(),
              pending_rows_checked=sum(not excluded(path) for path in (ROOT / 'notes/pending').glob('*_IDEAS_ROWS.md')))


def choose_sources():
    generation.BULK = BULK
    records, used_ids, audit = alias_inventory()
    books = []
    for case, book in zip(generation.CASES[:4], BOOKS, strict=True):
        pg = book[0]
        require(f'PG:{pg}' not in used_ids, f'Already reserved: PG:{pg}')
        current = generation.fetch_book(case, (*book, f'https://www.gutenberg.org/ebooks/{pg}'))
        item = INVENTORY.evidence_record(current)
        titles = INVENTORY.title_keys(item['titles'])
        authors = set(map(INVENTORY.norm, item['authors']))
        for old in records:
            require(not (item['ids'] & set(old['ids']) or item['hashes'] & set(old['hashes']) or
                         titles & INVENTORY.title_keys(old['titles']) or
                         authors & set(map(INVENTORY.norm, old['authors']))),
                    f'Prior edition or alias for {current["id"]}: {sorted(old["ids"])}')
        books.append(current)
        records.append(item)
    write(CHOICE, dict(books=books, alias_audit=audit, chosen_before_draws=True))
    return books


def freeze(books):
    old_generation = prior()
    previous_run = load(OLD / 'RUN_FREEZE.json')
    framing = dict(old_generation['framing'], known_fraction='3/8',
                   known_prefixes=list(PREFIXES), known_characters=sum(PREFIXES))
    require(sum(PREFIXES) == 385 and sum(framing['lengths']) == TOTAL, 'Prefix framing differs')
    run_freeze = dict(previous_run, known_fraction='3/8', known_prefixes=list(PREFIXES),
                      known_characters=385, panel='sealed fresh', workers=2)
    write(RECEIPTS / 'RUN_FREEZE.json', run_freeze)
    pins = load(RECEIPTS / 'STAGE0.json')['checks']
    write(RECEIPTS / 'GRADING_FREEZE.json', dict(
        grader=next(spec for spec in pins if spec['path'] == 'scripts/fg1412_grade.py'),
        framing_adapter=pin(ROOT / 'scripts/fg1438_runtime.py'),
        handoff_adapter=pin(ROOT / 'scripts/fg1438_handoff.py'),
        launch_adapter=pin(ROOT / 'scripts/fg1438_launch.py'),
        frozen_launch_commit=LAUNCH_COMMIT, cutoffs_seconds=run_freeze['cutoffs_seconds'],
        inclusive=True, rule=run_freeze['score'], verdict_at_seconds=14400,
        minimum_correct=1007, minimum_plants=3, exact_reencrypt_messages=9,
        null_required_r2='abstain', null_maximum_readable_certificates=0,
        both_legal_keys_replay_same_ciphertext=True, publish_output_and_replay_seals_before_answers=True))
    write(RECEIPTS / 'GENERATION_FREEZE.json', dict(
        choices=pin(RECEIPTS / 'FRESH_CHOICE.json'), solver=pin(RECEIPTS / 'RUN_FREEZE.json'),
        grading=pin(RECEIPTS / 'GRADING_FREEZE.json'), generator_adapter=pin(Path(__file__).resolve()),
        source_model_pins=old_generation['source_model_pins'],
        framing=framing, null_recipe=old_generation['null_recipe'], no_eye_input=True,
        cases=[dict(case=book['tag'], id=book['id'],
                    source_seed=1438003000000 + i, key_seed=11438003000000 + i, search_seed=1438004000 + i)
               for i, book in enumerate(books)],
        null_seed=1438005000, null_search_seed=1438004004, utc=utc()))


def generate():
    freeze_path = RECEIPTS / 'GENERATION_FREEZE.json'
    run_path = RECEIPTS / 'RUN_FREEZE.json'
    require(not TREE.exists() and not ANSWER_DIR.exists() and not SEAL.exists(), 'Fresh panel already generated')
    plan = load(freeze_path)
    for spec in [plan['choices'], plan['solver'], plan['grading'], plan['generator_adapter'],
                 *plan['source_model_pins']]:
        verify_pin(spec)
    books = load(RECEIPTS / 'FRESH_CHOICE.json')['books']
    plant_model = model()
    require(tuple(plant_model['readers'](29)) == tuple(plan['framing']['readers']),
            'Frozen reader roster differs')
    inputs, witnesses = [], {}
    for book, case in zip(books, plan['cases'], strict=True):
        require((book['tag'], book['id']) == (case['case'], case['id']), 'Source differs from reservation')
        body = ROOT / verify_pin(book['body'])['path']
        text, offsets = plant_model['source'](body.read_text(), case['source_seed'])
        key, row_rejections = plant_model['keygen'](case['key_seed'], 29)
        ct = plant_model['encrypt'](text, key, 29)
        packet = packet_for(text, ct, book['language'])
        require(plant_model['decrypt'](ct, key, 29) == text, 'Independent pull replay differs')
        require(all(a != b for row in ct for a, b in zip(row, row[1:])), 'Plant has adjacent repeat')
        prefix = [[-1 if ch is None else ch for ch in row] for row in packet['crib']]
        require(plant_model['prefix'](packet) == prefix_graph(ct, prefix), 'Prefix graph replay differs')
        witness = dict(key, plaintext=text, source_id=book['id'], draw_offsets=offsets, row_rejections=row_rejections)
        witnesses[book['tag']] = witness
        inputs.append((book['tag'], book['language'], packet, case['search_seed'], witness))
    null, attempts = generation.prior_generator.match_null(inputs[0][2], plan['null_seed'])
    inputs.append(('null_en0', 'en', null, plan['null_search_seed'], None))
    freeze_config = load(run_path)
    rows = setup_tree(TREE, 'sealed fresh', inputs, budget=freeze_config['seconds_per_case'],
                      cutoffs=freeze_config['cutoffs_seconds'])
    verify_pin(pin(run_path), TREE / INTERNAL / 'RUN_FREEZE.json')
    from lb1394_common import parse_packet
    generation.audit_null(parse_packet(TREE / PACKETS / 'en0.txt'),
                          parse_packet(TREE / PACKETS / 'null_en0.txt'), plan['null_seed'])
    ANSWER_DIR.mkdir(mode=0o700)
    for row in rows[:-1]:
        case = row['case']
        target = ANSWER_DIR / f'{case}.json'
        write(target, witnesses[case])
        target.chmod(0o600)
        row.update(answer=dict(pin(target), path=str(Path('answers') / target.name)),
                   source_id=witnesses[case]['source_id'], roundtrip_messages=9)
    rows[-1].update(matched_to='en0', null_replay_messages=9, suffix_shuffle_attempts=attempts)
    write(SEAL, dict(rows=rows, generation=pin(freeze_path), run_freeze=relative_pin(TREE / INTERNAL / run_path.name, TREE),
                     answers_sealed=True, decode_started=False, plant_pull_push_messages=36, null_shuffle_replay_messages=9))
    shutil.copyfile(SEAL, TREE / INTERNAL / SEAL.name)


def main():
    generation.own_environment(BULK)
    deadline = stage_start(2)
    require(load(RECEIPTS / 'STAGE1.json')['status'] == 'PASS', 'Practice plumbing must finish')
    adapt_generator()
    books = load(CHOICE)['books'] if CHOICE.exists() else choose_sources()
    for book in books:
        verify_pin(book['raw'])
        verify_pin(book['body'])
    freeze(books)
    generate()
    free_disk()
    verified = subprocess.run([sys.executable, '-B', 'scripts/fg1438_runtime.py', '--verify-only'],
                              cwd=TREE, env=dict(os.environ, LONGJOB_WORKERS='2'),
                              check=True, capture_output=True, text=True, timeout=min(50, deadline-awake()))
    require('Verified 5 packets' in verified.stdout and awake() < deadline, 'Fresh inputs did not verify')
    checkpoint('STAGE2', status='READY_TO_PUBLISH', inputs=pin(SEAL), intake_verification=verified.stdout.strip(),
               works=[book['id'] for book in books], plant_messages_replayed=36, null_messages_replayed=9,
               fresh_decodes=0)


if __name__ == '__main__':
    main()
