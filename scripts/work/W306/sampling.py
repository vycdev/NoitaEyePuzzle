"""Directed Euler controls on the post-opening part of a W306 panel."""

from collections import Counter, defaultdict


def euler_reorder(body, rng, protected=24, require_no_doubles=True):
    suffix = body[protected:]
    outgoing = defaultdict(list)
    for previous, following in zip(suffix, suffix[1:]):
        outgoing[previous].append(following)
    for destinations in outgoing.values():
        rng.shuffle(destinations)

    trail, stack = [], [suffix[0]]
    while stack:
        choices = outgoing[stack[-1]]
        if choices:
            stack.append(choices.pop())
        else:
            trail.append(stack.pop())

    new_suffix = tuple(reversed(trail))
    assert len(new_suffix) == len(suffix)
    assert (new_suffix[0], new_suffix[-1]) == (suffix[0], suffix[-1])
    assert Counter(new_suffix) == Counter(suffix)
    assert Counter(zip(new_suffix, new_suffix[1:])) == Counter(zip(suffix, suffix[1:]))
    result = body[:protected] + new_suffix
    assert result[:protected] == body[:protected]
    if require_no_doubles:
        assert all(a != b for a, b in zip(result, result[1:]))
    return result
