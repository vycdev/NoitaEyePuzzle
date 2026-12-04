"""Verify that W205's target occurrence pools are source-disjoint from W163."""

import argparse
import re
import sys
import time
import unicodedata
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W163"))
from common import BOOK, LENGTHS, ROOT, WIDTH, file_pin, load, model, save
from menu_size import source_groups
from packets import index_book, pools

RESULTS = ROOT / "results/work/W205"
PRIOR = ROOT / "results/work/W163/menu_size.json"


def independent_index():
    book = BOOK.read_text(encoding="utf-8-sig").split("*** END OF THE PROJECT GUTENBERG", 1)[0]
    headings = list(re.finditer(r"(?m)^[ \t]+[A-ZÅÄÖ]\S* runo$", book))
    assert len(headings) == 50
    verse = []
    physical = []
    offset = 0
    for runo, header in enumerate(headings, 1):
        stop = headings[runo].start() if runo < len(headings) else len(book)
        line_number = book.count("\n", 0, header.end()) + 1
        last_line = None
        stanza = 0
        for i, line in enumerate(book[header.end():stop].split("\n"), line_number):
            normalized = re.sub(r"[^A-ZÅÄÖ]+", " ", unicodedata.normalize("NFC", line).upper()).strip()
            if not normalized:
                continue
            if last_line is None or i != last_line + 1:
                stanza += 1
            physical.append((runo, stanza, i, offset))
            verse.append(normalized)
            offset += len(normalized) + 1
            last_line = i
    return " ".join(verse), physical


def candidates(verse, locations, bank):
    groups = {"present": defaultdict(list), "absent": defaultdict(list)}
    for runo, stanza, line, offset in locations:
        if offset + LENGTHS[-1] > len(verse):
            continue
        head = verse[offset:offset + WIDTH]
        if 33 <= runo <= 42 and stanza > 1:
            assert head in bank
            groups["present"][head].append((runo, line, offset))
        if 43 <= runo <= 49 and head not in bank:
            groups["absent"][head].append((runo, line, offset))
    return groups


def main(utc):
    began = time.process_time()
    verse, locations, _ = index_book()
    independent_verse, independent_sites = independent_index()
    assert (independent_verse, independent_sites) == (verse, locations)
    assert model.Verse("FI30").text == verse
    bank, _, _ = pools(verse, locations)
    groups = candidates(verse, locations, bank)
    heads, text25, _, _, _, skipped, occurrences = source_groups(verse, locations)
    receipt = load(PRIOR)
    assert receipt["records"], "A W163 width-25 census must have completed"
    assert (len(heads), len(text25), skipped, occurrences) == (
        receipt["eligible_source17"], receipt["eligible_source25"],
        receipt["unavailable_end_of_book_starts"], receipt["eligible_line_occurrences"],
    )
    # This is the source_groups() site predicate, before equal text is grouped.
    # Each source contributes an occurrence count even if it shares a trace.
    scored = {(runo, line, offset) for runo, _, line, offset in independent_sites
              if runo >= 9 and offset + LENGTHS[-1] <= len(independent_verse)}
    assert len(scored) == occurrences
    report = {}
    for arm, pool in groups.items():
        sites = {site for values in pool.values() for site in values}
        fresh = sites - scored
        report[arm] = {
            "candidate_occurrences": len(sites),
            "candidate_prefixes": len(pool),
            "previously_scored_occurrences": len(sites & scored),
            "eligible_fresh_occurrences": len(fresh),
            "eligible_fresh_prefixes": sum(bool(fresh.intersection(values)) for values in pool.values()),
        }
    results = {
        "utc": utc, "source": file_pin(BOOK), "program": file_pin(Path(__file__)),
        "prior_receipt": file_pin(PRIOR), "prior_completed_paired_keys": len(receipt["records"]),
        "prior_distinct_25_token_sources": len(text25), "prior_scored_occurrences": occurrences,
        "parsed_verse_lines": len(locations), "arms": report,
        "unavailable": any(row["eligible_fresh_prefixes"] < 24 for row in report.values()),
        "cpu_seconds": time.process_time() - began,
    }
    save(RESULTS / "eligibility.json", results)
    print(results["arms"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True)
    main(parser.parse_args().utc)
