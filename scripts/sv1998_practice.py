"""Supplied-value-reset practice sheets and a physical rotation/framing audit."""

from collections import Counter
from hashlib import sha256
from random import Random

from cd1917_intake import encode as independent_encrypt
from el1774_model import paired_moves, universal_no_double
from fm1577_common import decrypt, encrypt
from nj1775_model import separated
from ra1941_practice import shuffle_match
from sz1996_practice import N, SPACE, Practice, corpora, digest, geometry
from ws1993_cases import separator_key

from sv1998_stat import orders


def seed(label):
    return int.from_bytes(sha256(f"sv1998-v1/{label}".encode()).digest(), "big")


def physical_audit(plain, glyphs, reset, rows, readers, advance):
    """Push glyphs on the physical deck and verify untouched-card coordinates."""
    inverse = [reset.index(glyph) for glyph in range(N)]
    sites = [site * advance % N for site in readers]
    bank = {site: rank for rank, site in enumerate(sites)}
    pushes = []
    for row in rows:
        push = [None] * N
        for dst, src in enumerate(row):
            push[(src + 1) * advance % N] = dst * advance % N
        pushes.append(push)
    checked, one_space, space_events = 0, 0, 0
    for body, line in zip(plain, glyphs, strict=True):
        positions, touched, spaces = inverse.copy(), set(), 0
        for t, (letter, glyph) in enumerate(zip(body, line, strict=True)):
            position = positions[glyph]
            assert bank[position] == letter
            if glyph not in touched:
                assert (inverse[glyph] - advance * t) % N == position
                checked += 1
                one_space += spaces == 1
            push = pushes[letter]
            if letter == SPACE:
                previous = len(touched)
                touched.update(g for g, pos in enumerate(positions) if push[pos] != (pos - advance) % N)
                if spaces == 0:
                    assert previous == 0 and len(touched) == sum(i != s for i, s in enumerate(rows[SPACE]))
                spaces += 1
                space_events += 1
            positions = [push[pos] for pos in positions]
    return dict(untouched_checks=checked, after_one_space=one_space, spaces=space_events)


def unframe(upper_lower_pairs):
    cells, glyphs = [], []
    for r, (upper, lower) in enumerate(upper_lower_pairs):
        used_upper, used_lower = set(), set()
        for c in range(0, len(upper), 3):
            locations = [((2*r, c), (2*r, c+1), (2*r+1, c))]
            digits = [(upper[c], upper[c+1], lower[c])]
            used_upper.update((c, c+1))
            used_lower.add(c)
            if c + 2 < len(upper):
                locations.append(((2*r+1, c+2), (2*r+1, c+1), (2*r, c+2)))
                digits.append((lower[c+2], lower[c+1], upper[c+2]))
                used_upper.add(c+2)
                used_lower.update((c+1, c+2))
            cells.extend(locations)
            glyphs.extend(25*a + 5*b + d for a, b, d in digits)
        assert len(used_upper) == len(upper) and len(used_lower) == len(lower)
    return glyphs, cells


def practice_frame(body, header):
    glyphs = [header, *body]
    upper, lower = [], []
    for at in range(0, len(glyphs), 2):
        g = glyphs[at]
        a, b, d = g // 25, g // 5 % 5, g % 5
        upper.extend((a, b))
        lower.append(d)
        if at + 1 < len(glyphs):
            h = glyphs[at + 1]
            upper.append(h % 5)
            lower.extend((h // 5 % 5, h // 25))
    rebuilt, cells = unframe([(upper, lower)])
    assert rebuilt[0] == header and rebuilt[1:] == body
    assert len({p for cell in cells for p in cell}) == 3 * len(glyphs)
    return rebuilt[1:]


class Sheets(Practice):
    def draw(self, label, language, size, *, ordered, audit=False):
        self.check()
        corpus = corpora(self.phase)[language]
        plain, offsets, source_retry = self.source_factory.source(corpus, label, self.check)
        source_hash = digest(plain)
        assert source_hash not in self.seen_sources
        self.seen_sources.add(source_hash)
        advance = Random(seed(f"{label}/advance")).randrange(1, N)
        order = Random(seed(f"{label}/order")).randrange(720) if ordered else None
        for rejected in range(1000):
            self.check()
            random_reset, rows, readers = separator_key(
                seed(f"{label}/bank"), seed(f"{label}/move/{rejected}"), size
            )
            if universal_no_double(rows[SPACE], SPACE, readers):
                break
        else:
            raise RuntimeError("Space-row draw hit its rejection cap")
        assert all(row == list(range(N)) for row in rows[:SPACE])
        assert sum(i != j for i, j in enumerate(rows[SPACE])) == size
        assert separated(readers, N)
        if ordered:
            physical_reset = orders()[1][order].tolist()
        else:
            # Independent of the bank and space-move rejection count.
            physical_reset = Random(seed(f"{label}/reset")).sample(range(N), N)
        assert sorted(random_reset) == list(range(N))
        reset = [physical_reset[(advance * i) % N] for i in range(N)]
        cipher = self.encode(plain, reset, rows, readers, independent=audit)
        assert encrypt(decrypt(cipher, reset, rows, readers), reset, rows, readers) == cipher
        record = dict(label=label, language=language, size=size, order=order, advance=advance,
                      source_sha256=source_hash, source_offsets=offsets, source_retry=source_retry,
                      move_rejections=rejected, key_sha256=digest([physical_reset, rows, readers, advance]),
                      glyph_sha256=digest(cipher))
        if audit:
            record.update(physical_audit(plain, cipher, physical_reset, rows, readers, advance))
            assert independent_encrypt(readers, reset, rows, plain) == cipher
            assert [practice_frame(row, h) for row, h in zip(
                cipher, geometry()["headers"], strict=True
            )] == cipher
        return cipher, record, (plain, reset, readers)

    def shuffle(self, label, cipher):
        shuffled, attempts = shuffle_match(
            cipher, (), self.source_factory.forks, seed(f"{label}/shuffle")
        )
        self.validate(shuffled)
        assert all(Counter(a) == Counter(b) for a, b in zip(cipher, shuffled, strict=True))
        return shuffled, dict(shuffle_attempts=attempts)

    def control(self, label, law, parent):
        plain, reset, readers = parent
        _, _, rows, _, rejected = paired_moves(law, readers, readers, seed(f"{label}/{law}"), self.check)
        cipher = self.encode(plain, reset, rows, readers)
        assert encrypt(decrypt(cipher, reset, rows, readers), reset, rows, readers) == cipher
        return cipher, dict(move_rejections=rejected, key_sha256=digest([reset, rows, readers]))
