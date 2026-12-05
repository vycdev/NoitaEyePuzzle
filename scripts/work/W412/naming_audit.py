"""Recompute both frozen naming scores over the one-swap neighborhood."""
from itertools import combinations
from struct import unpack_from
from time import process_time

from audit import independent_replay
from cohort import RESULTS, WORK
from ft1578_runtime import ROOT, pin, read, verify, write
from run import WIDTHS, utc

ALPHABET = 'abcdefghijklmnopqrstuvwxyz '
CONTEXTS = 28**3
ENTRIES = CONTEXTS*27
TOLERANCE = 1e-6


def score(body_rows, table, a=None, b=None):
    total = 0.
    for row in body_rows:
        context = CONTEXTS - 1
        for letter in row:
            if letter == a:
                letter = b
            elif letter == b:
                letter = a
            total += table[context*27 + letter]
            context = (context*28 + letter) % CONTEXTS
    return total


def transpose(text, a, b):
    rename = list(range(27))
    rename[a], rename[b] = rename[b], rename[a]
    return [[rename[cell] for cell in row] for row in text]


def main():
    started = process_time()
    grades = read(RESULTS/'grades.json')['grades']
    truth = read(WORK/'reveal.json')['truth']
    model_receipt = read(RESULTS/'native_build.json')['models']
    tables = [unpack_from(f'<{ENTRIES}f', (ROOT/verify(pin_data)['path']).read_bytes())
              for pin_data in model_receipt]
    names = [name for name in ('en', 'fi')]
    swaps = [*combinations(range(26), 2)]
    receipt = {}
    for ticket, row in grades.items():
        trial = row['early']
        if not (row['arm'] == 'plant' and trial.get('residual_differences')):
            continue
        folder = WORK/'tickets'/ticket/'early'/f'handoff-{trial["selected_at"]:02}'
        selected = read(folder/'audit.json')['legal_key']
        text = selected['plaintext']
        goal = truth[ticket]['plain']
        packet = read(folder.parent/'packet.json')
        language = int([line.split() for line in (folder/'naming.out').read_text().splitlines()
                        if line.startswith('exact ')][-1][2])
        selected_scores = [score(text, table) for table in tables]
        planted_scores = [score(goal, table) for table in tables]
        assert abs(selected_scores[language] - selected['score']) < TOLERANCE
        scored = [(key, [score(text, table, *key) for table in tables]) for key in swaps]
        winner, winner_scores = max(scored + [((None,None), selected_scores)], key=lambda r:max(r[1]))
        inv = {frozenset(pair[2:4]) for pair in trial['residual_differences']}
        one_swap_restore = None
        if len(inv) == 1 and len(next(iter(inv))) == 2:
            a,b = sorted(next(iter(inv)))
            if b < 26 and transpose(text,a,b) == goal:
                one_swap_restore = [ALPHABET[a], ALPHABET[b]]
                sites = selected['key']['sites'][:]
                sites[a], sites[b] = sites[b], sites[a]
                assert independent_replay(selected['key'] | {'sites':sites}, goal, packet['glyphs'], WIDTHS) == 1027
        if winner[0] is not None:
            a,b = winner
            sites = selected['key']['sites'][:]
            sites[a], sites[b] = sites[b], sites[a]
            assert independent_replay(selected['key'] | {'sites':sites}, transpose(text,a,b),
                                      packet['glyphs'], WIDTHS) == 1027
        delta = max(selected_scores)-max(planted_scores)
        conclusion = ('SELECTED_PREFERRED' if delta > TOLERANCE else
                      'TIED' if delta >= -TOLERANCE else
                      'PLANTED_PREFERRED_IN_MENU' if one_swap_restore else 'PLANTED_PREFERRED_OUTSIDE_SCOPE')
        receipt[ticket] = dict(group=row['group'], selected=selected_scores, planted=planted_scores,
                               native_language=names[language], native_score=selected['score'],
                               selected_minus_planted=delta, conclusion=conclusion,
                               restoring_swap=one_swap_restore,
                               menu_best=[ALPHABET[i] if i is not None else None for i in winner],
                               menu_best_scores=winner_scores)
    write(RESULTS/'naming.json', dict(utc=utc(), script=pin(ROOT/'scripts/work/W412/naming_audit.py'),
                                     preregistration=pin(RESULTS/'naming_protocol.md'),
                                     comparisons_per_offer=326, languages=names, cases=receipt,
                                     cpu_s=process_time()-started))


if __name__ == '__main__':
    main()
