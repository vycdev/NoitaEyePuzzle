"""Run the frozen one-step Eye statistic on supplied-key practice decks only."""

import argparse
from collections import Counter
from hashlib import sha256
from random import Random
import re

from en1840_measure import (A, B, C, REPAIR, LABELS, OUT, ROOT, checkpoint, confirm_freeze,
                            context, digest, fork_cases, grade, neighbour_map, pin, read,
                            stage_start, write)
from cz1759_sources import normalize
from el1774_model import Practice, paired_moves, verify_archive_predicates
from fm1577_common import decrypt, encrypt
from nj1775_model import bank


def seed(label):
    return int.from_bytes(sha256(f"EDITNEIGH1840/{label}".encode()).digest()[:8], "big")


def books(protocol):
    plain = {}
    for spec in protocol["pilot"]["books"].values():
        raw = next((candidate for candidate in (spec["raw"], spec["source_pin"])
                    if (ROOT / candidate["path"]).is_file()), None)
        if raw is None:
            raise FileNotFoundError(f"Missing both pinned copies of public Gutenberg {spec['id']}")
        assert pin(raw["path"]) == raw
        text = (ROOT / raw["path"]).read_text(encoding="utf-8-sig")
        _, body, _ = re.split(r"^\*\*\*[ \t]*(?:START|END) OF [^\n]+\*\*\*[ \t]*$",
                              text, maxsplit=2, flags=re.M)
        normalized = normalize(body)
        assert sha256(normalized.encode()).hexdigest() == spec["normalized_sha256"]
        plain[spec["id"]] = normalized
    return plain


def placements(windows, count, rng):
    anchors = {}
    for i, s, j, t, n in windows:
        for k in range(n):
            left, right = (i, s + k), (j, t + k)
            if right[1] > 25:
                anchors.setdefault(right, set()).add(left)
    cells = sorted(anchors)
    rng.shuffle(cells)
    chosen = []
    blocked = set()
    required_anchors = set()
    for cell in cells:
        if cell in blocked or cell in required_anchors:
            continue
        peers = sorted(anchors[cell] - set(chosen))
        if not peers:
            continue
        chosen.append(cell)
        required_anchors.add(peers[0])
        i, p = cell
        blocked.update((i, p + off) for off in (-1, 0, 1))
        if len(chosen) == count:
            return chosen
    raise ValueError(f"Could place only {len(chosen)} of {count} distinct practice edits")


def envelope(source, reset, moves, readers, chosen, altered, options):
    """Read the copied letter and the real edit at the same live deck state."""
    plain = [row.copy() for row in source]
    packet = []
    predicted = {}
    for i, body in enumerate(source):
        deck = reset.copy()
        emitted = []
        for p, original in enumerate(body):
            cell = (i, p)
            letter = original
            if cell in chosen:
                y = deck[readers[original]]
                predicted[cell] = y
                if cell not in altered:
                    for alternative in options[cell]:
                        # Withhold options that would place y outside the tested no-double null.
                        if p + 1 == len(body) or deck[
                            (moves[alternative][readers[body[p + 1]]] + 1) % len(deck)
                        ] != y:
                            letter = alternative
                            break
                    else:
                        raise ValueError("No different-letter control within the null's support")
                    assert original != letter
            plain[i][p] = letter
            emitted.append(deck[readers[letter]])
            deck = [deck[(old + 1) % len(deck)] for old in moves[letter]]
        packet.append(emitted)
    assert encrypt(plain, reset, moves, readers) == packet
    assert decrypt(packet, reset, moves, readers) == plain
    assert all(x != y for row in packet for x, y in zip(row, row[1:]))
    return packet, predicted


def arm(source, reset, moves, readers, chosen, a_cells, repair_cells, altered, options, graph, rng):
    packet, predicted = envelope(source, reset, moves, readers, set(chosen), altered, options)
    legal_moves = {cell: sorted(graph[predicted[cell]] - set(context(packet, cell))) for cell in altered}
    feasible = all(legal_moves.values())
    if not feasible:
        return dict(channel_feasible=False, scores=None)
    for i, p in sorted(altered):
        assert packet[i][p] == predicted[i, p]
        packet[i][p] = rng.choice(legal_moves[i, p])
    assert all(x != y for row in packet for x, y in zip(row, row[1:]))
    comparisons = {}
    for i, p in chosen:
        row = dict(target=[i, p], x=packet[i][p], y=predicted[i, p],
                   context=context(packet, (i, p)))
        assert row["x"] != row["y"]
        assert (row["y"] in graph[row["x"]]) or (i, p) not in altered
        comparisons[i, p] = row
    score_sets = {A: [comparisons[cell] for cell in a_cells],
                  C: [comparisons[cell] for cell in chosen if cell not in a_cells],
                  REPAIR: [comparisons[cell] for cell in repair_cells], B: fork_cases(packet)}
    scores = {name: grade(rows, graph) for name, rows in score_sets.items()}
    assert all(score["outside_no_double_null"] == 0 for score in scores.values())
    return dict(channel_feasible=True, scores=scores, glyph_sha256=digest(packet),
                altered_sites=sorted(altered), real_edits=len(chosen) - len(altered),
                opening_pairs=[[row["source"][0], *row["target"]] for row in score_sets[B]])


