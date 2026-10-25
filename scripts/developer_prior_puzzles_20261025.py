"""Bounded anonymous source receipts for the prior-puzzle audit; stdlib only.

No game downloads/execution. All writes and temporary paths stay in this run's
repository-owned output. Source bodies stay ignored; compact hashes are tracked.
"""
from pathlib import Path
from datetime import datetime, timezone
from html.parser import HTMLParser
import concurrent.futures
import csv
import hashlib
import json
import os
import re
import struct
import sys
import urllib.request
import urllib.parse

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/developer_prior_puzzles_20261025'
GEN = OUT / 'generated'
START = '2026-10-25T10:51:59+00:00'
DEADLINE = '2026-10-25T13:51:59+00:00'


def clock(stage):
    now = datetime.now(timezone.utc)
    if now >= datetime.fromisoformat(DEADLINE):
        raise RuntimeError('Hard deadline reached; no new research stage')
    print(json.dumps({'stage': stage, 'utc': now.isoformat()}), flush=True)


def save(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def pin(path):
    b = path.read_bytes()
    return {'path': str(path.relative_to(ROOT)), 'bytes': len(b),
            'sha256': hashlib.sha256(b).hexdigest()}


class Text(HTMLParser):
    def __init__(self):
        super().__init__(); self.lines = []; self.links = []; self.ignore = 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ('script', 'style'): self.ignore += 1
        if tag == 'a' and 'href' in a: self.links.append(a['href'])
        if tag in ('p', 'div', 'br', 'li', 'h1', 'h2', 'h3'): self.lines.append('\n')
    def handle_endtag(self, tag):
        if tag in ('script', 'style'): self.ignore = max(0, self.ignore - 1)
    def handle_data(self, data):
        if not self.ignore: self.lines.append(data)
    def text(self):
        return '\n'.join(' '.join(s.split()) for s in ''.join(self.lines).splitlines() if s.strip())


def fetch(item):
    ident, url = item
    clock('fetch ' + ident)
    row = {'id': ident, 'url': url, 'retrieved_utc': datetime.now(timezone.utc).isoformat()}
    try:
        request = urllib.request.Request(url, headers={'User-Agent': 'NoitaEyePuzzle-public-research/1.0'})
        with urllib.request.urlopen(request, timeout=18) as response:
            b = response.read(2_000_001)
            assert len(b) <= 2_000_000
            row.update(status=response.status, final_url=response.url,
                       content_type=response.headers.get('content-type'))
        (GEN / (ident + '.html')).write_bytes(b)
        parsed = Text(); parsed.feed(b.decode('utf-8', errors='replace'))
        text = parsed.text()
        (GEN / (ident + '.txt')).write_text(text, encoding='utf-8')
        row.update(bytes=len(b), sha256=hashlib.sha256(b).hexdigest(),
                   text_sha256=hashlib.sha256(text.encode()).hexdigest(),
                   text_characters=len(text), links=parsed.links)
        return row
    except Exception as e:
        row.update(status='ERROR', error=str(e)); return row


def batch(items, destination):
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(fetch, items))
    save(OUT / destination, rows)
    print(json.dumps({'receipt': destination, 'pages': len(rows),
                      'success': sum(x['status'] == 200 for x in rows)}), flush=True)
    return rows


