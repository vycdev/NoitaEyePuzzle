"""Pins and explicit committed source-reservation audit; no puzzle input access."""
from rt1037_common import *
import re
import unicodedata
import urllib.request

clock('stage0 pins/spec/audit')
base = ROOT / 'results/cl_ladder_1031_20261104'
names = ['GATE1031.json', 'OWNER_GATE_INPUT_SEAL1031.json', 'OWNER_GATE_PROTOCOL1031.json',
         'LADDER_PROTOCOL1031.json', 'LADDER_151_OUTPUT_SEAL1031.json',
         'LADDER_16_OUTPUT_SEAL1031.json', 'ROOT_ALLOCATION1031.json', 'CENSUS_PROTOCOL1031.json']
paths = [base / x for x in names] + [ROOT / x for x in [
    'scripts/clrt992_engine.cpp', 'scripts/clrt992_common.py', 'scripts/tq1011_certificate.py',
    'results/a27_speed_20261102/READABILITY_V3.md',
    'results/a27_speed_20261102/READABILITY_FREEZE.json',
    'results/language_naming_1013_20261104/MODELS1013.json',
    'results/cl_redteam_1037_20261104/SPEC1037.md']]
write(R / 'PINS1037.json', dict(start=START.isoformat(), files=[pin(x) for x in paths],
      source_independence='No prohibited decoder sources read/imported',
      procedural_exposure='ROOT_ALLOCATION1031 printed before SPEC; disclosed in SPEC',
      eye_file_read_or_hashed=False))
subprocess.run(['git', 'fetch', 'origin', 'main'], check=True)

globs = ['results/*/RESERVATIONS*.json', 'results/*/*SOURCE*.json',
         'results/*/*BOOK*.json', 'results/*/*FRESHNESS*.json',
         'results/*/MODELS*.json', 'results/*/*PROTOCOL*.json']
exclusions = [':(exclude,icase)*' + s + '*' for s in
              ('joint_long_964', 'jl964', 'longjob', 'long_job')]
clones = [Path('/Users/vycdev/code/NoitaEyePuzzle' + ('' if i == 1 else f'-lane{i}'))
          for i in range(1, 16)]
audit, fields, heads, collisions = [], [], [], []
selected = [34916, 38353, 48197, 75677]
steps = {1004, *range(1006, 1037)}
seen_blobs = set()

def walk(v, context, path=''):
    if isinstance(v, dict):
        for k, x in v.items():
            p = path + '/' + k
            if k in ('used_ids', 'books', 'fresh_books', 'book', 'book_id', 'gutenberg_id') or (
                    ('reserved' in k or 'used' in k) and ('ids' in k or 'books' in k)):
                fields.append(dict(**context, field=p, value=x))
            walk(x, context, p)
    elif isinstance(v, list):
        for i, x in enumerate(v):
            walk(x, context, path + '/' + str(i))

for clone in clones:
    if not (clone / '.git').exists():
        heads.append(dict(clone=str(clone), status='ABSENT')); continue
    git = ['git', '--git-dir=' + str(clone / '.git'), '--work-tree=' + str(clone)]
    refs = ['HEAD'] + (['refs/remotes/origin/main'] if clone == ROOT else [])
    # Only allowlisted source-metadata basenames; excluded aliases never returned.
    candidate = subprocess.check_output(git + ['ls-files', '--', *globs, *exclusions], text=True).splitlines()
    for ref in refs:
        head = subprocess.check_output(git + ['rev-parse', ref], text=True).strip()
        heads.append(dict(clone=str(clone), ref=ref, head=head))
        covered = set()
        for p in candidate:
            nums = {int(x) for x in re.findall(r'(?<!\d)(10\d\d)(?!\d)', p)}
            relevant = nums & steps
            if not relevant: continue
            covered |= relevant
            blob = subprocess.run(git + ['rev-parse', head + ':' + p], capture_output=True, text=True)
            if blob.returncode: continue
            blob = blob.stdout.strip()
            if blob in seen_blobs: continue
            seen_blobs.add(blob)
            raw = subprocess.check_output(git + ['cat-file', 'blob', blob])
            try: v = json.loads(raw.decode('utf-8-sig'))
            except (ValueError, UnicodeError): continue
            context = dict(clone=str(clone), head=head, path=p, blob=blob)
            audit.append(context)
            walk(v, context)
        heads[-1]['numbered_coverage'] = sorted(covered)

for row in fields:
    found = [b for b in selected if re.search(r'(?<!\d)' + str(b) + r'(?!\d)', json.dumps(row['value']))]
    if found:
        collisions.append(dict(path=row['path'], field=row['field'], ids=found, head=row['head']))
write(G / 'AUDIT1037.json', dict(heads=heads, files=audit, fields=fields, selected_mentions=collisions))
# Existing 1034 reservation is deliberately transferred only if no usage/new reservation exists.
bad = [r for r in collisions if 'skeleton_census_1034_' not in r['path']]
assert not bad, 'selected book used or newly reserved: ' + repr(bad[:3])
reservation = read(ROOT / 'results/skeleton_census_1034_20261105/RESERVATIONS1034.json')
assert all(x['status'] == 'reserved_not_planted' for x in reservation['fresh_books'] if x['A'] == 27)
books = []
for b in selected:
    target = G / 'books' / f'PG{b}.txt'
    target.parent.mkdir(exist_ok=True)
    raw = urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt', timeout=60).read()
    target.write_bytes(raw)
    txt = raw.decode('utf-8-sig')
    assert 'Language: English' in txt[:10000]
    txt = re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n', txt, maxsplit=1, flags=re.I)[-1]
    txt = re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK', txt, maxsplit=1, flags=re.I)[0]
    txt = ''.join(c for c in unicodedata.normalize('NFKD', txt.lower()) if not unicodedata.combining(c))
    normalized = re.sub('[^a-z]+', ' ', txt).strip()
    collapsed = re.sub(r'(.)\1+', r'\1', normalized)
    normpath = G / 'books' / f'A27_{b}.txt'; normpath.write_text(collapsed)
    books.append(dict(book=b, A=27, role='fresh_gate', status='reserved_not_planted',
                      raw=pin(target), normalized_sha256=hashlib.sha256(normalized.encode()).hexdigest(),
                      collapsed_sha256=sha(normpath), path=str(normpath), characters=len(collapsed)))
write(R / 'RESERVATIONS1037.json', dict(books=books, reserved_ids=selected,
      transfer_from1034=True, no_newer_reservation_or_plant_found=True,
      audit=pin(G/'AUDIT1037.json'), heads=heads, metadata_files=len(audit),
      explicit_source_fields=len(fields), no_manifest1009=True,
      scope='1004 and1006..1036 committed explicit source/reservation metadata; all extant lane HEADs and refreshed origin/main',
      seeds='1037xxxxxx; gate1037400000+i, wrong1037410000+2i+j,null1037420000+i'))
clock('stage0 complete')
checkpoint('stage0 pins independent specification and fresh book reservations')
