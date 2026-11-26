"""Evaluate opened 1817 decks using committed findings and public source text."""
from collections import defaultdict
from hashlib import sha256
from time import process_time
from urllib.request import Request, urlopen

from fs1817_stages import wrong_pin_ranks
from fs1822_run import OPENED_REV, OUT, PREV, WORK, checked, copy_opened, tracked
from ft1578_runtime import ROOT, pin, read, verify


def public_corpus(book):
    from ls1748_data import encode
    from nj1775_run import parse_body

    path = WORK / "sources" / f"pg{book['id']}.txt"
    if not path.exists():
        request = Request(book["fetch_url"], headers={"User-Agent": "Synthetic puzzle practice replay"})
        with urlopen(request, timeout=15) as stream:
            raw = stream.read(book["raw"]["bytes"] * 2 + 1000)
        assert sha256(raw).hexdigest() == book["wire_sha256"]
        path.write_bytes(raw.decode(book["wire_encoding"]).encode())
    verify(book["raw"], path)
    _, body = parse_body(path.read_text())
    assert sha256(body.encode()).hexdigest() == book["normalized_sha256"]
    corpus = encode(body, 27)
    return corpus[len(corpus) // 4:3 * len(corpus) // 4], pin(path)


def source_replay(packet, corpus):
    """Invert public corpus window positions from already opened 840-letter cribs."""
    from jp1746_model import Components
    from lr1776_data import FRAME

    frame = read(FRAME)["framing"]
    width = max(frame["lengths"])
    paths = [[(0, t) for t in range(width)] for _ in frame["lengths"]]
    splits = set()
    draws = 1
    for depth, children in frame["opening_tree"]:
        parent = paths[children[0][0]][:depth]
        for child in children:
            row = parent + [(draws, t) for t in range(depth, width)]
            splits.add((draws, depth))
            for m in child:
                paths[m] = row
            draws += 1
    copy = Components()
    for i, s, j, t, length in frame["planted_windows"]:
        for k in range(length):
            copy.join((i, s + k), (j, t + k))
    representatives = {cell: min(group) for group in copy.groups() for cell in group}
    observed, needed = {}, defaultdict(set)
    mapped = []
    for m, body in enumerate(packet["crib"]):
        row = []
        for t, known in enumerate(body):
            i, u = representatives.get((m, t), (m, t))
            slot = paths[i][u]
            row.append(slot)
            if known is not None:
                assert observed.setdefault(slot, known) == known
            elif slot not in splits:
                needed[slot[0]].add(slot[1])
        mapped.append(row)

    offsets, inferred = {}, dict(observed)
    for draw, cells in needed.items():
        cells = sorted(t for t in cells if (draw, t) not in observed)
        if not cells:
            continue
        matches = {t: x for (d, t), x in observed.items() if d == draw and (d, t) not in splits}
        assert matches, f"No opened corpus constraints on draw {draw}"
        runs = []
        for t, token in sorted(matches.items()):
            if runs and t == runs[-1][0] + len(runs[-1][1]):
                runs[-1][1].append(token)
            else:
                runs.append((t, [token]))
        start, letters = max(runs, key=lambda row: len(row[1]))
        fragment = bytes(letters)
        positions = []
        cursor = 0
        while (index := corpus.find(fragment, cursor)) >= 0:
            cursor = index + 1
            offset = index - start
            if 0 <= offset < len(corpus) - width and all(corpus[offset + t] == x for t, x in matches.items()):
                positions.append(offset)
        assert positions, f"No matching public window for draw {draw}"
        offsets[draw] = len(positions)
        for t in cells:
            options = {corpus[offset + t] for offset in positions}
            if len(options) == 1:
                inferred[draw, t] = options.pop()
    return [[inferred.get(slot) for slot in row] for row in mapped], offsets


def committed_pin_truth(data, prior_data, prior_case, trace):
    """Compare only the new holds whose planted values were certified at 840."""
    packet = data["packet"]
    n, a = packet["n"], packet["a"]
    (new_anchor,) = [i for i, menu in enumerate(data["menus"]) if menu == [0]]
    (old_anchor,) = [i for i, menu in enumerate(prior_data["menus"]) if menu == [0]]
    old_wrong = {row["id"] for row in prior_case["wrong_pins"]}
    old_groups = {row["id"] for row in prior_case["groups"]}
    old_sites = dict(prior_data["settled"]) | {old_anchor: 0}
    shift = old_sites.get(new_anchor) if a + new_anchor not in old_wrong else None
    proposal = data["proposal"]
    comparison = {"T": list(proposal["T"]), "sites": list(proposal["sites"])}
    wrong, unknown, correct = set(), set(), set()
    for row in trace.get("groups", []):
        group, letter = row["id"], row["letter"]
        if row["kind"] == "site" and shift is not None and letter in old_sites and group not in old_wrong:
            comparison["sites"][letter] = (old_sites[letter] - shift) % n
            (correct if proposal["sites"][letter] == comparison["sites"][letter] else wrong).add(group)
        elif row["kind"] == "move" and shift is not None and group in old_groups:
            old_move = prior_data["proposal"]["T"][letter]
            candidate = [(old_move[(i + shift) % n] - shift) % n for i in range(n)]
            if group in old_wrong:
                (wrong if candidate == proposal["T"][letter] else unknown).add(group)
                if group in wrong:
                    comparison["T"][letter] = None
            else:
                comparison["T"][letter] = candidate
                (correct if candidate == proposal["T"][letter] else wrong).add(group)
        else:
            unknown.add(group)
    rows = wrong_pin_ranks(trace, proposal, comparison)
    assert {r["id"] for r in rows} == wrong
    return rows, unknown, correct


def opened_grade(old, tag, decision, input_840):
    from fs1795_reader import certify
    from fs1808_diagnose import rotated_witness
    from fs1817_stages import grade

    started = process_time()
    previous = tracked(PREV / "STAGE3.json", OPENED_REV)["cases"][tag]
    previous_trace = checked(copy_opened(previous["decision"]["output"]))
    data = checked(decision["input"])
    prior_data = checked(input_840)
    trace = checked(decision["output"]) if decision["output"] else {}
    rank_trace = trace if trace.get("unit_scores") else {"candidates": [], "groups": []}
    wrong, unknown, correct = committed_pin_truth(
        data, prior_data, previous | {"groups": previous_trace["groups"]}, rank_trace)

    archive_spec = previous["decision"]["witness"]
    prior_grade = previous["grade"]
    reference_spec = copy_opened(archive_spec) if archive_spec else None
    if tag == "opened-en1" and (oracle := read(OUT / "STAGE1_GRADE.json")):
        evaluated = oracle["case_grade"]
        if evaluated["grade"]["exact"] and evaluated["decision"]["input"] != decision["input"]:
            reference_spec = evaluated["decision"]["witness"]
            prior_grade = evaluated["grade"]
    reference = None
    if reference_spec:
        carried = checked(reference_spec)
        (anchor,) = [i for i, menu in enumerate(data["menus"]) if menu == [0]]
        reference = rotated_witness(data["packet"], {"key": carried, "packet": carried}, anchor)

    result = grade(old, decision, reference) if reference is not None and trace.get("unit_scores") else {
        "decision": decision, "grade": {"correct": None, "total": 1027, "replays": 0},
        "qualified": False, "releases": trace.get("candidates", [])}
    result["reference_pin_disagreements"] = result.pop("wrong_pins", None)
    result["evaluation_reference"] = reference_spec
    result.update(wrong_pins=wrong, known_correct_pins=sorted(correct), unknown_pins=sorted(unknown),
                  pin_comparison="Planted comparisons identifiable from the committed 840 holds and wrong-pin audit")

    witness = checked(decision["witness"]) if decision["witness"] else None
    if witness:
        evidence = certify(data["packet"], witness)
        target = reference["plaintext"] if reference is not None and prior_grade["exact"] else None
        source = None
        try:
            if target is None:
                book = tracked(PREV / "BOOKS.json", OPENED_REV)["books"][tag]
                corpus, source = public_corpus(book)
                target, candidates = source_replay(prior_data["packet"], corpus)
                if reference is not None:
                    residuals = {tuple(pos) for pos in prior_grade["residual_positions"]}
                    supported = {(m, t) for m, row in enumerate(target) for t, x in enumerate(row)
                                 if x is not None and reference["plaintext"][m][t] != x}
                    assert supported <= residuals
                    assert all(target[m][t] is None or (m, t) in supported for m, t in residuals)
                result["source_replay"] = dict(public_book=source, candidate_offsets=candidates,
                                               known=sum(x is not None for row in target for x in row))
        except (AssertionError, OSError, ValueError) as error:
            result["source_replay_error"] = repr(error)
            target = None

        positions = [(m, t, x) for m, row in enumerate(witness["plaintext"]) for t, x in enumerate(row)]
        if target is not None:
            residuals = [[m, t] for m, t, x in positions if target[m][t] is not None and x != target[m][t]]
            gaps = sum(target[m][t] is None for m, t, _ in positions)
        elif reference is not None:
            prior_residuals = {tuple(pos) for pos in prior_grade["residual_positions"]}
            residuals = [[m, t] for m, t, x in positions if (m, t) not in prior_residuals
                         and x != reference["plaintext"][m][t]]
            already_wrong = [[m, t] for m, t in sorted(prior_residuals)
                             if witness["plaintext"][m][t] == reference["plaintext"][m][t]]
            residuals += already_wrong
            gaps = len(prior_residuals) - len(already_wrong)
        else:
            residuals = []
            gaps = 1027 - sum(x is not None for row in prior_data["packet"]["crib"] for x in row)
            residuals = [[m, t] for m, t, x in positions if prior_data["packet"]["crib"][m][t]
                         not in (None, x)]
        lower, upper = 1027 - len(residuals) - gaps, 1027 - len(residuals)
        result["grade"] = dict(correct=lower if not gaps else None, correct_bounds=[lower, upper],
                               total=1027, exact=lower == 1027, residual_positions=residuals,
                               unresolved_positions=gaps, replays=evidence["messages"],
                               ciphertext_equivalent=True)
        result["qualified"] = lower >= 1007
    from fs1822_panel import wrong_coverage

    result["attempts"] = wrong_coverage(trace, wrong)
    if result["reference_pin_disagreements"] is not None:
        ref_wrong = {row["id"] for row in result["reference_pin_disagreements"]}
        for attempt in result["attempts"]:
            attempt["compatible_reference_key"] = ref_wrong <= set(attempt["released"])
    result["eval_cpu_seconds"] = round(process_time() - started, 6)
    return result