def scope():
    clock('scope before new source bodies or Eye inputs')
    tracked = ['AGENTS.md', 'notes/DEV_STATEMENTS.md', 'notes/IDEAS.md',
               'data/research-map.json', 'notes/DECRYPTION_ASSUMPTIONS.md',
               'notes/LORE_CLUES.md', 'notes/GAME_MECHANISMS_LOCAL.md']
    save(OUT / 'SCOPE.json', {
        'start_utc': START, 'hard_deadline_utc': DEADLINE, 'tier': 1,
        'owned_paths': ['scripts/developer_prior_puzzles_20261025.py',
                        'scripts/developer_prior_literals_20261025.py',
                        'notes/DEVELOPER_PRIOR_PUZZLES_20261025.md',
                        'notes/IDEAS.md', 'AGENTS.md', str(OUT.relative_to(ROOT)),
                        'research-map.html (required builder only)'],
        'initial_references': [pin(ROOT / p) for p in tracked],
        'future_eye_allowlist': ['data/derived/messages.json'],
        'prior_result_access': 'Only exact paths linked by the named notes or inspected scripts; no recursive results/raw/truth/scratch search.',
        'success': 'Substantive readable Finnish or English across several messages under one rule, with exact re-encryption.',
        'limits': ['No fitted unknown key; no gate credit or change.',
                   'No private fixture, historical answer, saves or game process.',
                   'No game/software/media download, global installation, login, contact or external post.',
                   'No settings/process/power/event-log change or inspection.',
                   'Webpage bodies only, anonymous read-only requests; inaccessible sources remain unknown.']})


def catalogs():
    clock('public catalog survey')
    items = [
      ('kloonigames_catalog', 'https://www.kloonigames.com/blog/games/'),
      ('kloonigames_jams', 'https://www.kloonigames.com/blog/category/jam-games'),
      ('kloonigames_itch', 'https://kloonigames.itch.io/'),
      ('nolla_itch', 'https://nollagames.itch.io/'),
      ('facepalm', 'https://facepalmgames.com/'),
      ('swapper_official', 'https://facepalmgames.com/the-swapper/'),
      ('swapper_guide', 'https://steamcommunity.com/sharedfiles/filedetails/?id=149739452'),
      ('swapper_codes_2020', 'https://www.reddit.com/r/codes/comments/j48r0q/'),
      ('crayon_official', 'https://www.crayonphysics.com/'),
      ('cessation_original', 'https://docs.google.com/document/d/1RV3LuzNrInKy0yh5D0g-8K__t39qInl5Ghrtv-Nd0cI/export?format=txt'),
      ('alchemy_original', 'https://zatherz.github.io/noita/'),
    ]
    rows = batch(items, 'CATALOG_SOURCES.json')
    catalog = next(x for x in rows if x['id'] == 'kloonigames_catalog')
    assert catalog['status'] == 200
    urls = list(dict.fromkeys(u for u in catalog['links'] if re.match(r'https?://(?:www\.)?kloonigames.com/blog/games/[^/?#]+/?$', u)))
    assert 30 <= len(urls) <= 45
    batch([('prototype_' + f'{i:02}', u) for i, u in enumerate(urls, 1)], 'PROTOTYPE_SOURCES.json')


def followups():
    clock('dated solved-secret primary sources and remaining catalog leads')
    batch([
      ('sun_guide_video', 'https://www.youtube.com/watch?v=juV160RpPVI'),
      ('gourd_guide_video', 'https://www.youtube.com/watch?v=0cgo0RomVKY'),
      ('moon_guide_video', 'https://www.youtube.com/watch?v=E2vDHFjGqcQ'),
      ('dark_moon_guide_video', 'https://www.youtube.com/watch?v=eKRIkUyEGO8'),
      ('crystal_guide_video', 'https://www.youtube.com/watch?v=ToG0MDhxl2o'),
      ('cessation_solve_video', 'https://www.youtube.com/watch?v=EowPFSc_jqI'),
      ('alchemy_2019_thread', 'https://steamcommunity.com/app/881100/discussions/0/1630790987587140284/'),
      ('kantele_2021_thread', 'https://steamcommunity.com/app/881100/discussions/0/3169946351436767951/'),
      ('cauldron_2024_thread', 'https://steamcommunity.com/app/881100/discussions/0/3713810544746085079/?ctp=2'),
      ('surrender_coauthor', 'https://wzackw.com/?cat=9'),
      ('cessation_notebook', 'https://raw.githubusercontent.com/tomster12/Coding/master/general/noita/cessation/test.ipynb'),
      ('crayon_faq', 'https://www.kloonigames.com/blog/crayonphysics/crayon-physics-deluxe-demo-and-faq'),
      ('swapper_memory_guide', 'https://steamcommunity.com/app/231160/guides/'),
      ('noita_ama_2019', 'https://www.reddit.com/r/Games/comments/d7cqjz/'),
      ('sun_complete_video', 'https://www.youtube.com/watch?v=LkPn_98wrqQ'),
      ('glyph_guide_video', 'https://www.youtube.com/watch?v=UJwjeOx77cY'),
    ], 'FOLLOWUP_SOURCES.json')


