"""Certify particular move edges under a supplied support and space schedule."""

from wm2068_build import OUT, ROOT, check, checkpoint, environment, read, verify, WORK
from dr2012_model import N, SPACE, encrypt, legal, make_key
from md2062_model import distance, literal, support
from wm2068_run import STARTERS


def groups(edges, current_spaces):
    parent = {cell: cell for cell in current_spaces}

    def root(cell):
        parent.setdefault(cell, cell)
        while cell != parent[cell]:
            parent[cell] = parent[parent[cell]]
            cell = parent[cell]
        return cell

    for a, b in edges:
        i, j = root(tuple(a)), root(tuple(b))
        parent[i] = j
    return {cell: root(cell) for cell in parent}


def propagate(glyphs, supplied, space, active, events, ties, error_limit, anchor_count=None):
    """When forward and backward paths first become unknown at the same
    event, the two local slots force one edge of the move. A complete path
    fixes its opposite endpoint. The partial maps always remain injective.
    """
    anchors = [(body, clock - 1) for body, clocks in enumerate(events) for clock in clocks[:anchor_count]]
    cells = groups(ties, anchors)
    reader = {cells[cell]: space for cell in anchors}
    relevant = [(body, clock, glyphs[body][clock], group,
                 tuple(t for t in events[body] if t <= clock))
                for (body, clock), group in sorted(cells.items())]
    origin = {g: p for p, g in enumerate(supplied)} if error_limit == 0 else {}
    provided = {g: p for p, g in enumerate(supplied)}
    push, pull = {}, {}
    occupied = set(origin.values())
    inferred = {}

    def walk(pos, clocks, mapping):
        for clock in clocks:
            local = (pos - clock) % N
            if local not in active:
                continue
            if local not in mapping:
                return None, (clock, local)
            pos = (mapping[local] + clock) % N
        return pos, None

    def fix_origin(glyph, place):
        assert place not in occupied
        origin[glyph] = place
        occupied.add(place)

    while True:
        check()
        before = len(origin), len(reader), len(push)
        for body, t, g, group, clocks in relevant:
            if g in origin:
                pos, first = walk(origin[g], clocks, push)
                if first is None:
                    at = (pos - t) % N
                    assert group not in reader or reader[group] == at
                    reader[group] = at
                    continue
            else:
                first = None
            if group not in reader:
                continue
            pos, last = walk((reader[group] + t) % N, reversed(clocks), pull)
            if last is None:
                if g in origin:
                    assert origin[g] == pos
                else:
                    fix_origin(g, pos)
            elif first is not None and first[0] == last[0]:
                src, dst = first[1], last[1]
                assert src != dst and src not in push and dst not in pull
                push[src], pull[dst] = dst, src
                inferred[src] = dict(destination=dst, body=body, read_clock=t,
                                     space_clock=first[0] - 1, group=group)
        anchored_errors = sum(provided[g] != p for g, p in origin.items())
        assert anchored_errors <= error_limit
        if error_limit and anchored_errors == error_limit:
            for g, pos in provided.items():
                if g not in origin:
                    fix_origin(g, pos)
        if before == (len(origin), len(reader), len(push)):
            break
    return dict(forced_edges=inferred, edge_count=len(inferred), anchored_origins=len(origin),
                anchored_wrong_cards=sum(pos != provided[g] for g, pos in origin.items()),
                anchored_reader_groups=len(reader), active_origin_count=len(active))


def audit(answer, solver, errors):
    pull = answer["key"]["row"]
    push = {src: dst for dst, src in enumerate(pull)}
    events = [[t + 1 for t, sym in enumerate(row) if sym == SPACE] for row in answer["plain"]]
    rows = {}
    for tag, ties, anchors in (("schedule_only", [], None),
                               ("schedule_and_ties", solver["ties"], None),
                               ("ties_without_space_emissions", solver["ties"], 0),
                               ("early_spaces_only", [], 4), ("early_spaces_and_ties", solver["ties"], 4)):
        result = propagate(solver["glyphs"], solver["deck"], solver["space"], set(support(pull)), events,
                           ties, errors, anchors)
        assert all(edge["destination"] == push[src] for src, edge in result["forced_edges"].items())
        rows[tag] = result
    new = rows["schedule_and_ties"]["forced_edges"].keys() - rows["schedule_only"]["forced_edges"].keys()
    rows["added_by_ties"] = sorted(new)
    rows["added_by_ties_with_early_spaces"] = sorted(
        rows["early_spaces_and_ties"]["forced_edges"].keys() - rows["early_spaces_only"]["forced_edges"].keys()
    )
    return rows


