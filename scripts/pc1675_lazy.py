"""Recover hidden practice letters with exact, on-demand move completion."""

from collections import Counter
from functools import lru_cache
from itertools import product

from pc1675_classes import dense, legal_domains, row_options
from pc1675_profile import selected_observations


@lru_cache(maxsize=16384)
def completion(masks):
    return next(row_options(masks), None)


def lazy_keys(case, crop, root, key, guard, counts=None, expand=False):
    """Branch only when the target card needs an unconstrained push entry."""
    n, a = case.n, case.a
    q = key["q"]
    masks = selected_observations(crop, q, key["T"])
    legal = [legal_domains(n, case.readers, x, root["root_domains"][x*n:(x+1)*n]) for x in range(a)]
    pulls = [tuple(1 << old if observed & (1 << target) else domain[target]
                   for target, old in enumerate(row))
             for observed, domain, row in zip(masks, legal, key["T"], strict=True)]
    pushes = [{(old + 1) % n: target for target, old in enumerate(row)
               if observed & (1 << target)}
              for observed, row in zip(masks, key["T"], strict=True)]
    ready = [None] * a
    for x in range(a):
        # A root-fixed or fully observed row needs no completion search.
        if all(mask.bit_count() == 1 for mask in pulls[x]):
            ready[x] = [mask.bit_length() - 1 for mask in pulls[x]]
            pushes[x] = {(old + 1) % n: target for target, old in enumerate(ready[x])}
    assert all(ready[x] is not None or completion(pulls[x]) is not None for x in range(a))
    origin = [q.index(card) for card in range(n)]
    reader = {site: letter for letter, site in enumerate(case.readers)}
    text = [list(line) for line in crop.crib]
    targets = []
    for b, (line, prefix) in enumerate(zip(case.ciphertext, crop.crib, strict=True)):
        previous = {}
        for t, card in enumerate(line):
            if t >= len(prefix):
                targets.append((b, t, card, previous.get(card, -1)))
            previous[card] = t
    if counts is None:
        counts = Counter()

    def finish():
        counts["lazy_leaves"] += 1
        guard()
        if not expand:
            rows = [row if row is not None else dense(n, completion(domain))
                    for row, domain in zip(ready, pulls, strict=True)]
            yield dict(q=q, T=rows, plaintext=[line[:] for line in text])
            return
        options = [([row] if row is not None else (dense(n, r) for r in row_options(domain)))
                   for row, domain in zip(ready, pulls, strict=True)]
        for rows in product(*options):
            yield dict(q=q, T=list(rows), plaintext=[line[:] for line in text])

    def walk(event, step=None, slot=None):
        counts["lazy_calls"] += 1
        guard()
        if event == len(targets):
            yield from finish()
            return
        b, t, card, last = targets[event]
        line = text[b]
        if step is None:
            step = max(0, last)
            slot = origin[card] if last < 0 else case.readers[line[last]]
        while step < t:
            x = line[step]
            following = pushes[x].get(slot)
            if following is not None:
                slot = following
                step += 1
                continue
            old = (slot - 1) % n
            old_mask = 1 << old
            domain = pulls[x]
            for target in (old, *range(old), *range(old + 1, n)):
                if not domain[target] & old_mask:
                    continue
                counts["completion_trials"] += 1
                if counts["completion_trials"] % 256 == 0:
                    guard()
                restricted = domain[:target] + (old_mask,) + domain[target+1:]
                if completion(restricted) is None:
                    continue
                pulls[x] = restricted
                pushes[x][slot] = target
                try:
                    yield from walk(event, step + 1, target)
                finally:
                    del pushes[x][slot]
                    pulls[x] = domain
            return
        letter = reader.get(slot)
        if letter is not None:
            assert len(line) == t
            line.append(letter)
            try:
                yield from walk(event + 1)
            finally:
                line.pop()
        else:
            counts["nonreader_paths"] += 1

    yield from walk(0)