def linked_sources():
    clock('two literal links from Cessation solution video and generator page')
    save(OUT / 'GENERATOR_SOURCE.json', fetch(('cessation_generator', 'https://kaliuresis.github.io/cessation_generator/')))
    save(OUT / 'GENERATOR_CODE_SOURCE.json', fetch(('cessation_generator_js', 'https://kaliuresis.github.io/cessation_generator/generator.js')))


def local():
    clock('local installed-game metadata and selected Noita source')
    steam = Path('C:/Program Files (x86)/Steam/steamapps')
    libraries = (steam / 'libraryfolders.vdf').read_bytes()
    dirs = sorted(p.name for p in (steam / 'common').iterdir() if p.is_dir())
    save(OUT / 'LOCAL_INVENTORY.json', {
      'utc': datetime.now(timezone.utc).isoformat(),
      'library_metadata': {'path': str(steam / 'libraryfolders.vdf'), 'bytes': len(libraries),
                           'sha256': hashlib.sha256(libraries).hexdigest()},
      'common_directory_names': dirs,
      'swapper_or_crayon_directory_present': any('swapper' in x.lower() or 'crayon' in x.lower() for x in dirs),
      'limit': 'Single configured Steam library only, no disk-wide search or save/config reads; other stores/portable copies unknown.'})
    wak = steam / 'common/Noita/data/data.wak'
    with wak.open('rb') as f:
        head = f.read(16); version, count, end, zero = struct.unpack('<4I', head)
        assert version == zero == 0 and count < 100000 and 16 <= end < 2_000_000
        header = head + f.read(end - 16)
        cursor = 16; index = {}
        for _ in range(count):
            off, size, length = struct.unpack_from('<3I', header, cursor); cursor += 12
            name = header[cursor:cursor+length].decode(); cursor += length
            assert name.startswith('data/') and '..' not in name.split('/') and name not in index
            assert end <= off <= off+size <= wak.stat().st_size
            index[name] = (off, size)
        assert cursor == end
        members = [
          'data/entities/animals/boss_alchemist/key_music.lua',
          'data/entities/props/music_machines/music_machine_00.lua',
          'data/entities/props/music_machines/music_machine_01.lua',
          'data/entities/props/music_machines/music_machine_02.lua',
          'data/entities/props/music_machines/music_machine_03.lua',
          'data/scripts/biomes/gourd_room.lua',
          'data/scripts/magic/kantele.lua', 'data/scripts/magic/ocarina.lua',
          'data/scripts/magic/moon_altar.lua', 'data/scripts/magic/dark_moon_altar.lua',
          'data/scripts/buildings/sun/sun_collision.lua',
          'data/scripts/buildings/sun/sun_controls.lua',
        ]
        save(OUT / 'LOCAL_SCOPE.json', {'utc': datetime.now(timezone.utc).isoformat(),
          'archive': str(wak), 'archive_bytes': wak.stat().st_size,
          'index_sha256': hashlib.sha256(header).hexdigest(), 'members': members,
          'member_offsets_sizes': {m: index[m] for m in members},
          'scope': 'Exact twelve read-only text members; no game or Lua execution, no save data or native code.'})
        clock('read predeclared twelve local text members')
        rows = []
        for i, m in enumerate(members):
            off, size = index[m]; f.seek(off); raw = f.read(size)
            assert len(raw) == size
            raw.decode('utf-8-sig')
            p = GEN / ('local_' + f'{i:02}' + '_' + Path(m).name)
            p.write_bytes(raw)
            rows.append({'member': m, 'offset': off, 'bytes': size,
                         'sha256': hashlib.sha256(raw).hexdigest(),
                         'generated_path': str(p.relative_to(ROOT))})
    save(OUT / 'LOCAL_SOURCES.json', rows)
    print(json.dumps({'local_members': len(rows), 'member_bytes': sum(r['bytes'] for r in rows)}))


