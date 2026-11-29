"""Use the pinned tz2034 recipe with coordinate-only window inputs."""

from collections import Counter
from itertools import pairwise
import json

from dr2012_model import LENGTHS, N, SPACE, make_key, replay, trace
from ft1578_runtime import pin, verify
import tz2034_model as tz
from ws2081_runtime import OUT, ROOT, WORK, check, read, write


GEOMETRY = ROOT / 'results/windowimply_2013_20261128/FREEZE.json'
RECIPE = ROOT / 'results/tiesize_2034_20261128/FREEZE.json'
INTAKE = ROOT / 'results/tiesize_2034_20261128/generated/sheets/intake/intake-SEP16-en1.json'


def geometry():
    layout = read(GEOMETRY)['layout']
    assert layout['lengths'] == LENGTHS and layout['n'] == N
    windows = layout['windows']
    assert len(windows) == 18 and sum(row[-1] for row in windows) == 281
    assert len(tz.edges(windows)) == 246
    forks = {(a, b): d for a, b, d in layout['opening_pairs']}
    for a, s, b, t, width in windows:
        assert forks[a, b] <= min(s, t) and (t - s) % N
        assert s + width <= LENGTHS[a] and t + width <= LENGTHS[b]
    return layout


class Generator(tz.Generator):
    def __init__(self, phase, quarter):
        # Only this process uses these two bindings. The original files and
        # the original Separator16 key and source algorithm stay intact.
        tz.remaining = check
        tz.SEPARATOR = tuple(f'SEP{n}' for n in sorted(set(tz.SIZES) | set(range(10, 17))))
        self.phase = phase
        self.layout = geometry()
        self.corpora = tz.books(read(RECIPE)['books'], quarter)
        self.parts = tz.source_parts(self.layout)
        self.copy_edges = tz.edges(self.layout['windows'])
        self.prefix_edges = tz.prefix_edges(self.layout['opening_pairs'])


def verify_recipe():
    pins = read(RECIPE)
    source_pins = [verify(item) for item in pins['sources']]
    for item in pins['books'].values():
        verify(item['raw'])
    intake = Generator('intake', 'intake').sheet('SEP16', 'en', 1)
    same = None
    if INTAKE.is_file():
        assert json.loads(json.dumps(intake)) == read(INTAKE)
        same = pin(INTAKE)
    return dict(original=pin(RECIPE), sources=source_pins, geometry=pin(GEOMETRY),
                archived_intake_exact=same, book_pins=[item['raw'] for item in pins['books'].values()])


def draw(generator, tag, size):
    language, index = tag[:2], int(tag[2:])
    sheet = generator.sheet(f'SEP{size}', language, index)
    q, moves, readers = (sheet['known_key'][k] for k in ('q', 'moves', 'readers'))
    glyphs, plain = sheet['ciphertext'], sheet['plaintext']
    key = make_key(q, 1, readers, moves[SPACE])
    assert sorted(q) == list(range(N)) and sum(a != b for a, b in enumerate(moves[SPACE])) == size
    assert trace(key, glyphs) == plain and replay(key, plain, glyphs) == LENGTHS
    folder = WORK / 'sheets'
    folder.mkdir(exist_ok=True)
    path = folder / f'{generator.phase}-{tag}.json'
    if path.exists():
        assert read(path) == json.loads(json.dumps(sheet))
    else:
        write(path, sheet)
    packet = dict(glyphs=glyphs, move=key['row'], site=readers[SPACE])
    case = dict(key=key, glyphs=glyphs, plain=plain)
    return packet, case, pin(path)


def shuffle_windows(glyphs, layout, random):
    """Independently rename each body while fixing its opening through the fork."""
    end = [0] * len(glyphs)
    for a, b, depth in layout['opening_pairs']:
        end[a], end[b] = max(end[a], depth + 1), max(end[b], depth + 1)
    shuffled = []
    for label, line in enumerate(glyphs):
        free = sorted(set(range(N)) - set(line[:end[label]]))
        mapping = dict(zip(free, random.sample(free, len(free)), strict=True))
        changed = [mapping.get(a, a) for a in line]
        assert sorted(Counter(line).values()) == sorted(Counter(changed).values())
        assert not any(a == b for a, b in pairwise(changed))
        shuffled.append(changed)
    tz.validate_sheet(layout, shuffled)
    assert shuffled != glyphs
    return shuffled
