"""Track which Separator clocks can be read through a partially known move."""

from itertools import permutations

from dr2012_model import MAX_SIZE, MIN_SIZE, N
from ft1578_runtime import awake
from md2062_model import Native, literal
from sc2071_est import openings
from sc2071_force import literal as claim_hits, wire as force_wire
from sb2080_build import BUILD, MODELS, check, co_decode, command, cpu, deadline
from sd2065_descent import load_scorer
from sr2070_loop import name, repair

BANDS = (20, 40, 60, 80, 100, 144)
READ_BUDGET = 1500
FORCER_CAP = 12
RANK_LOW, RANK_HIGH = 8, 16


def advance(origins, flag, pull):
    rotated = origins[1:] + origins[:1]
    if flag == 0:
        return rotated
    updated = tuple(None if source is None else rotated[source] for source in pull)
    if flag == 1:
        return updated
    return tuple(a if a == b else None for a, b in zip(rotated, updated, strict=True))


def classify(packet, pull, stop):
    """Use a space slot only when its reset origin is fixed by the known edges.

    Initial card identities come from the noisy supplied deck. The origin
    calculation conditions on the estimated clocks, with both branches kept
    wherever an earlier clock was abstained.
    """
    glyphs, deck, site = (packet[field] for field in ("glyphs", "deck", "space"))
    groups, indices = openings([body[:stop] for body in glyphs])
    states, decisions = [], []
    for group in groups:
        b, t = group[0]
        origins = states[indices[b][t - 1]] if t else tuple(range(len(deck)))
        origin = origins[site]
        flag = None if origin is None else int(deck[origin] == glyphs[b][t])
        states.append(advance(origins, flag, pull))
        decisions.append(flag)
    rows = [[decisions[i] for i in path] for path in indices]
    return dict(states=rows, shared_nodes=len(groups), shared_in_scope=sum(f is not None for f in decisions),
                shared_claims=decisions.count(1))


def tied_witnesses(cards, site):
    """Two same-size legal move shapes with disjoint nonidentity edges."""
    usable = [p for p in range(cards) if p not in (site, (site - 1) % cards)]
    moves = []
    for start in (0, 12):
        move = list(range(cards))
        sites = usable[start:start + 12]
        for a, b in zip(sites[::2], sites[1::2], strict=True):
            move[a], move[b] = b, a
        moves.append(move)
    return moves


def force_band(packet, states, pull):
    """Check which new edges can be supported by the tolerant agreement score.

    A confident claim can be traced using just the partial row under every
    earlier abstention choice. Replay with abstentions skipped is one of
    those choices. That proves the hit count is completion-invariant.
    Record native rankings for the empty row to audit the tie.
    """
    claims = [[t for t, flag in enumerate(body) if flag == 1] for body in states]
    expected = sum(map(len, claims))
    if any(edge is not None for edge in pull):
        return dict(claims=claims, hits=expected, new_edges=[], ambiguity="completion-invariant")

    witnesses = tied_witnesses(len(pull), packet["space"])
    native = BUILD / "sc2071-force"
    options = dict(cap=FORCER_CAP, low=RANK_LOW, high=RANK_HIGH)
    scanned = command([native], input=force_wire(packet, claims, **options), capture_output=True, text=True)
    head, *lines = scanned.stdout.splitlines()
    count, sweeps, capped, runtime = head.split()
    assert int(count) == len(lines)
    ranked = []
    for line in lines:
        hits, votes, width, *row = map(int, line.split())
        assert hits == claim_hits(packet, claims, row) == expected
        ranked.append(dict(hits=hits, votes=votes, width=width, row=row))
    checked = command([native], input=force_wire(packet, claims, scored=witnesses, **options),
                      capture_output=True, text=True)
    hits = list(map(int, checked.stdout.split()))
    assert hits == [expected] * len(witnesses)
    assert all(claim_hits(packet, claims, row) == expected for row in witnesses)
    return dict(claims=claims, hits=expected, new_edges=[], ambiguity="completion-invariant",
                ranks=ranked, sweeps=int(sweeps), capped=bool(int(capped)), cpu_s=float(runtime),
                tied_moves=witnesses, tied_hits=hits)