def local_extra():
    clock('linked Sun stages and Gourd collision source, exact allowlist')
    wak = Path('C:/Program Files (x86)/Steam/steamapps/common/Noita/data/data.wak')
    previous = json.loads((OUT / 'LOCAL_SCOPE.json').read_text())
    members = ['data/scripts/buildings/sun/' + n + '.lua' for n in
               ('spot_1', 'spot_1_finish', 'spot_2', 'spot_3', 'spot_3_death', 'spot_4')]
    members += ['data/entities/items/pickup/gourd.xml',
                'data/entities/animals/boss_centipede/boss_centipede_update.lua']
    with wak.open('rb') as f:
        header = f.read(797859)
        assert hashlib.sha256(header).hexdigest() == previous['index_sha256']
        _, count, end, _ = struct.unpack_from('<4I', header)
        index = {}; cursor = 16
        for _ in range(count):
            off, size, length = struct.unpack_from('<3I', header, cursor); cursor += 12
            name = header[cursor:cursor+length].decode(); cursor += length
            if name in members: index[name] = (off, size)
        assert len(index) == len(members) and cursor == end
        save(OUT / 'LOCAL_EXTRA_SCOPE.json', {'utc': datetime.now(timezone.utc).isoformat(),
          'archive': str(wak), 'members': members, 'offset_sizes': index,
          'reason': 'Names resolved from header before payload; verify the documented physical quests, no Eye/native/key search.'})
        rows = []
        for i, m in enumerate(members):
            off, size = index[m]; f.seek(off); raw = f.read(size); assert len(raw) == size
            raw.decode('utf-8-sig')
            p = GEN / ('local_extra_' + f'{i:02}' + '_' + Path(m).name); p.write_bytes(raw)
            rows.append({'member': m, 'offset': off, 'bytes': size, 'sha256': hashlib.sha256(raw).hexdigest(),
                         'generated_path': str(p.relative_to(ROOT))})
    save(OUT / 'LOCAL_EXTRA_SOURCES.json', rows)
    print(json.dumps({'extra_members': len(rows), 'bytes': sum(r['bytes'] for r in rows)}))