def move_replay_check(move, answer):
    """Check a raw seed against replay equivalence under the planted text."""
    key = answer["key"]
    proposed = make_key(key["physical"], 1, key["sites"], move)
    if legal(proposed) and encrypt(proposed, answer["plain"]) == answer["glyphs"]:
        return dict(status="REPLAY_EQUIVALENT_ON_PLANTED_DECK_AND_BANK")
    site = key["sites"][SPACE]
    glyph_origin, origin_glyph = {}, {}
    for b, row in enumerate(answer["plain"]):
        origins = list(range(N))
        for t, token in enumerate(row):
            if token == SPACE:
                glyph, origin = answer["glyphs"][b][t], origins[site]
                if glyph_origin.get(glyph, origin) != origin or origin_glyph.get(origin, glyph) != glyph:
                    return dict(status="IMPOSSIBLE_WITH_ANY_RESET_AND_BANK_AT_THIS_SPACE_SITE",
                                conflicting_body=b, conflicting_clock=t, glyph=glyph, origin=origin)
                glyph_origin[glyph], origin_glyph[origin] = origin, glyph
            origins = origins[1:] + origins[:1]
            if token == SPACE:
                origins = [origins[p] for p in move]
    return dict(status="SPACE_CONSISTENT_EQUIVALENCE_UNRESOLVED")


def diagnose():
    check()
    plan = read(OUT / "STAGE1.json")
    assert plan["status"] == "FAIL" or read(OUT / "CONTROL_AUDIT.json")["status"] == "FAIL"
    checkpoint("STAGE1B_START", status="RUNNING")
    index = read(OUT / "STAGE0.json")["dev_inputs"]
    rows = {}
    seal = read(OUT / "STAGE1_SEAL.json")["sealed"]
    for tag, item in index.items():
        if item["role"] not in ("A", "B"):
            continue
        r = plan["rows"][tag]
        errors = 0 if item["role"] == "A" else 16
        ans = read(ROOT / verify(item["answer"])["path"])
        solver = read(ROOT / verify(item["input"])["path"])
        exact = audit(ans, solver, errors)
        solved = read(ROOT / verify(seal[tag]["output"])["path"])
        best = solved["best"]
        assert literal(solver["glyphs"], best["deck"], best["move"], solver["space"])[0] == r["final_S"]
        starts = [item["move"] for item in solved["seeds"][:STARTERS]]
        true = ans["key"]["row"]
        nearest = min(distance(row, true) for row in starts)
        consensus = [(p, q) for p, q in enumerate(starts[0]) if p != q and
                     all(row[p] == q for row in starts)]
        walls = ("READ" if r["read"] else "SEED" if r["seed_distance"] > 8 else "DESCENT")
        rows[tag] = dict(outcome=walls, first_seed_distance=r["seed_distance"], nearest_menu_seed=nearest,
                         menu_shared_active_edges=len(consensus),
                         menu_correct_shared_active_edges=sum(true[p] == q for p, q in consensus),
                         final_seed_distance=r["final_start_distance"], final_S=r["final_S"],
                         wrong_left=r["final_wrong"], primary_seed_replay=move_replay_check(starts[0], ans),
                         final_move_replay=move_replay_check(best["move"], ans),
                         conditional_edge_proofs=exact)
    return checkpoint("STAGE1B", status="COMPLETE", rows=rows,
                      forcing_scope="Certified edge lower bounds conditional on planted support and space clocks. "
                                    "The 16-error bound leaves the wrong slots and their assignments unknown. "
                                    "Counterparts using all, the first four, or zero space emissions separate "
                                    "edges added by the ties. These proofs condition on all true space clocks "
                                    "for transport. Four-emission masking was added descriptively after finding "
                                    "that all emissions already force the moves.")


if __name__ == "__main__":
    environment(WORK / "tmp")
    diagnose()
