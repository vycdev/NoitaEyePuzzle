"""Recount the sealed Noita scores and enforce the frozen stop rule."""

from collections import Counter
from fractions import Fraction
import json
import random
import sys

from lf1659_run import OUT, PRIOR, committed, digest, read, stage

LAWS = ("L1249", "W4", "W5", "free")
LANGUAGES = ("en", "fi")
METRICS = ("late", "overall", "opening_removed", "deduplicated")


def audit():
    frozen = committed("PROTOCOL")
    committed("ADAPTER_CORRECTION")
    result = read(OUT / "STAGE2.json")
    assert result["protocol_sha256"] == digest(OUT / "PROTOCOL.json")
    path = OUT / "STAGE2_DRAWS.jsonl"
    assert result["draws_sha256"] == digest(path)
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    assert len(rows) == len({r["ciphertext_sha256"] for r in rows}) == 800
    late_totals, ranks_checked = {}, 0
    for lang_index, language in enumerate(LANGUAGES):
        expected = frozen["books"][language]
        matching = [r for r in rows if r["language"] == language]
        assert Counter(r["book"] for r in matching) == Counter({b["id"]: 200 for b in expected})
        for law_index, law in enumerate(LAWS):
            group = sorted((r for r in matching if r["law"] == law), key=lambda r: r["draw"])
            assert [r["draw"] for r in group] == list(range(100))
            for i, row in enumerate(group):
                base = frozen["root"] + 100000 * lang_index + 100 * i
                assert row["text_seed"] == base
                assert row["key_seed"] == base + 10 + law_index
                assert row["branch"] == random.Random(base + 1).randrange(940)
                assert row["book"] == expected[i % 2]["id"]
            for metric in METRICS:
                count = sum(r[metric] <= result["eye"][metric] for r in group)
                saved = result["groups"][language][law][metric]
                assert (count, (count + 1) / 101) == (saved["at_or_below"], saved["percentile"])
                ranks_checked += 1
                if metric == "late":
                    late_totals[language, law] = count
    for metric in METRICS:
        count = sum(r[metric] <= result["eye"][metric] for r in rows)
        saved = result["pooled"][metric]
        assert (count, (count + 1) / 801) == (saved["at_or_below"], saved["percentile"])
        ranks_checked += 1
    group_hits = sum(Fraction(1 + n, 101) <= Fraction(5, 100) for n in late_totals.values())
    pooled = Fraction(1 + sum(late_totals.values()), 801)
    stage2_passed = group_hits >= 7 and pooled <= Fraction(2, 100)
    assert result["passed_groups"] == group_hits
    assert (result["status"] == "PASS") == stage2_passed
    assert not stage2_passed, "Evaluate Stage 3 under a separate freeze after a passing Stage 2"
    stages = ("STAGE1", "PROTOCOL", "STAGE2_ADAPTER_STOP", "ADAPTER_CORRECTION", "STAGE2")
    return dict(status="PASS", ranks_checked=ranks_checked, draw_identity_and_pairings_checked=len(rows),
                checks_sha256={name: digest(OUT / (name + ".json")) for name in stages},
                original_pilot_sha256=digest(PRIOR / "PILOT_DRAWS.jsonl"),
                stage3={"status": "SKIPPED", "reason": "Stage 2 pooled rank exceeded 0.02"},
                stage4={"status": "SKIPPED", "reason": "No candidate knob after the Stage 2 stop"},
                stage_cpu_seconds_before_audit={name: read(OUT / (name + ".json"))["stage_cpu_seconds"]
                                                for name in stages})


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("No arguments expected")
    stage("AUDIT", audit)