def closeout():
    clock('source metadata, finite-menu audit and compact receipts')
    source_rows = []
    for filename in ('CATALOG_SOURCES.json', 'PROTOTYPE_SOURCES.json', 'FOLLOWUP_SOURCES.json'):
        rows = json.loads((OUT / filename).read_text(encoding='utf-8'))
        # Preserve full navigation captures ignored, keep tracked receipts concise.
        if any('links' in r for r in rows):
            save(GEN / ('FULL_' + filename), rows)
            for r in rows: r.pop('links', None)
            save(OUT / filename, rows)
        for r in rows:
            r = r.copy()
            r['semantic_status'] = 'source captured' if r['status'] == 200 else 'access failed'
            r['displayed_date'] = ''
            r['date_limit'] = 'Publication date not established'
            if r.get('text_characters') == 6 and r['id'] in ('swapper_codes_2020', 'noita_ama_2019'):
                r['semantic_status'] = 'soft-block/Reddit shell, not readable body'
            if r['status'] == 200:
                t = (GEN / (r['id'] + '.txt')).read_text(encoding='utf-8')
                if 'This entry was posted' in t:
                    r['displayed_date'] = ' '.join(t.split('This entry was posted')[-1].split(' and is filed')[0].split())
                    r['date_limit'] = 'Blog display; timezone unverified; not game creation/first-solve date'
                if r['id'].endswith('_video'):
                    h = (GEN / (r['id'] + '.html')).read_text(encoding='utf-8')
                    date = re.search(r'"publishDate":"([^"]+)"', h)
                    title = re.search(r'<meta name="title" content="([^"]+)"', h)
                    assert date and title
                    r['displayed_date'] = date.group(1)
                    r['title'] = title.group(1)
                    r['date_limit'] = 'Explicit YouTube upload metadata; no audio/video watched/downloaded, not first-solve date'
            source_rows.append(r)
    for filename in ('GENERATOR_SOURCE.json', 'GENERATOR_CODE_SOURCE.json'):
        row = json.loads((OUT / filename).read_text(encoding='utf-8')); row.pop('links', None)
        row.update(semantic_status='community reproduction source; not used as decoder', displayed_date='',
                   date_limit='Current source retrieval only; historical creation unverified')
        save(OUT / filename, row); source_rows.append(row)
    save(OUT / 'SOURCES.json', source_rows)
    prototypes = []
    for row in source_rows:
        if not row['id'].startswith('prototype_'): continue
        text = (GEN / (row['id'] + '.txt')).read_text(encoding='utf-8').split('What is this?')[0]
        title = text.splitlines()[0].split('Blog Archive »')[-1].strip()
        instructions = text.split('Instructions', 1)[-1].split('Credits', 1)[0] if 'Instructions' in text else ''
        prototypes.append({'id': row['id'], 'game': title, 'page_date': row['displayed_date'],
          'url': row['url'], 'source_sha256': row['sha256'],
          'hidden_cipher_verdict': 'No solved hidden-message construction established in release-page description; binary not inspected',
          'explicit_letter_controls': 'A-Z' if 'A-Z = To form words' in instructions else '',
          'special_case': {'prototype_02': 'Page says made with Martin Jonasson in 2011, released here 2024',
                          'prototype_12': 'Author discloses random points/random ending and no real rules',
                          'prototype_14': 'Author discloses global sole-player condition for 4:33',
                          'prototype_33': 'Author labels April Fools joke'}.get(row['id'], '')})
    with (OUT / 'PROTOTYPE_CATALOG.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=prototypes[0]); writer.writeheader(); writer.writerows(prototypes)
    # Reconstruct traversals independently and verify every stored prefix/stop.
    eye = json.loads((ROOT / 'data/derived/messages.json').read_bytes())['messages']
    streams = {}
    for name, m in eye.items():
        rr = m['rows']
        streams[(name, 'rows/full')] = [x for row in rr for x in row]
        streams[(name, 'snake_rows/full')] = [x for i, row in enumerate(rr) for x in (row[::-1] if i % 2 else row)]
        streams[(name, 'columns/full')] = [row[c] for c in range(max(map(len, rr))) for row in rr if c < len(row)]
        tri = [x for t in m['trigrams'] for x in t['digits']]
        for start, label in ((0, 'full'), (1, 'c1'), (16, 'body16')):
            streams[(name, 'triangle_digits/' + label)] = tri[3*start:]
            streams[(name, 'integers/' + label)] = m['values'][start:]
    key = json.loads((OUT / 'CONTROLS.json').read_text())['effective_key']
    checked = settings = 0; reasons = {}; seen = set(); partial = []
    for line in (GEN / 'LITERAL_TRIALS.jsonl').open(encoding='utf-8'):
        r = json.loads(line); assert r['setting'] not in seen; seen.add(r['setting']); settings += 1
        for m in r['messages']:
            seq = streams[(m['name'], r['route'])]
            if r['map'] is not None: seq = [r['map'][x] for x in seq]
            if r['reverse']: seq = seq[::-1]
            assert len(seq) == m['input_events']
            cursor = 0; bits = []; stop = None
            for i, d in enumerate(seq):
                if d == 0: cursor = 0; continue
                if d > 5:
                    stop = {'at': i, 'reason': 'NOT_A_SOURCE_GLYPH', 'value': d}; break
                destination = cursor + d - 1
                if destination >= 30:
                    stop = {'at': i, 'reason': 'KEY_END', 'value': d}; break
                bit = key[destination]
                if bit in key[cursor:destination]:
                    stop = {'at': i, 'reason': 'NOT_MINIMUM_SKIP', 'value': d}; break
                bits.append(bit); cursor = destination + 1
            assert stop == m['stop'] and len(bits) == m['bits']
            b = ''.join(bits); payload = bytes(int(b[i:i+8], 2) for i in range(0, len(b)-7, 8))
            assert ascii(payload) == m['escaped_bytes'] and b[len(payload)*8:] == m['tail_bits_UNKNOWN']
            assert stop is not None and not m['complete']
            checked += 1; reasons[stop['reason']] = reasons.get(stop['reason'], 0) + 1
            if payload: partial.append({'setting': r['setting'], 'name': m['name'], 'bytes': ascii(payload)})
    assert seen == set(range(2886)) and checked == 25974
    assert len(partial) == 41
    guide = GEN / 'SWAPPER_GUIDE_WEB_READER.txt'
    save(OUT / 'WEB_READER.json', {'url': 'https://steamcommunity.com/sharedfiles/filedetails/?id=149739452',
         'mode': 'anonymous web reader after one direct 429; no login', 'capture': pin(guide),
         'guide_author': 'Yian', 'displayed_posted': '2013-06-01 13:10',
         'displayed_updated': '2013-06-01 16:09', 'timezone': 'unverified',
         'finding': 'Ten hidden Messages from Home; spatial movement solutions, no cipher/key supplied.'})
    save(OUT / 'VERIFICATION.json', {'status': 'PASS', 'utc': datetime.now(timezone.utc).isoformat(),
         'independent_traversal_and_skip_replays': checked, 'settings': settings, 'reasons': reasons,
         'complete_messages': 0, 'nonempty_partial_displays': len(partial),
         'http_requests_in_script_receipts': len(source_rows),
         'http_200': sum(r['status'] == 200 for r in source_rows),
         'soft_blocked_reddit_bodies': 2, 'prototype_release_pages': len(prototypes),
         'local_readonly_members': 20, 'local_member_bytes': 68539,
         'unknown_key_fits': 0, 'original_key_gate_credit_change': 0,
         'source_limits': 'Search-engine previews and dated guide metadata do not identify first solvers or individual code authors. Reddit shell responses are not body evidence.'})
    manifest = [pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()]
    save(OUT / 'MANIFEST.json', {'generated_files': manifest,
         'generated_total_bytes': sum(r['bytes'] for r in manifest),
         'regeneration': ['python -X utf8 scripts/developer_prior_puzzles_20261025.py scope',
                          'python -X utf8 scripts/developer_prior_puzzles_20261025.py catalogs',
                          'python -X utf8 scripts/developer_prior_puzzles_20261025.py followups',
                          'python -X utf8 scripts/developer_prior_puzzles_20261025.py local',
                          'python -X utf8 scripts/developer_prior_puzzles_20261025.py local_extra',
                          'python -X utf8 scripts/developer_prior_literals_20261025.py',
                          'See report for two explicit linked generator GETs and web-reader capture, then closeout'],
         'dependencies': 'Python 3.12 standard library; existing local installed WAK; anonymous public text sources',
         'seed': None, 'media_game_software_downloads': 0})
    print(json.dumps({'verification': 'PASS', 'settings': settings, 'messages': checked, 'source_requests': len(source_rows)}))


def main():
    GEN.mkdir(parents=True, exist_ok=True)
    (GEN / 'tmp').mkdir(exist_ok=True)
    os.environ['TEMP'] = os.environ['TMP'] = str(GEN / 'tmp')
    os.environ['PIP_CACHE_DIR'] = str(GEN / 'pip-cache')
    if sys.argv[1] == 'scope': scope()
    elif sys.argv[1] == 'catalogs': catalogs()
    elif sys.argv[1] == 'followups': followups()
    elif sys.argv[1] == 'linked_sources': linked_sources()
    elif sys.argv[1] == 'local': local()
    elif sys.argv[1] == 'local_extra': local_extra()
    elif sys.argv[1] == 'closeout': closeout()
    else: raise ValueError(sys.argv[1])


if __name__ == '__main__': main()
