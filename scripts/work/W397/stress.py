"""Non-gate test of all 738 fixed bases across the natural development bands."""

from collections import Counter
import sys
from time import process_time

from gate import twins
import audit
from common import BULK, OUT, Starts, checked_books, forward, model, plant, samples
from equivalence import clipped_neighbors, closest, independent_distance
import factor

CAP = 1200
STRIDE = 29
REPLICATES = (1, 2)
PREFIXES = (24, 48)


def inspect_null(parent, wire, prefix):
    model.packet_shape(wire)
    for old, new in zip(parent, wire):
        assert old[:prefix + 1] == new[:prefix + 1] and old[-1] == new[-1]
        assert Counter(old) == Counter(new)
        assert Counter(zip(old, old[1:])) == Counter(zip(new, new[1:]))
    distance = model.hamming(parent, wire)
    assert 4 * distance >= sum(len(body) - prefix - 2 for body in parent)
    return distance


def shared_keys(rectangles):
    n = 0
    for _, pools in rectangles:
        heads = set(range(len(model.ALPHABET)))
        for pool in pools:
            heads.intersection_update(body[0] for body in pool)
        n += len(heads)
    return n


def fixture(row, solved, counts, independent):
    author = row["plain"]
    wire = row["wire"]
    reference = tuple(map(bytes, author))
    rectangles = factor.rectangle_rows(wire, model.RADIX, len(model.ALPHABET), model.BASE_KEYS)
    assert factor.census_digest(rectangles) == solved["census_sha256"]
    assert tuple(row["key"][:3]) in dict(rectangles)
    nearest = closest(rectangles, reference)
    positive = nearest[0] if nearest else None
    neighbors = clipped_neighbors(rectangles, reference)
    assert (neighbors > 0) == (0 < (positive or 0) <= 20)
    correct = 0 if solved["offer"] is None else model.CELLS - model.hamming(author, solved["offer"]["text"])
    if positive is not None:
        heads = Counter(body[0] for body in author)
        floor = len(model.LENGTHS) - max(heads.values())
        assert positive >= floor
    if independent or correct < model.CELLS or neighbors:
        other = audit.check(wire, solved, counts)
        assert positive == independent_distance(other, reference)
        forward(wire, author, row["key"])
        if nearest is not None:
            _, base, text = nearest
            forward(wire, list(map(list, text)), (*base, *(p[0] for p in text)))
        independent = True
    stats = {"case": "plant", "decision": solved["decision"], "correct": correct,
             "proposal": row["proposal"], "distinct_heads": len({body[0] for body in author}),
             "independent": independent, "nearby_distinct_alternatives": neighbors,
             "nearest_distance": positive, "shared_head_keys": shared_keys(rectangles),
             "classes": solved["classes"], "legal_keys": solved["keys"],
             "legal_bases": solved["legal_bases"], "selector_cpu_seconds": solved["cpu_seconds"]}
    if correct != model.CELLS and solved["offer"] is not None:
        stats["offer"] = solved["offer"]
    return stats


def select(wire, counts, start):
    remaining = CAP - (process_time() - start)
    if remaining <= 0:
        return None
    return factor.solve(wire, counts, min(model.CPU_LIMIT, remaining))


def menu(books, language):
    bands = [Starts(books[language], band) for band in model.DEVELOPMENT]
    for index, base in enumerate(model.BASE_KEYS):
        for number, starts in enumerate(bands, 1):
            for replicate in REPLICATES:
                yield number, starts, index, base, replicate


def report(rows):
    summaries = {}
    for kind in ("plant", "null24", "null48"):
        group = [row for row in rows if row["case"] == kind]
        summary = {
            "rows": len(group), "decisions": Counter(row["decision"] for row in group),
            "examined_independently": sum(row.get("independent", False) for row in group),
            "offered_nonexact_or_null": sum("offer" in row for row in group),
        }
        if kind == "plant":
            summary.update(exact=sum(row.get("correct") == model.CELLS for row in group),
                           within_20=sum(row.get("correct", 0) >= model.MIN_CORRECT for row in group),
                           with_near_equivalent=sum(bool(row.get("nearby_distinct_alternatives")) for row in group),
                           shared_head_positive=sum(row.get("shared_head_keys", 0) > 0 for row in group))
            for metric in ("distinct_heads", "nearest_distance", "classes", "legal_keys", "legal_bases", "proposal"):
                summary[metric] = Counter(str(row[metric]) for row in group if metric in row)
        else:
            distances = [row["wire_distance"] for row in group if "wire_distance" in row]
            summary["wire_distance_range"] = [min(distances), max(distances)] if distances else []
        summaries[kind] = summary
    return summaries


def main(language):
    begin = process_time()
    books, counts = checked_books()
    rows = []
    raw = BULK / f"stress_{language}.jsonl"
    capped = False
    with raw.open("xb") as file:
        for band, starts, index, base, replicate in menu(books, language):
            if process_time() - begin >= CAP:
                capped = True
                break
            seed = ("stress", language, band, index, replicate)
            stamp = {"band": band, "base_index": index, "base": base, "replicate": replicate}
            tested = index % STRIDE == 0
            try:
                row = plant(starts, seed, base)
            except samples.Exhausted as error:
                stat = {"case": "plant", "decision": "missing", "reason": str(error)}
            else:
                solved = select(row["wire"], counts, begin)
                if solved is None or solved["decision"] == "cap":
                    stat = {"case": "plant", "decision": "cap"}
                else:
                    stat = fixture(row, solved, counts, tested)
            rows.append({**stamp, **stat})
            file.write(model.dumps(rows[-1]))
            if not tested or stat["decision"] in ("missing", "cap"):
                continue
            for prefix in PREFIXES:
                tag = {"case": f"null{prefix}"}
                twin, = twins(row["wire"], seed, prefix, count=1)
                wire = twin["wire"]
                if wire is None:
                    tag.update(decision="missing", reason=twin["error"])
                else:
                    distance = inspect_null(row["wire"], wire, prefix)
                    grade = select(wire, counts, begin)
                    if grade is None or grade["decision"] == "cap":
                        tag.update(decision="cap")
                    else:
                        audit.check(wire, grade, counts)
                        tag.update(decision=grade["decision"], independent=True, wire_distance=distance,
                                   legal_keys=grade["keys"], classes=grade["classes"],
                                   selector_cpu_seconds=grade["cpu_seconds"])
                        if grade["offer"] is not None:
                            tag["offer"] = grade["offer"]
                rows.append({**stamp, **tag})
                file.write(model.dumps(rows[-1]))
    model.write(OUT / f"stress_{language}.json", {"utc": model.utc(), "language": language,
              "cpu_seconds": process_time() - begin, "raw": model.pin(raw),
              "capped": capped, "summary": report(rows)})


if __name__ == "__main__":
    main(sys.argv[1])