def bootstrap(packet, *, band_one_only=False, initial_row=None):
    """Advance one band at a time while the clock score exposes new edges."""
    pull = [None] * len(packet["deck"]) if initial_row is None else list(initial_row)
    bands = []
    for right in BANDS:
        check()
        result = classify(packet, pull, right)
        forced = force_band(packet, result["states"], pull)
        bands.append(dict(stop=right, **result, force=forced))
        for slot, source in forced["new_edges"]:
            assert pull[slot] is None or pull[slot] == source
            pull[slot] = source
        if band_one_only or not forced["new_edges"] or all(p is not None for p in pull):
            break
    completed = [pull] if all(p is not None for p in pull) else []
    for move in completed:
        assert sorted(move) == list(range(len(move)))
        assert MIN_SIZE <= sum(i != p for i, p in enumerate(move)) <= MAX_SIZE
    return dict(bands=bands, completed_moves=completed, partial_row=pull)


def resolve_request(generator, program):
    request = next(generator)
    inputs, output, log = (request.stem.with_suffix(f".{s}") for s in ("in", "out", "log"))
    inputs.write_text(request.contents)
    started = cpu()
    with inputs.open() as stdin, output.open("w") as stdout, log.open("w") as stderr:
        command([BUILD / program, *MODELS], timeout=deadline() - 180 - awake(),
                stdin=stdin, stdout=stdout, stderr=stderr)
    try:
        generator.send((dict(out=output, log=log), cpu() - started))
    except StopIteration as result:
        return result.value[0]
    raise AssertionError("Expected exactly one native request")


def repair_and_read(packet, moves, directory, budget=READ_BUDGET):
    """Use the supplied deck for every full move and select by exact S."""
    if not moves:
        return dict(selected=None, named=None, tried=[])
    started = cpu()
    solutions = []
    with Native(load_scorer(BUILD / "em2064-v1.dylib"), packet["glyphs"], N, packet["space"]) as scorer:
        for index, move in enumerate(moves):
            available = (budget - (cpu() - started) - 25) / (len(moves) - index)
            if available <= 0:
                break
            search = repair(scorer, packet, dict(deck=packet["deck"], move=move), available,
                            deadline() - 180, directory / f"repair-{index}")
            result = resolve_request(search, "br2061-v1")
            recount = literal(packet["glyphs"], result["deck"], move, packet["space"])[0]
            assert recount == result["score"]
            solutions.append(result)
    named = None
    ranked = sorted(enumerate(solutions), key=lambda row: row[1]["score"])
    selected = ranked[0][1] if ranked else None
    for index, state in ranked:
        if state["score"] != 0 or budget - (cpu() - started) < 18:
            break
        target = directory / f"naming-{index}"
        target.mkdir(exist_ok=True)
        naming = name(packet, state, 12, deadline() - 180, target / "reader")
        named = resolve_request(naming, "em2064-reader")
        if named:
            plain, stamp = co_decode(packet, named["key"], target)
            assert plain == named["plain"]
            selected, named = state, dict(named, frozen_decode=stamp)
            break
    return dict(selected=selected, named=named, tried=solutions, cpu_s=round(cpu() - started, 6))


def self_test():
    """Exhaustively check every partial-row claim against its completions."""
    deck = [4, 2, 0, 3, 1]
    packet = dict(deck=deck, space=1, glyphs=[[2, 0, 3, 4, 2, 1, 4], [2, 0, 3, 2, 4, 2, 0]])
    rows = list(permutations(range(len(deck))))
    checked = resumed = 0
    for move in rows:
        for count in range(len(deck) + 1):
            partial = tuple(p if i < count else None for i, p in enumerate(move))
            result = classify(packet, partial, 20)
            claims = [[t for t, flag in enumerate(body) if flag == 1] for body in result["states"]]
            resumed += count < len(deck) and any(len(row) > 1 for row in claims)
            for completion in rows:
                if any(a is not None and a != b for a, b in zip(partial, completion, strict=True)):
                    continue
                assert claim_hits(packet, claims, completion) == sum(map(len, claims))
                actual = classify(packet, completion, 20)["states"]
                assert all(a is None or a == b for one, two in zip(result["states"], actual, strict=True)
                           for a, b in zip(one, two, strict=True))
                checked += 1
    assert resumed > 0
    return dict(completion_tests=checked, partial_rows_with_later_claims=resumed)
