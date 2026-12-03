"""Re-run the fixed separator projections on two independent prose chapters."""

import codecs
from hashlib import sha256
import json
from random import Random
import re
from time import perf_counter, process_time

from run import RESULT, SCRATCH, dump, load_eye, now
from space_distance import book_scan, normalize
from visible_class import (
    SIGNATURE_CAP, JoinCap, corpus_census, joint_by_merge, joint_by_sets, known_classes, read_sources,
)

SCAN_SEED = 2026120313806
CLASS_SEED = 2026120313807
BYTE_LIMIT = 98304
BEGIN = {
    "EN": re.compile(r"(?m)^[ \t]*Squire Trelawney,\s+Dr\. Livesey,"),
    "FI": re.compile(r"(?m)^[ \t]*Jukolan talo,\s+eteläisessä Hämeessä,"),
}
END = {
    "EN": re.compile(r"(?im)^[ \t]*(?:CHAPTER [Ii]{2}\.?|II\.?)\s+Black Dog Appears and Disappears[ \t]*$"),
    "FI": re.compile(r"(?im)^[ \t]*TOINEN LUKU[ \t]*$"),
}


def chapter(language):
    path = SCRATCH / f"prose_{language}_prefix.txt"
    if not path.exists():
        return None, {"status": "unsupported_source"}
    data = path.read_bytes()
    assert len(data) <= BYTE_LIMIT
    text = codecs.getincrementaldecoder("utf-8-sig")().decode(data, final=False)
    text = text.replace("\r\n", "\n")
    start = BEGIN[language].search(text)
    end = END[language].search(text, start.end()) if start else None
    if not start or not end:
        return None, {"status": "unsupported_boundary"}
    assert re.search(r"\*\*\* START OF THE PROJECT GUTENBERG EBOOK", text[:start.start()])
    excerpt = text[start.start():end.start()].strip()
    url = (SCRATCH / f"prose_{language}_url.txt").read_text().strip()
    return excerpt, {"status": "complete", "bytes": len(data), "sha256": sha256(data).hexdigest(),
                     "url": url, "chapter_length": len(excerpt),
                     "chapter_sha256": sha256(excerpt.encode()).hexdigest()}


def fixed_class_comparison(pools, caps, visible):
    if any(caps):
        return {"status": "signature_cap"}
    begun = process_time()
    try:
        forward, history = joint_by_sets(pools, visible, begun)
        audit = joint_by_merge(pools, visible, begun)
    except JoinCap:
        return {"status": "comparison_cpu_cap"}
    assert forward == audit
    return {"status": "finished", "fixed_point_history": history,
            "comparison_cpu_seconds": process_time() - begun}


def minimum_by_divider(costs, lengths, divider_count):
    return [
        [sum(min(pool[panel][divider][metric] for pool in costs)
             for panel in range(len(lengths))) for metric in range(2)]
        for divider in range(divider_count)
    ]


def main():
    start, begun = now(), perf_counter()
    _, body, _, input_hashes = load_eye()
    lengths = tuple(map(len, body))
    inventory = tuple(sorted(set().union(*map(set, body))))
    visible = [sum(1 << glyph for glyph in set(panel)) for panel in body]
    sparse_masks = [[tuple(i for i, glyph in enumerate(panel) if glyph == divider)
                     for divider in inventory] for panel in body]
    chapters, provenance = {}, {}
    for language in ("EN", "FI"):
        text, provenance[language] = chapter(language)
        if text is not None:
            chapters[language] = text
    if not chapters:
        dump(RESULT / "prose_controls.json", {"start_utc": start, "end_utc": now(),
                                              "supported_editions": [], "sources": provenance})
        return
    rng = Random(SCAN_SEED)
    prose, replications = {}, {}
    for language, text in chapters.items():
        for punctuation in (False, True):
            name = f"{language}_prose_{'punctuation' if punctuation else 'letters'}"
            source = normalize(text, punctuation)
            prose[name] = (source, (0, len(source)))
            replications[name] = book_scan(rng, (source,), lengths, sparse_masks)
    controls = known_classes(lengths, prose, seed=CLASS_SEED)
    prose_counts, prose_signatures, prose_cap = corpus_census(body, prose)
    verse_counts, verse_signatures, verse_cap = corpus_census(body, read_sources())
    verse_receipt = json.loads((RESULT / "visible_class.json").read_text())
    assert verse_counts == verse_receipt["pools"] and verse_receipt["inputs"] == input_hashes
    joint_signatures = [left | right for left, right in zip(prose_signatures, verse_signatures)]
    combined_cap = any(len(pool) > SIGNATURE_CAP for pool in joint_signatures)
    prose_joins = fixed_class_comparison(prose_signatures, (prose_cap,), visible)
    combined_joins = fixed_class_comparison(joint_signatures, (prose_cap, verse_cap, combined_cap), visible)

    original = json.loads((RESULT / "space_distance.json").read_text())
    assert original["input_sha256"] == input_hashes
    prose_costs = [x["costs_by_body_and_divider"] for x in replications.values()]
    verse_costs = [original["mixed_costs_by_body_and_divider"]]
    dump(RESULT / "prose_controls.json", {
        "start_utc": start, "end_utc": now(), "seconds": perf_counter() - begun,
        "inputs": input_hashes, "sources": provenance,
        "supported_editions": list(chapters),
        "distance_columns": original["distance_columns"],
        "numerical_control_seed": SCAN_SEED, "visible_class_seed": CLASS_SEED,
        "one_divider": replications,
        "prose_packet_distance_by_divider": minimum_by_divider(prose_costs, lengths, len(inventory)),
        "combined_packet_distance_by_divider": minimum_by_divider(prose_costs + verse_costs,
                                                                  lengths, len(inventory)),
        "visible_class_controls": controls,
        "visible_class_by_pool": prose_counts,
        "prose_class_join": prose_joins, "combined_class_join": combined_joins,
    })


if __name__ == "__main__":
    main()
