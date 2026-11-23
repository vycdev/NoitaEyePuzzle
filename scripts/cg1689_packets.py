"""Allowlisted practice inputs and independent replay diagnostics for step 1689."""

from fm1577_common import ROOT, read, replay
from gp1581_runtime import pin, same_bytes

PRIOR = ROOT / 'results/toprows31_1687_20261123'


def verified(spec):
    path = ROOT / spec['path']
    assert same_bytes(pin(path), spec), path
    return path


def input_specs():
    prior = read(PRIOR / 'FREEZE.json')
    fresh = read(PRIOR / 'STAGE0.json')['fresh_generation']
    paths = prior['paths']
    opened = {}
    for label, full, crop, answer in (
        ('en', paths['en']['plant']['full'], paths['en']['plant']['crop'],
         prior['english_opened_answer']),
        ('fresh_fi', *fresh['worker_inputs'][:2], fresh['answer_commitment']),
    ):
        ranks = read(PRIOR / f'{label.upper()}_RANKS.json')
        opened[label] = dict(full=full, crop=crop, answer=answer, tables=ranks['rank_tables'],
                             rank_receipt=pin(PRIOR / f'{label.upper()}_RANKS.json'),
                             historical_smoothing_seconds=ranks['runner']['awake_seconds'])
    sealed = {tag: {kind: paths['fi'][tag][kind] for kind in ('full', 'crop')}
              for tag in ('plant', 'shuffle')}
    assert sealed['plant']['crop']['sha256'] == sealed['shuffle']['crop']['sha256']
    return opened, sealed, prior['sealed_finnish_answer_commitment']


def opened_key(label, spec):
    data = read(verified(spec['answer']))
    return data['certificate'] if label == 'en' else data


def validate_packet(full, crop):
    assert (full['n'], full['a']) == (31, 27)
    assert full['sites'] == [31 * x // 27 for x in range(27)]
    assert len(full['ciphertext']) == len(crop['ciphertext']) == 9
    assert sum(map(len, full['ciphertext'])) == 1027
    assert sum(map(len, crop['crib'])) == 899
    for key in ('n', 'a', 'sites', 'names', 'moves'):
        assert full[key] == crop[key]
    for text, cipher, given, prefix in zip(full['crib'], full['ciphertext'],
                                           crop['crib'], crop['ciphertext'], strict=True):
        assert given and None not in given and len(prefix) == len(given)
        assert text == given + [None] * (len(cipher) - len(given))
        assert cipher[:len(prefix)] == prefix


def visited_slots(packet, key):
    """Trace each emitted glyph back through its actual move arcs to reset."""
    n = packet['n']
    visited = [set() for _ in range(packet['a'])]
    reset = set()
    traces = 0
    for text, cipher in zip(key['plaintext'], packet['ciphertext'], strict=True):
        for t, (letter, glyph) in enumerate(zip(text, cipher, strict=True)):
            site = packet['sites'][letter]
            for prior in reversed(text[:t]):
                visited[prior].add(site)
                site = (key['T'][prior][site] + 1) % n
                traces += 1
            assert key['q'][site] == glyph
            reset.add(site)
    return visited, reset, traces


def equivalent_ranks(packet, crop, key, tables):
    import numpy as np
    from tr1687_rank import measure, scores

    assert replay(packet, key, 'W4') == 9
    visited, reset, traces = visited_slots(packet, key)
    with np.load(tables) as arrays:
        weights, masks = arrays['weights'], arrays['mask']
    ordinary = measure(weights, masks, key, crop)
    rows = {}
    for entry in ordinary:
        x, rank = entry['row'], entry['rank']
        if not entry['used'] or rank == 1:
            continue
        menu, values = scores(weights[x], masks[x])
        slots = sorted(visited[x])
        eligible = np.flatnonzero(np.isfinite(values))
        order = eligible[np.argsort(-values[eligible], kind='stable')]
        agree = (menu[order][:, slots] == np.asarray(key['T'][x])[slots]).all(axis=1)
        best = int(np.flatnonzero(agree)[0]) + 1
        assert best <= rank
        alternative = {**key, 'T': key['T'].copy()}
        alternative['T'][x] = menu[order[best - 1]].tolist()
        assert replay(packet, alternative, 'W4') == 9
        rows[str(x)] = dict(plain_rank=rank, equivalent_rank=best, visited_slots=slots,
                            legal_equivalent_moves=int(agree.sum()))
    return dict(rows=rows, full_replays=9, emission_path_arcs=traces,
                visited_reset_slots=sorted(reset))


def grade(packet, candidate, answer):
    if candidate is None:
        return None
    assert replay(packet, candidate, 'W4') == replay(packet, answer, 'W4') == 9
    visited, reset, _ = visited_slots(packet, answer)
    used = sorted({x for body in answer['plaintext'] for x in body[:-1]})
    row_differences = {
        x: [i for i, (got, want) in enumerate(zip(candidate['T'][x], answer['T'][x],
                                                strict=True)) if got != want]
        for x in range(packet['a']) if candidate['T'][x] != answer['T'][x]
    }
    reset_differences = [i for i, (got, want) in enumerate(zip(candidate['q'], answer['q'],
                                                             strict=True)) if got != want]
    wrong_arcs = {x: sorted(visited[x].intersection(sites)) for x, sites in row_differences.items()
                  if visited[x].intersection(sites)}
    text = candidate['plaintext']
    return dict(exact_plaintext=text == answer['plaintext'], exact_reencryptions=9,
                correct_letters=sum(got == want
                                    for body, expected in zip(text, answer['plaintext'], strict=True)
                                    for got, want in zip(body, expected, strict=True)),
                used_rows=len(used), different_used_rows=[x for x in used if x in row_differences],
                differences_by_row=row_differences, reset_differences=reset_differences,
                differences_on_visited_arcs=wrong_arcs,
                differences_on_visited_reset=sorted(reset.intersection(reset_differences)),
                differences_only_unvisited=not wrong_arcs and not reset.intersection(reset_differences))
