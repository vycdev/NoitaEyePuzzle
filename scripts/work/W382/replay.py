"""First-occurrence and literal re-encryption oracle, using the CSV carrier."""

from itertools import zip_longest

from screen import MIN_FORECASTS, Trial


def first_occurrences(values):
    seen = {}
    return tuple(seen.setdefault(value, i) for i, value in enumerate(values))


def replay(first, second, window, csv_bodies, heads):
    site = window.site
    raw = csv_bodies[site.panel]
    stop_first = site.start + len(first)
    start_second = stop_first + window.gap
    stop_second = start_second + len(second)
    full = raw[site.start:stop_second]
    mask = (True,) * len(first) + (False,) * window.gap + (True,) * len(second)
    glyphs = tuple(glyph for glyph, is_text in zip(full, mask) if is_text)
    assert len(full) == len(mask)
    assert full == window.first + window.skipped + window.second

    text = first + second
    source_first = first_occurrences(text)
    glyph_first = first_occurrences(glyphs)
    prefix = len(text)
    clash = ()
    for i, (source_index, glyph_index) in enumerate(zip(source_first, glyph_first)):
        if source_index != glyph_index:
            prefix = i
            clash = ((source_index, i, "forward") if source_index < i else
                     (glyph_index, i, "inverse"))
            break
    bindings = tuple((i, text[i], glyphs[i]) for i in range(prefix) if source_first[i] == i)
    assert tuple(glyphs[source_first[i]] for i in range(prefix)) == glyphs[:prefix]
    assert "".join(text[glyph_first[i]] for i in range(prefix)) == text[:prefix]
    if prefix < len(first):
        return Trial(clash, bindings, (), (), (0, 0, prefix))

    forecasts = tuple((i - len(first), text[i], glyphs[source_first[i]], glyphs[i])
                      for i in range(len(first), len(text)) if source_first[i] < len(first))
    correct = sum(expected == actual for _, _, expected, actual in forecasts)
    if clash:
        return Trial(clash, bindings, forecasts, (), (1, correct, prefix))

    # Restore the observed pass-through symbols between the re-encrypted fields.
    encoded = tuple(glyphs[source_first[i]] for i in range(len(text)))
    assert encoded[:len(first)] + full[len(first):len(first) + window.gap] + encoded[len(first):] == full
    confirmations = []
    for other in heads:
        if other.panel == site.panel or other.start_class != site.start_class:
            continue
        other_glyphs = csv_bodies[other.panel][other.start:other.start + len(first)]
        assert other_glyphs == heads[other]
        conflict = ()
        for i, (a, b) in enumerate(zip_longest(encoded[:len(first)], other_glyphs)):
            if a != b:
                conflict = (i, a, b)
                break
        confirmations.append((other, conflict))
    stage = 3 if correct >= MIN_FORECASTS and any(not difference for _, difference in confirmations) else 2
    return Trial((), bindings, forecasts, tuple(confirmations), (stage, correct, prefix))


def audit_menu(sites, active, omitted, bodies, lengths, gaps):
    n, m = lengths
    actual = {(window.site, window.gap) for window in active}
    assert len(actual) == len(active)
    excess = set(omitted)
    assert len(excess) == len(omitted)
    assert not actual & excess
    assert actual | excess == {(site, gap) for gap in gaps for site in sites}
    for site, gap in actual | excess:
        trimmed = bodies[site.panel][site.start:]
        assert ((site, gap) in actual) == (len(trimmed) >= n + m + gap)
