"""Verify the complete fixed-pitch and orb-room rune readings and register other art."""
from collections import Counter, defaultdict
from io import BytesIO
import re

from ra1433_assets import GEN, OUT, ROOT, BUILDS, archive, member, sha
from ra1433_scan import binary, calibrated_cells, check_clock, load, stamp, table_cells, trim, write
from bs4 import BeautifulSoup
import numpy as np
from PIL import Image

WIKI = ROOT / 'data/raw/glyph_lore_wiki.html'
WIKI_URL = 'https://noita.wiki.gg/wiki/Game_Lore'
ORB_ROSTER = (
    '07_01', '07_02', '07_03', '05_01', '05_02', '09_01', '09_02', '10_01', '10_02',
)
ORB_RECTS = 'data/particles/image_emitters/orbrooms/'
HIDDEN_RECTS = 'data/biome_impl/hidden/'


def letters(text):
    return ''.join(c for c in text.upper() if c.isalpha())


def spans(vector):
    indices = np.flatnonzero(vector)
    if len(indices):
        for block in np.split(indices, np.flatnonzero(np.diff(indices) > 1) + 1):
            yield int(block[0]), int(block[-1]) + 1


def atlas():
    tables = defaultdict(lambda: defaultdict(set))
    for template in [*table_cells(), *calibrated_cells()]:
        key = template.mask.shape, template.mask.tobytes()
        tables[template.style][key].add(template.char.upper())
    return tables


def label(mask, tables, styles):
    trimmed = trim(mask)
    if trimmed is None:
        return ' '
    key = trimmed.shape, np.ascontiguousarray(trimmed, dtype=np.uint8).tobytes()
    options = set().union(*(tables[style].get(key, set()) for style in styles))
    if any(c.isalpha() for c in options):
        options = {c for c in options if c.isalpha()}
    return next(iter(options)) if len(options) == 1 else ('[' + ''.join(sorted(options)) + ']' if options else '□')


def grid_text(mask, tables):
    """Noita's buried English text uses five by seven cells."""
    rows, glyphs = [], []
    for y in range(0, mask.shape[0], 7):
        line = []
        for x in range(0, mask.shape[1], 5):
            cell = mask[y:y+7, x:x+5]
            char = label(cell, tables, ('short', 'alternate'))
            if char != ' ':
                ys, xs = np.nonzero(cell)
                glyphs.append([x + int(xs.min()), y + int(ys.min()), x + int(xs.max()) + 1,
                               y + int(ys.max()) + 1, char])
            line.append(char)
        if ''.join(line).strip():
            rows.append(''.join(line).strip())
    return '\n'.join(rows), glyphs


def orb_text(mask, tables):
    """Read exact tight shapes on the orb emitter's monochrome row strips."""
    rows, glyphs = [], []
    for y0, y1 in spans(mask.any(axis=1)):
        band = mask[y0:y1]
        previous = 0
        line = []
        for x0, x1 in spans(band.any(axis=0)):
            char = label(band[:, x0:x1], tables, ('orb',))
            if x0 - previous >= 8:
                line.append(' ')
            line.append(char)
            ys, _ = np.nonzero(band[:, x0:x1])
            glyphs.append([x0, y0 + int(ys.min()), x1, y0 + int(ys.max()) + 1, char])
            previous = x1
        rows.append(''.join(line).strip())
    return '\n'.join(rows), glyphs


def wiki_rows():
    html = BeautifulSoup(WIKI.read_bytes(), 'html.parser')
    orb = buried = None
    for table in html.select('table'):
        fields = [x.get_text(' ', strip=True) for x in table.find_all('th')]
        if fields[-2:] == ['Finnish', 'English Translation']:
            orb = table
        if fields and fields[-1] == 'Deciphered Text':
            buried = table
    assert orb is not None and buried is not None
    for i, tr in enumerate(orb.select('tr')[1:]):
        columns = tr.find_all('td', recursive=False)
        path = ORB_RECTS + ORB_ROSTER[i] + '.png'
        yield dict(id=f'orb-{i+1:02}', category='Finnish orb message', language='fi', source=path,
                   wiki_image=columns[4].find('img')['alt'].replace(' ', '_'),
                   world_location=columns[3].get_text(' ', strip=True),
                   wiki_text=columns[5].find('pre').get_text().strip(),
                   wiki_english=(columns[6].find('pre') or columns[6]).get_text(' ', strip=True))
    for tr in buried.select('tr')[1:]:
        where, sprite, text = tr.find_all('td', recursive=False)
        location = where.get_text(' ', strip=True)
        tag = re.search(r'\((G\d+)\)', location).group(1)
        name = sprite.find('img')['alt'].replace(' ', '_')
        yield dict(id=tag, category='buried English message', language='en', source=HIDDEN_RECTS + name.lower(),
                   wiki_image=name, world_location=location, wiki_text=text.find('pre').get_text().strip()
                   .replace(' [sic]', ''))


def image_source(wak, index, name):
    raw = member(wak, index, name)
    return np.array(Image.open(BytesIO(raw)).convert('RGBA')), sha(raw)


def primary():
    tables = atlas()
    rows = list(wiki_rows())
    placements = 0
    for row in rows:
        row['placements'] = []
        row['reference'] = WIKI_URL
    gaps = Counter()
    for build in BUILDS:
        wak, index, _ = archive(build)
        for row in rows:
            name = row['source']
            pixels, digest = image_source(wak, index, name)
            is_orb = row['language'] == 'fi'
            mask = (pixels[:, :, 0] > 0) if is_orb else (pixels[:, :, 3] > 0)
            observed, glyphs = (orb_text if is_orb else grid_text)(mask, tables)
            labels = [g[-1] for g in glyphs]
            ys, xs = np.nonzero(mask)
            box = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
            gaps.update(label for label in labels if '□' in label or label.startswith('['))
            row['placements'].append(dict(build=build, source=name, sha256=digest, box=box,
                                          raw_rune_read=observed, cells=glyphs,
                                          agrees_with_wiki_letters=(letters(row['wiki_text']) == letters(observed)),
                                          unresolved_glyphs=sum('□' in label or label.startswith('[') for label in labels)))
            placements += 1
    return rows, placements, gaps


def main():
    check_clock()
    rows, placements, gaps = primary()
    write(GEN / 'PRIMARY_READS.json', rows)
    stats = dict(**stamp(), inscriptions=len(rows), placements=placements, unresolved_counts=dict(gaps),
                 exact_wiki_letter_agreements=sum(x['agrees_with_wiki_letters']
                                                   for row in rows for x in row['placements']),
                 detailed=binary(GEN / 'PRIMARY_READS.json'))
    write(OUT / 'PRIMARY_READS.json', stats)
    print(stats)


if __name__ == '__main__':
    main()
