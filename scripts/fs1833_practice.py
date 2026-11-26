"""Pinned synthetic Noita decks and exact historical control replay."""

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from urllib.request import urlopen

from fs1833_frame import N, NAMES, ROOT, WORK, digest

OLD = ROOT / 'results/framesum_1831_20261126'
FRAME = 'results/commtrim_1761_20261125/PROTOCOL.json'
NOADJ = 'results/noadj_1775_20261125/PROTOCOL.json'
SEED_RULE = 'unsigned big-endian first 64 bits of SHA-256 of framesum2_1833/v1/{label}'


def seed(label, legacy=False):
    namespace = 'framesum_1831/v1' if legacy else 'framesum2_1833/v1'
    return int.from_bytes(sha256(f'{namespace}/{label}'.encode()).digest()[:8], 'big')


def available_books(specs):
    """Check the exact archived raw and normalized public text hashes."""
    from nj1775_run import parse_body

    result = {}
    for spec in specs.values():
        pinned = spec['raw']
        relative = Path(pinned['path'])
        assert relative == Path('generated/noadj_1775/sources') / f"pg{spec['id']}.txt"
        source = next((root / relative for root in (ROOT, *(Path.home() / 'code' / name
                       for name in ('NoitaEyePuzzle', *(f'NoitaEyePuzzle-lane{i}' for i in range(2, 16)))))
                       if (root / relative).is_file()), WORK / relative.name)
        if not source.is_file():
            WORK.mkdir(exist_ok=True)
            with urlopen(spec['fetch_url'], timeout=20) as response:
                payload = response.read(pinned['bytes'] + 1)
            assert (len(payload), digest(payload)) == (pinned['bytes'], pinned['sha256'])
            source.write_bytes(payload)
        payload = source.read_bytes()
        assert (len(payload), digest(payload)) == (pinned['bytes'], pinned['sha256'])
        _, plain = parse_body(payload.decode('utf-8-sig'))
        assert (len(plain), digest(plain.encode())) == (spec['normalized_chars'], spec['normalized_sha256'])
        result[spec['id']] = plain
    return result


@dataclass
class Draw:
    language: str
    law: str
    book: int
    first: list
    last: list
    bodies: list
    doubles: int

    def packet(self):
        return bytes(self.first) + bytes(self.last) + b''.join(map(bytes, self.bodies))


def practice_factory(specs):
    from el1774_model import Practice
    from nj1775_model import bank, practice_draw, separated

    assert specs == json.loads((ROOT / NOADJ).read_text())['books']
    practice = Practice(json.loads((ROOT / FRAME).read_text())['framing'], available_books(specs))

    def draw(ordinal, legacy=False):
        language = ('en', 'fi')[ordinal % 2]
        law = ('L1249', 'W4')[ordinal // 2 % 2]
        book = specs[f'{language}{ordinal // 4 % 2}']
        label = f'null/{ordinal}'
        text, _ = practice.source(book, seed(f'{label}/source', legacy))
        readers = bank('no-adjacent', seed(f'{label}/bank', legacy))
        assert len(readers) == 27 and separated(readers, N)
        stats, cipher = practice_draw(practice, text, law, readers, seed(f'{label}/key', legacy), audit=True)
        first, last = [Random(seed(f'{label}/{target}', legacy)).sample(range(N), len(NAMES))
                       for target in ('first', 'last')]
        return Draw(language, law, book['id'], first, last, cipher, stats['doubles'])

    return draw


def old_definition(identifier):
    from fs1831_menu import menu

    return menu()[int(identifier[1:]) - 1].metadata()


def old_false_hits(draw):
    """Replay both old tiers over the full original menu on a legacy packet."""
    import numpy as np
    from fs1831_menu import BARS, evaluate, menu, predict
    from fs1831_verify import scalar, scalar_matches

    predicted = predict(draw.bodies)
    scores, _ = evaluate(predicted, draw.first, draw.last)
    hits = {}
    replays = []
    for tier, bar in BARS.items():
        hits[tier] = []
        for i in np.flatnonzero(scores[tier] >= bar):
            identifier = f'F{i + 1:05}'
            hits[tier].append(identifier)
            formula = menu()[i]
            values = scalar(formula, draw.bodies)
            assert values == predicted[i].tolist()
            actual = getattr(draw, formula.target)
            offsets = [None] if tier == 'plain' else range(formula.modulus)
            matches = {str(x): scalar_matches(formula, values, actual, x) for x in offsets}
            k = int(scores[tier][i])
            assert max(map(len, matches.values())) == k
            replays.append(dict(id=identifier, definition=formula.metadata(), tier=tier, score=k,
                                predictions=values, targets=actual,
                                matches={x: m for x, m in matches.items() if len(m) == k}))
    return dict(hits=hits, rows=replays, packet_sha256=digest(draw.packet()))