def run(revision, deadline):
    confirm_freeze(revision)
    protocol = read(OUT / "PROTOCOL.json")
    frame = protocol["frame"]
    sizes = protocol["case_counts"]
    model = Practice(frame, books(protocol))
    _, graph = neighbour_map()
    assert digest({x: sorted(ys) for x, ys in graph.items()}) == protocol["graph_sha256"]
    records = []
    for lang in ("en", "fi"):
        for index in range(10):
            tag = f"{lang}/{index}"
            law = "L1249" if index % 2 == 0 else "W4"
            book = protocol["pilot"]["books"][f"{lang}{(index // 2) % 2}"]
            seeds = {name: seed(f"{tag}/{name}") for name in
                     ("text", "readers", "key", "positions", "edits", "misread/m2", "misread/m4")}
            plain, offsets = model.source(book, seeds["text"])
            readers = bank("no-adjacent", seeds["readers"])
            reset, _, moves, _, rejected = paired_moves(law, readers, readers, seeds["key"],
                                                        lambda: check_deadline(deadline))
            verify_archive_predicates(law, reset, moves, readers)
            clean = model.replay(plain, reset, moves, readers)
            assert set().union(*map(set, clean)) <= LABELS
            rng = Random(seeds["positions"])
            chosen = placements(frame["planted_windows"], sizes[A] + sizes[C], rng)
            a_cells = rng.sample(chosen, sizes[A])
            repair_cells = rng.sample(chosen, sizes[REPAIR])
            order = rng.sample(chosen, 4)
            edits = Random(seeds["edits"])
            options = {cell: edits.sample([a for a in range(len(readers)) if a != plain[cell[0]][cell[1]]],
                                          len(readers) - 1) for cell in chosen}
            arms = {}
            for m in (0, 2, 4):
                name = f"m{m}"
                arm_rng = Random(seeds[f"misread/{name}"]) if m else None
                result = arm(plain, reset, moves, readers, chosen, a_cells, repair_cells,
                             set(order[:m]), options, graph, arm_rng)
                if result["channel_feasible"]:
                    assert result.pop("opening_pairs") == frame["opening_pairs"]
                    assert {k: v["cases"] for k, v in result["scores"].items()} == sizes
                arms[name] = result
            records.append(dict(tag=tag, law=law, book=book["id"], seed=seeds,
                                source_offsets=offsets, rejected_move_rows=rejected,
                                clean_glyph_sha256=digest(clean), copy_sites=chosen,
                                a_sites=a_cells, repair_sites=repair_cells, arms=arms))
            check_deadline(deadline)
    return records


def check_deadline(deadline):
    from en1840_measure import awake
    if awake() >= deadline:
        raise TimeoutError("Stage 2 awake limit reached")


def summarize(records):
    summary = {}
    for lang in ("en", "fi"):
        cohort = [row for row in records if row["tag"].startswith(lang + "/")]
        summary[lang] = {}
        for name in (A, C, REPAIR, B):
            summary[lang][name] = {}
            for m in ("m0", "m2", "m4"):
                all_scores = [row["arms"][m]["scores"] for row in cohort]
                scores = [row[name] for row in all_scores if row is not None]
                flags = sum(score["flag"] for score in scores)
                summary[lang][name][m] = dict(flags=flags, total=len(cohort),
                                             feasible=len(scores), hits=sum(s["hits"] for s in scores),
                                             mean_expected=sum(s["expected"] for s in scores) / len(scores)
                                             if scores else None,
                                             hit_frequency=dict(Counter(s["hits"] for s in scores)),
                                             minimum_tail=min((s["tail"]["decimal"] for s in scores),
                                                              default=None))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("freeze_revision")
    args = parser.parse_args()
    deadline = stage_start(2)
    records = run(args.freeze_revision, deadline)
    summary = summarize(records)
    advance = all(value[A]["m4"]["flags"] >= 8 and value[A]["m0"]["flags"] <= 1
                  for value in summary.values())
    receipt = dict(freeze_revision=args.freeze_revision, summary=summary, records=records,
                   advance=advance, primary=A,
                   eye_hit_counts_opened=False,
                   stage3="AUTHORIZED" if advance else "SKIPPED_BY_POWER_RULE")
    write(OUT / "PILOT.json", receipt)
    checkpoint("stage2_complete", deadline, advance=advance)
    if not advance:
        checkpoint("stage3_skipped", deadline, reason="Frozen bilingual power rule failed.")
    for lang, values in summary.items():
        for name, arms in values.items():
            print(lang, name, " ".join(f"{m}={v['flags']}/{v['total']}" for m, v in arms.items()))


if __name__ == "__main__":
    main()
