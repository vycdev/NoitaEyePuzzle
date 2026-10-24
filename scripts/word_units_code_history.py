"""Owner-authorized word-unit source screen and bounded public Git-history audit.

Only the exact source inventory, declared public-derived messages and six public
repositories in SCOPE.json are inputs. Generated text/clones stay ignored.
Python 3.12 standard library, Git. Every phase and Git child has a timeout.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import itertools
import json
import os
from pathlib import Path
import re
import sqlite3
import struct
import subprocess
import sys
import threading
import time
import unicodedata
import io

import divergence_text_hunt as old

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/word_units_code_history_20261024'
GEN = OUT / 'generated'
FROZEN_SCOPE = OUT / 'SCOPE.json'
OLD = ROOT / 'results/divergence_text_hunt_20261023'
NAMES = old.NAMES
WORD = re.compile(r'[A-ZÅÄÖ]+|[^\s]', re.UNICODE)
STOP = 0.0
DEADLINE = datetime.fromisoformat('2026-10-24T13:18:33+00:00')


def now():
    return datetime.now(timezone.utc).isoformat()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(name, value):
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2) + '\n', encoding='utf8')


def guard():
    if time.monotonic() > STOP or datetime.now(timezone.utc) >= DEADLINE:
        raise TimeoutError('Phase timeout or owner hard deadline')


def tokens(text):
    text = unicodedata.normalize('NFC', unicodedata.normalize('NFC', text).upper())
    return text, [m[0] for m in WORD.finditer(text)]


def eqmask(a, b):
    return tuple(x == y for x, y in zip(a, b))


def compatible(a, b, mask):
    return len(a) >= len(mask) and len(b) >= len(mask) and all((x == y) == z for x, y, z in zip(a, b, mask))


def lcp(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


def target():
    raw = (ROOT / 'data/derived/messages.json').read_bytes()
    rows = json.loads(raw)['messages']
    values = {n: rows[n]['values'][1:] for n in NAMES}
    return values, {n: len(v) for n, v in values.items()}, sha(raw)


def records(source, text):
    # Remove the old two-word/20-character heuristic, retaining extraction only.
    previous = old.human
    old.human = lambda value: bool(value.strip())
    try:
        rows, _, _ = old.records_from_text(source, text)
    finally:
        old.human = previous
    if Path(source['path']).suffix.lower() == '.xml':
        for i, match in enumerate(re.finditer(r'>([^<>]+)<|<!--(.*?)-->', text, re.S)):
            value = match[1] if match[1] is not None else match[2]
            rows.append({k: source[k] for k in ('version', 'path')} | {
                'location': f'lexical_xml_text_comment:{i}', 'language': 'unlabelled',
                'kind': 'xml_text_comment', 'text': old.clean_escapes(value)})
    return rows


def controls():
    checks = 0
    for text, expected in [
        ('äiti, YÖ! A-B 57', ['ÄITI', ',', 'YÖ', '!', 'A', '-', 'B', '5', '7']),
        ('a\u030a\tö\n"word"', ['Å', 'Ö', '"', 'WORD', '"']),
        ("can't", ['CAN', "'", 'T']), ('straße 中文', ['STRASSE', '中', '文']),
    ]:
        assert tokens(text)[1] == expected
        checks += 1
    # Independent exhaustive oracle for every binary mask/three-symbol pair.
    alphabet = range(3)
    for a in itertools.product(alphabet, repeat=3):
        for b in itertools.product(alphabet, repeat=3):
            for m in itertools.product((False, True), repeat=3):
                assert compatible(a, b, m) == (tuple(a[i] == b[i] for i in range(3)) == m)
                checks += 1
    # A public nine-record plant reproduces all masks exactly, then a one-token
    # mutation must fail. This is implementation validation, no recovery gate.
    values, lengths, _ = target()
    plant = {n: ['TOKEN' + str(x) for x in v] for n, v in values.items()}
    pair_checks = 0
    for a, b in itertools.combinations(NAMES, 2):
        mask = eqmask(values[a], values[b])
        assert compatible(plant[a], plant[b], mask)
        assert lcp(plant[a], plant[b]) == lcp(values[a], values[b])
        pair_checks += 1
    damaged = plant['west1'].copy()
    damaged[28] = 'DAMAGED'
    assert not compatible(plant['east1'], damaged, eqmask(values['east1'], values['west1']))
    assert max(lengths.values()) == 136
    dump('CONTROLS.json', {'created_utc': now(), 'tokenizer_and_tiny_oracle_checks': checks,
                           'complete_planted_pair_and_tree_checks': pair_checks,
                           'single_token_damage_rejected': True, 'gate_credit': 0})
    print(json.dumps({'controls': checks, 'complete_pairs': pair_checks}), flush=True)


def word_search():
    values, lengths, target_hash = target()
    minimum, maximum = min(lengths.values()), max(lengths.values())
    extraction = json.loads((OLD / 'EXTRACTION.json').read_text())
    inventory = OLD / 'generated/SOURCE_FILES.jsonl'
    assert sha(inventory.read_bytes()) == extraction['full_inventory']['sha256']
    GEN.mkdir(parents=True, exist_ok=True)
    database = GEN / 'word_index.sqlite'
    if database.exists():
        raise RuntimeError('Refusing to overwrite a historical phase database')
    db = sqlite3.connect(database)
    db.execute('create table starts (prefix blob, root blob, record integer, off integer, remain integer)')
    source_manifest, documents, aliases = [], [], defaultdict(list)
    seen = {}
    stats = Counter()
    vocab = {}
    record_file = (GEN / 'WORD_RECORDS.jsonl').open('w', encoding='utf8')
    batch = []
    for line in inventory.open(encoding='utf8'):
        guard()
        source = json.loads(line)
        path = OLD / 'generated/extracted' / source['version'] / source['path']
        assert path.resolve().is_relative_to((OLD / 'generated/extracted').resolve())
        raw = path.read_bytes()
        assert len(raw) == source['bytes'] and sha(raw) == source['sha256'], str(path)
        source_manifest.append({k: source[k] for k in ('version', 'path', 'bytes', 'sha256', 'encoding')})
        stats['verified_source_files'] += 1
        for row in records(source, raw.decode(source['encoding'])):
            stats['semantic_records_before_dedup'] += 1
            text, units = tokens(row.pop('text'))
            if len(units) < minimum:
                continue
            stats['long_records_before_dedup'] += 1
            key = tuple(units)
            if key in seen:
                aliases[seen[key]].append(row)
                continue
            ordinal = len(documents)
            seen[key] = ordinal
            ids = []
            for unit in units:
                if unit not in vocab:
                    vocab[unit] = len(vocab)
                ids.append(vocab[unit])
            documents.append({'tokens': ids, 'source': row, 'text': text})
            record_file.write(json.dumps({'id': ordinal, 'source': row, 'text': text, 'tokens': units}, ensure_ascii=True) + '\n')
            stats['unique_long_records'] += 1
            stats['unique_long_record_tokens'] += len(ids)
            for off in range(len(ids) - minimum + 1):
                # Fixed-width IDs make the exact 24-token prefix a lossless key.
                prefix = struct.pack('<24I', *ids[off:off + 24])
                root = struct.pack('<2I', *ids[off:off + 2])
                batch.append((prefix, root, ordinal, off, len(ids) - off))
                stats['candidate_token_starts'] += 1
                if len(batch) >= 10000:
                    guard()
                    db.executemany('insert into starts values (?,?,?,?,?)', batch)
                    batch.clear()
        if stats['verified_source_files'] % 1000 == 0:
            print(json.dumps({'phase': 'index', **stats}), flush=True)
    db.executemany('insert into starts values (?,?,?,?,?)', batch)
    db.execute('create index prefixes on starts(prefix)')
    db.execute('create index roots on starts(root)')
    db.commit()
    record_file.close()
    # The large source-token tuples have served deduplication; free them.
    seen.clear()
    full_manifest = GEN / 'VERIFIED_SOURCE_FILES.json'
    full_manifest.write_text(json.dumps(source_manifest, ensure_ascii=True), encoding='utf8')
    dump('SOURCE_MANIFEST.json', {'created_utc': now(), 'inventory_sha256': sha(inventory.read_bytes()),
                                 'verified_files': len(source_manifest), 'full_manifest': {
                                     'path': full_manifest.relative_to(ROOT).as_posix(),
                                     'bytes': full_manifest.stat().st_size, 'sha256': sha(full_manifest.read_bytes())}})
    (GEN / 'ALIASES.json').write_text(json.dumps(aliases, ensure_ascii=True), encoding='utf8')
    wordlist = [None] * len(vocab)
    for word, ordinal in vocab.items():
        wordlist[ordinal] = word
    masks = {(a, b): eqmask(values[a], values[b]) for a, b in itertools.permutations(NAMES, 2)}
    def seq(item):
        rec, off, remain = item
        return documents[rec]['tokens'][off:off + maximum]
    def describe(item, role):
        rec, off, remain = item
        ids = documents[rec]['tokens'][off:off + lengths[role]]
        return {'role': role, 'source': documents[rec]['source'], 'record_id': rec,
                'token_offset': off, 'units': len(ids), 'remaining_source_tokens': remain,
                'distinct_tokens': len(set(ids)), 'tokens': [wordlist[i] for i in ids]}
    pair_out = (GEN / 'E1W1_PAIRS.jsonl').open('w', encoding='utf8')
    triple_out = (GEN / 'E1W1E2_CANDIDATES.jsonl').open('w', encoding='utf8')
    full_out = (GEN / 'ALL_NINE.jsonl').open('w', encoding='utf8')
    summaries = []
    group_cursor = db.execute('select prefix,count(*) from starts group by prefix having count(*)>1')
    for prefix, count in group_cursor:
        guard()
        items = list(db.execute('select record,off,remain from starts where prefix=?', (prefix,)))
        stats['shared_24_prefix_groups'] += 1
        # Group equal compared continuations once; retain occurrence aliases in DB.
        unique = {}
        for item in items:
            unique.setdefault(tuple(seq(item)), item)
        items = list(unique.values())
        by_next = defaultdict(list)
        for item in items:
            by_next[seq(item)[24]].append(item)
        for ka, kb in itertools.permutations(by_next, 2):
            for a, b in itertools.product(by_next[ka], by_next[kb]):
                if a[2] < lengths['east1'] or b[2] < lengths['west1']:
                    continue
                stats['oriented_E1W1_comparisons'] += 1
                sa, sb = seq(a), seq(b)
                if not compatible(sa, sb, masks['east1', 'west1']):
                    continue
                stats['E1W1_full_mask_pairs'] += 1
                pair_out.write(json.dumps([describe(a, 'east1'), describe(b, 'west1')], ensure_ascii=True) + '\n')
                for c in items:
                    if c[2] < lengths['east2']:
                        continue
                    sc = seq(c)
                    stats['E2_extensions_tested'] += 1
                    if not (compatible(sa, sc, masks['east1', 'east2']) and compatible(sb, sc, masks['west1', 'east2'])):
                        continue
                    stats['E1W1E2_full_mask_candidates'] += 1
                    triple = [describe(a, 'east1'), describe(b, 'west1'), describe(c, 'east2')]
                    triple_out.write(json.dumps(triple, ensure_ascii=True) + '\n')
                    summaries.append({'candidate': stats['E1W1E2_full_mask_candidates'],
                                      'records': [{k: v for k, v in r.items() if k != 'tokens'} for r in triple]})
                    # Every remaining role must share the same first two units.
                    root = prefix[:8]
                    pool = list(db.execute('select record,off,remain from starts where root=?', (root,)))
                    assigned = {'east1': a, 'west1': b, 'east2': c}
                    def complete(todo):
                        guard()
                        if not todo:
                            stats['all_nine_complete_mask_assignments'] += 1
                            union = set().union(*(seq(item)[:lengths[n]] for n, item in assigned.items()))
                            per_state = max(len({seq(item)[t] for n, item in assigned.items() if t < lengths[n]}) for t in range(maximum))
                            assert per_state <= 83
                            full_out.write(json.dumps({'messages': [describe(assigned[n], n) for n in NAMES],
                                                       'global_distinct_tokens': len(union), 'max_common_position_tokens': per_state,
                                                       'fits_single_83_token_bank': len(union) <= 83}, ensure_ascii=True) + '\n')
                            return
                        role = todo[0]
                        for item in pool:
                            if item[2] < lengths[role]:
                                continue
                            ss = seq(item)
                            if all(compatible(ss, seq(v), masks[role, n]) for n, v in assigned.items()):
                                assigned[role] = item
                                complete(todo[1:])
                                del assigned[role]
                    complete(['east4', 'east5', 'west4', 'west2', 'east3', 'west3'])
    for handle in (pair_out, triple_out, full_out):
        handle.close()
    db.close()
    dump('WORD_SEARCH.json', {'created_utc': now(), 'status': 'complete', 'target_sha256': target_hash,
                            'lengths': lengths, 'stats': dict(stats), 'stage3_candidates': summaries,
                            'capacity_note': 'Per-position domains and a global single-bank bound are separate; no encoder inferred.',
                            'limits': 'Common injective position maps, one token per symbol, retained c1 header; literal semantic records and contiguous excerpts only. No stateful word-command inference, arbitrary dictionary assignment, runtime concatenation or new corpus.'})
    print(json.dumps({'phase': 'word_complete', **stats}), flush=True)


def git(args, directory=None, timeout=90, data=None):
    guard()
    env = os.environ.copy()
    env['GIT_TERMINAL_PROMPT'] = '0'
    env['GCM_INTERACTIVE'] = 'Never'
    command = ['git', '-c', 'credential.helper=', '-c', 'credential.interactive=never',
               '-c', 'core.askPass=']
    if directory:
        command += ['--git-dir=' + str(directory)]
    result = subprocess.run(command + list(args), input=data, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, env=env, timeout=min(timeout, max(1, STOP-time.monotonic())))
    if result.returncode:
        raise RuntimeError(f'Git failed ({result.returncode}): {args[0]}: ' + result.stderr.decode('utf8', 'replace')[-1000:])
    return result.stdout


def word_verify():
    """Independent full-mask join: key on ALL equal sites, not the 24 prefix."""
    values, lengths, _ = target()
    equal = [i for i in range(98) if values['east1'][i] == values['west1'][i]]
    different = [i for i in range(98) if values['east1'][i] != values['west1'][i]]
    docs, vocabulary = [], {}
    dbpath = GEN / 'independent_word_index.sqlite'
    if dbpath.exists():
        raise RuntimeError('Refusing to overwrite an independent verification')
    db = sqlite3.connect(dbpath)
    db.execute('create table signatures (sig blob, doc integer, off integer, remain integer)')
    batch, starts = [], 0
    for line in (GEN / 'WORD_RECORDS.jsonl').open(encoding='utf8'):
        guard()
        row = json.loads(line)
        units = [vocabulary.setdefault(word, len(vocabulary)) for word in row['tokens']]
        record = len(docs)
        docs.append(units)
        for off in range(len(units) - 98 + 1):
            key = struct.pack('<' + str(len(equal)) + 'I', *(units[off + i] for i in equal))
            batch.append((key, record, off, len(units)-off))
            starts += 1
            if len(batch) == 10000:
                guard()
                db.executemany('insert into signatures values (?,?,?,?)', batch)
                batch.clear()
    db.executemany('insert into signatures values (?,?,?,?)', batch)
    db.execute('create index exact_equal_signature on signatures(sig)')
    db.commit()
    groups, comparisons, matches = 0, 0, []
    for signature, count in db.execute('select sig,count(*) from signatures group by sig having count(*)>1'):
        guard()
        items = list(db.execute('select doc,off,remain from signatures where sig=?', (signature,)))
        unique = {}
        for item in items:
            rec, off, remain = item
            key = tuple(docs[rec][off:off+98])
            if key not in unique or remain > unique[key][2]:
                unique[key] = item
        groups += 1
        for a, b in itertools.permutations(unique.values(), 2):
            if b[2] < lengths['west1']:
                continue
            comparisons += 1
            if all(docs[a[0]][a[1]+i] != docs[b[0]][b[1]+i] for i in different):
                matches.append([a, b])
    # Direct positive/negative oracle at the independent selection boundary.
    pa, pb = values['east1'], values['west1']
    assert tuple(pa[i] for i in equal) == tuple(pb[i] for i in equal)
    assert all(pa[i] != pb[i] for i in different)
    bad = pb.copy()
    bad[different[0]] = pa[different[0]]
    assert not all(pa[i] != bad[i] for i in different)
    db.close()
    primary = json.loads((OUT / 'WORD_SEARCH.json').read_text())
    assert len(matches) == primary['stats'].get('E1W1_full_mask_pairs', 0)
    dump('WORD_INDEPENDENT_CHECK.json', {'created_utc': now(), 'status': 'complete',
         'algorithm': 'Lossless full-equal-site signature join, then every required unequal site; independent of prefix grouping/compatible().',
         'equal_sites': equal, 'different_sites': different, 'candidate_starts': starts,
         'duplicate_signature_groups': groups, 'oriented_unequal_site_tests': comparisons,
         'full_mask_pairs': len(matches), 'agrees_with_primary': True,
         'public_positive_and_single_damage_controls': 2, 'source_vocabulary_tokens': len(vocabulary)})
    print(json.dumps({'phase': 'independent_word_check', 'starts': starts, 'full_mask_pairs': len(matches)}), flush=True)


def history_clone():
    scope = json.loads(FROZEN_SCOPE.read_text())
    requests = []
    GEN.mkdir(parents=True, exist_ok=True)
    for repo in scope['part2_repositories']:
        guard()
        path = GEN / 'git' / (repo.replace('/', '__') + '.git')
        if path.exists():
            raise RuntimeError('Refusing to overwrite an earlier clone: ' + str(path))
        path.parent.mkdir(parents=True, exist_ok=True)
        row = {'repo': repo, 'url': 'https://github.com/' + repo + '.git', 'started_utc': now(), 'timeout_seconds': 240}
        requests.append(row)
        dump('NETWORK_REQUESTS.json', {'cap': scope['part2_request_cap'], 'requests': requests,
                                     'accounting': scope['part2_request_accounting']})
        try:
            output = git(['clone', '--mirror', row['url'], str(path)], timeout=240)
            row['status'] = 'complete'
            row['head'] = git(['rev-parse', 'HEAD'], path).decode().strip()
            row['shallow'] = git(['rev-parse', '--is-shallow-repository'], path).decode().strip()
            assert row['shallow'] == 'false'
            row['refs'] = git(['for-each-ref', '--format=%(refname) %(objectname)'], path).decode().splitlines()
            row['fsck'] = git(['fsck', '--full', '--no-reflogs'], path, timeout=120).decode().strip()
        except (RuntimeError, subprocess.TimeoutExpired) as error:
            row['status'] = 'failed'
            row['error'] = str(error)
        row['finished_utc'] = now()
        dump('NETWORK_REQUESTS.json', {'cap': scope['part2_request_cap'], 'requests': requests,
                                     'accounting': scope['part2_request_accounting']})
        print(json.dumps({k: v for k, v in row.items() if k != 'refs'}), flush=True)


TEXT_EXT = {'.c', '.cc', '.cpp', '.cxx', '.h', '.hpp', '.inl', '.py', '.lua', '.js', '.ts',
            '.java', '.cs', '.php', '.rb', '.sh', '.ps1', '.bat', '.xml', '.json', '.yaml',
            '.yml', '.ini', '.cfg', '.txt', '.md', '.rst', '.html', '.htm', '.csv', '.glsl',
            '.vert', '.frag', '.dat', '.vcproj', '.vcxproj', '.cmake', '.sln'}
SIGNALS = {
    'eye_glyph': re.compile(r'\b(?:eyes?|glyphs?|runes?|noita)\b', re.I),
    'base_radix': re.compile(r'\b(?:base|radix)[ _-]?(?:5|7|83)\b|(?:%|/=|\*\s*=)\s*(?:5|7)\b'),
    'alphabet_encoding': re.compile(r'\b(?:alphabet|cipher|encrypt|decrypt|encode|decode|serializ\w*|pack\w*|export\w*)\b', re.I),
    'number_83': re.compile(r'(?<![A-Za-z0-9_])83(?![A-Za-z0-9_])'),
    'direction': re.compile(r'\b(?:north|south|east|west|direction|directions|up|down|left|right)\b', re.I),
    'wide_constants': re.compile(r'0x[0-9a-fA-F]{12,16}\b|\b\d{16,20}(?:ull|llu|ui64|UL|LL)?\b'),
}


def history_scan():
    network = json.loads((OUT / 'NETWORK_REQUESTS.json').read_text())
    survey = {row['repo']: row['head'] for row in json.loads((ROOT / 'results/purho_card_magic_20261023/REPOSITORY_SURVEY.json').read_text())}
    cutoff = datetime.fromisoformat('2020-10-01T00:00:00+00:00')
    summary, hits = [], []
    for request in network['requests']:
        guard()
        if request['status'] != 'complete':
            summary.append({'repo': request['repo'], 'status': 'incomplete_clone'})
            continue
        repo = request['repo']
        directory = GEN / 'git' / (repo.replace('/', '__') + '.git')
        dest = GEN / 'history' / repo.split('/')[1]
        dest.mkdir(parents=True, exist_ok=True)
        metadata = git(['log', '--all', '--format=%H%x00%P%x00%aI%x00%cI%x00%an%x00%s'], directory)
        (dest / 'COMMITS.txt').write_bytes(metadata)
        commits = []
        all_commits = []
        for line in metadata.decode('utf8', 'replace').splitlines():
            fields = line.split('\0', 5)
            row = dict(zip(['commit', 'parents', 'author_date', 'committer_date', 'author', 'subject'], fields))
            all_commits.append(row)
            if datetime.fromisoformat(row['committer_date']) < cutoff:
                commits.append(row)
        # All snapshots, rather than only tip paths, preserve renamed/deleted files.
        versions = defaultdict(set)
        first = {}
        for ordinal, commit in enumerate(commits):
            guard()
            tree = git(['ls-tree', '-r', '-z', commit['commit']], directory)
            for entry in tree.split(b'\0'):
                if not entry:
                    continue
                meta, rawpath = entry.split(b'\t', 1)
                mode, kind, oid = meta.decode().split()
                if kind != 'blob':
                    continue
                path = rawpath.decode('utf8', 'replace')
                versions[oid].add(path)
                first.setdefault(oid, commit['commit'])
            if ordinal and ordinal % 100 == 0:
                print(json.dumps({'phase': 'history_trees', 'repo': repo, 'commits': ordinal}), flush=True)
        changes = git(['log', '--all', '--full-history', '--format=COMMIT %H %cI %s',
                       '--name-status', '--find-renames=50%', '--find-copies=50%'], directory, timeout=120)
        (dest / 'PATH_HISTORY.txt').write_bytes(changes)
        # A single offline batch reads each historical blob once. No lazy fetching.
        ids = sorted(versions)
        batch = git(['cat-file', '--batch'], directory, timeout=180,
                    data=('\n'.join(ids) + '\n').encode()) if ids else b''
        stream = io.BytesIO(batch)
        manifest = []
        scanned = Counter()
        hitfile = (dest / 'SIGNAL_HITS.jsonl').open('w', encoding='utf8')
        for oid in ids:
            guard()
            header = stream.readline().decode().split()
            assert header[:2] == [oid, 'blob']
            size = int(header[2])
            raw = stream.read(size)
            assert stream.read(1) == b'\n'
            assert hashlib.sha1(b'blob ' + str(size).encode() + b'\0' + raw).hexdigest() == oid
            paths = sorted(versions[oid])
            row = {'blob': oid, 'bytes': size, 'sha256': sha(raw), 'paths': paths, 'example_commit': first[oid]}
            manifest.append(row)
            suffixes = {Path(p).suffix.lower() for p in paths}
            is_text = bool(suffixes & TEXT_EXT) or any(Path(p).name.lower() in ('makefile', 'license', 'readme', 'authors') for p in paths)
            if not is_text and b'\0' not in raw[:8192]:
                try:
                    raw.decode('utf8')
                    is_text = True
                except UnicodeError:
                    pass
            if is_text and b'\0' not in raw[:8192]:
                text = raw.decode('utf8', 'replace')
                scanned['text_blob_versions'] += 1
                scanned['text_bytes'] += size
                categories = defaultdict(list)
                for lineno, line in enumerate(text.splitlines(), 1):
                    for name, pattern in SIGNALS.items():
                        if pattern.search(line):
                            categories[name].append({'line': lineno, 'text': line[:1200]})
                if categories:
                    hit = row | {'repo': repo, 'signals': dict(categories)}
                    hitfile.write(json.dumps(hit, ensure_ascii=True) + '\n')
                    hits.append({'repo': repo, 'blob': oid, 'paths': paths,
                                 'example_commit': first[oid], 'categories': {k: len(v) for k, v in categories.items()}})
            elif raw.startswith(b'\x89PNG\r\n\x1a\n') and len(raw) >= 24:
                width, height = struct.unpack('>II', raw[16:24])
                row['png_dimensions'] = [width, height]
                scanned['png_blob_versions'] += 1
                if width <= 64 and height <= 64 or any(re.search(r'eye|glyph|rune|font', p, re.I) for p in paths):
                    scanned['small_or_named_png_versions'] += 1
        hitfile.close()
        assert not stream.read()
        (dest / 'BLOBS.json').write_text(json.dumps(manifest, ensure_ascii=True, indent=2) + '\n', encoding='utf8')
        change_lines = changes.decode('utf8', 'replace').splitlines()
        path_changes = Counter(line.split('\t')[0][:1] for line in change_lines if re.match(r'^[ADMRCT]\d*\t', line))
        row = {'repo': repo, 'status': 'complete', 'head': request['head'], 'prior_pin': survey[repo],
               'prior_pin_is_present': git(['cat-file', '-t', survey[repo]], directory).decode().strip() == 'commit',
               'all_advertised_ref_commits': len(all_commits), 'pre_cutoff_snapshot_commits': len(commits),
               'unique_historical_blob_versions': len(versions), 'historical_paths': len(set().union(*versions.values())) if versions else 0,
               'path_change_events_all_dates': dict(path_changes), 'scanned': dict(scanned),
               'earliest_commit': min((c['committer_date'] for c in all_commits), default=None),
               'latest_commit': max((c['committer_date'] for c in all_commits), default=None)}
        summary.append(row)
        dump('HISTORY_SCAN.json', {'created_utc': now(), 'cutoff': cutoff.isoformat(), 'repositories': summary,
                                  'hits_index': hits, 'limits': 'Reachable advertised refs only; erased/unreachable objects, private history, unadvertised refs, other repositories and post-cutoff snapshots are outside scope. Keyword screening plus selected semantic review is not a proof of absence.'})
        print(json.dumps(row), flush=True)


def history_review_material():
    """Prepare lossless offline lineage material; findings are assessed in note."""
    cutoff = datetime.fromisoformat('2020-10-01T00:00:00+00:00')
    scan = json.loads((OUT / 'HISTORY_SCAN.json').read_text())
    event_rows, lineages, pictures = [], [], {}
    relevant = re.compile(r'cardcreat|deckviewer|pilecreat|qr_parser|qr_test\.cpp|procedural_triangles|'
                          r'font_creator|main_grid|FontBuilder/source/main|drawlines\.cpp|'
                          r'utils/(?:base64|checksum|imagetoarray|vertexlistserializer|xmlptr_serializer|network/network_serializer|math/cvector2_serializer)|'
                          r'resize_image|component_systems/image_system|'
                          r'utils/xml/(?:_legacy/)?cxml(?:handler|containers|cast)', re.I)
    review = GEN / 'review'
    review.mkdir(parents=True, exist_ok=True)
    for repo_row in scan['repositories']:
        guard()
        repo = repo_row['repo']
        name = repo.split('/')[1]
        history = GEN / 'history' / name
        directory = GEN / 'git' / (repo.replace('/', '__') + '.git')
        commit = date = ''
        counts = Counter()
        for line in (history / 'PATH_HISTORY.txt').read_text(encoding='utf8', errors='replace').splitlines():
            if line.startswith('COMMIT '):
                _, commit, date, subject = line.split(' ', 3)
            elif line and '\t' in line and datetime.fromisoformat(date) < cutoff:
                event = line.split('\t')
                counts[event[0][0]] += 1
                if event[0][0] in 'DR':
                    event_rows.append({'repo': repo, 'commit': commit, 'date': date,
                                       'status': event[0], 'paths': event[1:]})
        repo_row['pre_cutoff_path_change_events'] = dict(counts)
        manifest = json.loads((history / 'BLOBS.json').read_text())
        for blob in manifest:
            if relevant.search(' '.join(blob['paths'])):
                raw = git(['cat-file', 'blob', blob['blob']], directory)
                dest = review / name / (blob['blob'] + '.txt')
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(raw)
                lineages.append({'repo': repo, **blob, 'review_file': dest.relative_to(ROOT).as_posix()})
            if 'png_dimensions' in blob:
                width, height = blob['png_dimensions']
                if (width <= 64 and height <= 64) or any(re.search(r'eye|glyph|rune|font', p, re.I) for p in blob['paths']):
                    if blob['blob'] not in pictures:
                        raw = git(['cat-file', 'blob', blob['blob']], directory)
                        dest = review / 'images' / (blob['blob'] + '.png')
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        dest.write_bytes(raw)
                        pictures[blob['blob']] = {'repo': repo, **blob, 'review_file': dest.relative_to(ROOT).as_posix()}
    (review / 'LINEAGES.json').write_text(json.dumps(lineages, ensure_ascii=True, indent=2) + '\n', encoding='utf8')
    (review / 'IMAGES.json').write_text(json.dumps(list(pictures.values()), ensure_ascii=True, indent=2) + '\n', encoding='utf8')
    dump('HISTORY_PATH_EVENTS.json', {'created_utc': now(), 'cutoff': cutoff.isoformat(),
                                     'pre_cutoff_deleted_or_renamed_events': event_rows,
                                     'per_repository': [{k: r[k] for k in ('repo', 'pre_cutoff_path_change_events')} for r in scan['repositories']]})
    dump('HISTORY_REVIEW_MATERIAL.json', {'created_utc': now(), 'selected_lineage_blob_versions': len(lineages),
                                        'selected_unique_pngs': len(pictures), 'selection_regex': relevant.pattern,
                                        'lineages_path': (review / 'LINEAGES.json').relative_to(ROOT).as_posix(),
                                        'images_path': (review / 'IMAGES.json').relative_to(ROOT).as_posix()})
    # A contact sheet is an analytical view of public repository image blobs.
    # Reuse the already installed local Pillow; no new dependency download.
    sys.path.insert(0, str(ROOT / 'results/altar_keyword_alphabet_20261023/generated/deps'))
    from PIL import Image, ImageDraw
    pictures = list(pictures.values())
    sheet = Image.new('RGB', (800, ((len(pictures)+4)//5)*165), '#d5d5d5')
    draw = ImageDraw.Draw(sheet)
    for i, row in enumerate(pictures):
        im = Image.open(ROOT / row['review_file']).convert('RGBA')
        im.thumbnail((150, 135))
        x, y = (i % 5)*160, (i//5)*165
        sheet.paste(im, (x+(150-im.width)//2, y), im)
        draw.text((x+2, y+137), str(i+1) + ': ' + Path(row['paths'][0]).name[:20], fill='black')
        draw.text((x+2, y+150), str(row['png_dimensions']), fill='black')
    sheet.save(review / 'PUBLIC_IMAGE_CONTACT_SHEET.png')
    print(json.dumps({'lineage_versions': len(lineages), 'unique_pngs': len(pictures)}), flush=True)


def history_followup():
    """Broader radix spelling/arithmetic check of the same offline blob scope."""
    scan = json.loads((OUT / 'HISTORY_SCAN.json').read_text())
    pattern = re.compile(r'(?:base|radix)[_ -]?(?:5|7|83)\b|(?:%|/|\*)\s*=?\s*(?:5|7)\b|'
                         r'\bdivmod\([^,\n]+,\s*(?:5|7)\s*\)|\b(?:eye|glyph|rune|noita)\w*', re.I)
    hits, count = {}, 0
    for repo in scan['repositories']:
        name = repo['repo'].split('/')[1]
        directory = GEN / 'git' / (repo['repo'].replace('/', '__') + '.git')
        manifest = json.loads((GEN / 'history' / name / 'BLOBS.json').read_text())
        ids = [r['blob'] for r in manifest]
        data = git(['cat-file', '--batch'], directory, timeout=180, data=('\n'.join(ids)+'\n').encode())
        stream = io.BytesIO(data)
        for blob in manifest:
            guard()
            header = stream.readline().decode().split()
            raw = stream.read(int(header[2]))
            assert stream.read(1) == b'\n'
            paths = blob['paths']
            if b'\0' in raw[:8192]:
                continue
            count += 1
            for line_no, line in enumerate(raw.decode('utf8', 'replace').splitlines(), 1):
                if pattern.search(line):
                    # Aggregate identical historical lines but preserve exact blob receipts.
                    key = (repo['repo'], tuple(paths), line.strip())
                    if key not in hits:
                        hits[key] = {'repo': repo['repo'], 'paths': paths, 'text': line[:2000], 'locations': []}
                    hits[key]['locations'].append({'blob': blob['blob'], 'line': line_no,
                                                   'example_commit': blob['example_commit']})
    all_hits = list(hits.values())
    path = GEN / 'RADIX_FOLLOWUP.json'
    path.write_text(json.dumps(all_hits, ensure_ascii=True, indent=2)+'\n', encoding='utf8')
    first_party = [r for r in all_hits if any(not any(s in p.lower() for s in ('external/', '/stb/', 'output.js', 'output.html', 'lmathlib', 'llimits')) for p in r['paths'])]
    dump('HISTORY_RADIX_FOLLOWUP.json', {'created_utc': now(), 'blobs_without_early_nul': count,
          'unique_matching_lines_by_repo_path': len(all_hits), 'first_party_matching_lines': first_party,
          'all_hits_path': path.relative_to(ROOT).as_posix(), 'pattern': pattern.pattern})
    print(json.dumps({'all_unique_lines': len(all_hits), 'first_party_lines': len(first_party)}), flush=True)


def manifest():
    files = []
    for path in sorted(GEN.rglob('*')):
        guard()
        if path.is_file():
            with path.open('rb') as handle:
                digest = hashlib.file_digest(handle, 'sha256').hexdigest()
            files.append({'path': path.relative_to(ROOT).as_posix(), 'bytes': path.stat().st_size, 'sha256': digest})
    import platform
    sys.path.insert(0, str(ROOT / 'results/altar_keyword_alphabet_20261023/generated/deps'))
    import PIL
    dump('GENERATED_MANIFEST.json', {'created_utc': now(), 'python': platform.python_version(),
         'git': git(['--version']).decode().strip(), 'pillow': PIL.__version__,
         'cached_pillow_path': 'results/altar_keyword_alphabet_20261023/generated/deps',
         'script_sha256': sha(Path(__file__).read_bytes()),
         'imported_script_sha256': {name: sha((ROOT/'scripts'/name).read_bytes()) for name in ['divergence_text_hunt.py', 'historical_wak_source.py', 'class_xgak.py']},
         'frozen_scope_sha256': sha(FROZEN_SCOPE.read_bytes()), 'files': files,
         'regeneration': [f'python scripts/word_units_code_history.py {phase} --timeout {seconds}' for phase, seconds in [
             ('controls',30), ('word_search',1200), ('word_verify',600), ('history_clone',1600),
             ('history_scan',1800), ('history_review_material',600), ('history_followup',300), ('manifest',300)]],
         'replay_note': 'A later separately authorized replay must add --output results/<fresh-directory> and --deadline <new-authorized-UTC-ISO-time> to every phase. Default deadline preserves the historical owner limit.',
         'excluded_inputs': 'No private fixture, unrelated research results or credentials are searched/read/hashed. This manifest enumerates only this task-owned generated output directory.'})
    print(json.dumps({'generated_files': len(files), 'bytes': sum(r['bytes'] for r in files)}), flush=True)


def main():
    global STOP, OUT, GEN, DEADLINE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', choices=['controls', 'word_search', 'word_verify', 'history_clone', 'history_scan', 'history_review_material', 'history_followup', 'manifest'])
    parser.add_argument('--timeout', type=int, default=1200)
    parser.add_argument('--output', type=Path, default=OUT)
    parser.add_argument('--deadline', default=DEADLINE.isoformat())
    args = parser.parse_args()
    OUT = args.output.resolve()
    if not OUT.is_relative_to((ROOT/'results').resolve()):
        raise ValueError('Output must remain inside this repository results directory')
    GEN = OUT/'generated'
    DEADLINE = datetime.fromisoformat(args.deadline.replace('Z', '+00:00'))
    if DEADLINE.tzinfo is None:
        raise ValueError('Deadline requires an explicit UTC offset')
    STOP = time.monotonic() + args.timeout
    started = now()
    # A watchdog is a backstop for a native/sqlite operation between guard calls.
    def watchdog():
        time.sleep(args.timeout + 2)
        os._exit(124)
    threading.Thread(target=watchdog, daemon=True).start()
    status, error = 'complete', None
    try:
        globals()[args.phase]()
    except BaseException as exc:
        status, error = 'failed', repr(exc)
        raise
    finally:
        name = args.phase.upper() + '_TIMING.json'
        previous = json.loads((OUT/name).read_text()) if (OUT/name).exists() else None
        attempts = previous.get('attempts', [previous]) if previous else []
        attempts.append({'started_utc': started, 'finished_utc': now(), 'status': status, 'error': error,
                         'elapsed_seconds': args.timeout - (STOP - time.monotonic()),
                         'timeout_seconds': args.timeout})
        dump(name, {'attempts': attempts})


if __name__ == '__main__':
    main()
