"""Literal finite controls and replay of lazy contradiction witnesses."""

from itertools import permutations, product
from random import Random
from time import process_time

from p61851_checks import literal
from pf1855_solver import Arcs, first_menu, search
from wd1806_oracle import inverse


def verify_reason(packet, reset, reason, row=None, width=6, refuter=None):
    text, glyphs, sites = packet["crib"], packet["ciphertext"], packet["sites"]
    n = packet["n"]
    held = dict(packet["moves"]) | dict(reason["opened"])
    kind = reason["kind"]
    if kind == "global_query":
        assert refuter is not None and row == reason["row"]
        assert refuter.refutes(reason["opened"], row, reason["arcs"], reason["choice"], exact=True)
        return
    if kind == "global_history":
        a, b = reason["messages"]
        i = reason["clock"]
        assert text[a][:i] == text[b][:i] == list(reason["updates"])
        readers = [sites[text[m][i]] for m in (a, b)]
        observed = [glyphs[m][i] for m in (a, b)]
        if reason.get("glyph") is not None:
            assert observed == [reason["glyph"]] * 2 and readers == reason["sites"]
            assert readers[0] != readers[1]
        else:
            assert readers == [reason["site"]] * 2 and observed == reason["glyphs"]
            assert observed[0] != observed[1]
        return
    if kind == "full_replay":
        m, i = reason["message"], reason["clock"]
        assert literal(text[m], reset, sites, held)[i] != glyphs[m][i]
        return

    m, previous, end, glyph = reason["witness"]
    assert glyphs[m][end] == glyph
    if previous >= 0:
        assert glyphs[m][previous] == glyph
    start = max(previous, 0)
    src = reset.index(glyph) if previous < 0 else sites[text[m][previous]]
    dest = sites[text[m][end]]
    fixed_push = {x: inverse(pull) for x, pull in held.items()}

    if "required_arc" not in reason:
        for x in text[m][start:end]:
            src = fixed_push[x][(src - 1) % n]
        assert src == reason["actual"] and dest == reason["expected"] and src != dest
        return

    arcs = Arcs(n, width)
    for source, target in reason["arcs"]:
        arcs = arcs.extend(source, target)
        assert arcs is not None
    active = [i for i in range(start, end) if text[m][i] == row]
    left, right = start, end
    first, last = 0, len(active) - 1
    while first < last:
        event = active[first]
        for x in text[m][left:event]:
            src = fixed_push[x][(src - 1) % n]
        src = (src - 1) % n
        if src not in arcs.push:
            break
        src = arcs.push[src]
        left = event + 1
        first += 1
    else:
        for x in text[m][left:active[first]]:
            src = fixed_push[x][(src - 1) % n]
        src = (src - 1) % n
    while first < last:
        event = active[last]
        for x in reversed(text[m][event + 1:right]):
            dest = (held[x][dest] + 1) % n
        if dest not in arcs.pull:
            break
        dest = (arcs.pull[dest] + 1) % n
        right = event
        last -= 1
    else:
        for x in reversed(text[m][active[last] + 1:right]):
            dest = (held[x][dest] + 1) % n
    assert first == last and (src, dest) == tuple(reason["required_arc"])
    assert arcs.extend(src, dest) is None


def literal_matches(text, glyphs, reset, sites, rows, cut):
    deck = reset[:]
    for i in range(cut):
        row = text[i]
        if deck[sites[row]] != glyphs[i]:
            return False
        if i + 1 < cut:
            deck = deck[1:] + deck[:1]
            deck = [deck[source] for source in rows[row]]
    return True


def finite_checks(stop):
    rng = Random(18510001)
    results = []
    for n in range(6, 11):
        menus = [row for row in permutations(range(n))
                 if sum(site != src for site, src in enumerate(row)) <= 6]
        for case in range(7):
            reset = rng.sample(range(n), n)
            sites = rng.sample(range(n), 3)
            unknown = [1, 2] if case in (1, 4) else [1]
            rows = [list(range(n)), rng.choice(menus), rng.choice(menus)]
            texts = [[i] * (2 if case == 0 else 3 * n) for i in unknown]
            if case != 0:
                texts += [[rng.randrange(3) for _ in range(n * 2)] for _ in range(3)]
            ciphertext = [literal(text, reset, sites, rows) for text in texts]
            if case == 6:
                ciphertext[0][0] = (ciphertext[0][0] + 1) % n
            fixed = {i: row for i, row in enumerate(rows) if i not in unknown}
            packet = dict(n=n, a=3, sites=sites, crib=texts, ciphertext=ciphertext, moves=list(fixed.items()))
            candidates = []
            menu = first_menu(packet, reset, unknown, stop, candidates.append)
            assert menu["status"] == "EXACT_MENU"

            row = menu["row"]
            opened = set(fixed) | {row}
            cuts = [next((i + 1 for i, x in enumerate(text) if x not in opened), len(text))
                    for text in texts]
            expected_menu = {move for move in menus
                             if all(literal_matches(text, glyphs, reset, sites, fixed | {row: move}, cut)
                                    for text, glyphs, cut in zip(texts, ciphertext, cuts, strict=True))}
            obtained_menu = []
            for group in candidates:
                arcs = Arcs(n, 6)
                for src, dest in group["arcs"]:
                    arcs = arcs.extend(src, dest)
                moves = list(arcs.completions(lambda: None))
                assert group["count"] == len(moves)
                for rank in {0, len(moves) // 2, len(moves) - 1}:
                    assert arcs.rank(moves[rank]) == rank
                obtained_menu.extend(tuple(inverse(push)) for push in moves)
            assert len(obtained_menu) == menu["count"] == len(expected_menu)
            assert set(obtained_menu) == expected_menu

            options = [[move for move in menus
                        if literal_matches(texts[i], ciphertext[i], reset, sites, {row: move}, len(texts[i]))]
                       for i, row in enumerate(unknown)]
            expected = set()
            for choices in product(*options):
                table = fixed | dict(zip(unknown, choices, strict=True))
                if all(literal_matches(text, glyphs, reset, sites, table, len(text))
                       for text, glyphs in zip(texts, ciphertext, strict=True)):
                    expected.add(tuple(choices))
            obtained = []

            def capture(solution):
                table = dict(solution)
                obtained.append(tuple(tuple(table[row]) for row in unknown))

            state = search(packet, reset, unknown, stop, lambda _: None, emit=capture,
                           whole_message_refutations=True)
            assert state["status"] == "ENUMERATED"
            assert len(obtained) == len(expected) and set(obtained) == expected, (n, case, state)
            from pf1855_refute import Refuter

            refuter = None
            try:
                for reason in state["lazy_refutations"]["samples"]:
                    depth = reason["level"]
                    target = state["order"][depth] if depth < len(unknown) else None
                    if reason["kind"] == "global_query" and refuter is None:
                        refuter = Refuter(packet, reset, state["order"], stop)
                    verify_reason(packet, reset, reason, target, refuter=refuter)
            finally:
                if refuter:
                    refuter.close()
            results.append(dict(cards=n, case=case, menu=len(expected_menu), exact_keys=len(expected),
                                refutations=state["lazy_refutations"]["count"]))
            assert process_time() < stop
    return dict(status="PASS", exact_sets=len(results), seed=18510001, cases=results,
                multi_key_cases=sum(case["exact_keys"] > 1 for case in results),
                total_refutations=sum(case["refutations"] for case in results))
