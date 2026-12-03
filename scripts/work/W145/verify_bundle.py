"""Verify the W145 source separation, seals, and scoped artifact budget."""

import ast
from collections import Counter
from hashlib import sha256
import re
import sys
import unicodedata

from settings import GENERATED, RESULTS, ROOT, digest, read_json, write_json

COHORTS = {
    "main": ("fixture.py", "screen.py", "reveal.py", "main_receipt.json"),
    "depth": ("depth_fixture.py", "followup_screen.py depth", "followup_review.py", "depth_receipt.json"),
    "close": ("close_fixture.py", "followup_screen.py close", "close_review.py", "close_receipt.json"),
    "edit": ("edit_fixture.py", "edit_screen.py", "edit_review.py", "edit_receipt.json"),
    "atlas": ("atlas_fixture.py", "atlas_screen.py", "atlas_review.py", "atlas_receipt.json"),
    "alias": ("alias_fixture.py", "alias_screen.py", "alias_review.py", "alias_receipt.json"),
    "query": ("query_fixture.py", "query_screen.py", "query_review.py", "query_receipt.json"),
    "leaf": ("leaf_fixture.py", "leaf_screen.py", "leaf_review.py", "leaf_receipt.json"),
}
CORPORA = {
    "en": ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
    "fi": ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt",
}
SCRIPT_ROOT = ROOT / "scripts/work/W145"


def pin(path):
    raw = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "sha256": sha256(raw).hexdigest(), "bytes": len(raw)}


def independent_runes(language):
    text = CORPORA[language].read_text(encoding="utf-8-sig")
    if language == "en":
        late = text[text.index("RUNE XXVI.\n"):text.index("\nEPILOGUE\n")]
        sections = re.split(r"^RUNE [IVXL]+\.\n", late, flags=re.MULTILINE)[1:]
        verses = [section.split("\n\n", 1)[1] for section in sections]
        outside = r"[^a-z]"
    else:
        late = text[text.index("    Kuudeskolmatta runo\n"):text.index("\n*** END OF")]
        verses = re.split(r"^    \S+ runo\n", late, flags=re.MULTILINE)[1:]
        outside = r"[^a-zäöå]"
    assert len(verses) == 25
    return {i: re.sub(outside, "", unicodedata.normalize("NFC", verse.lower()))
            for i, verse in enumerate(verses, 26)}


def validate_public(document, cohort):
    assert set(document) == {"packets", "commitment"}
    label_count = 0
    for label, packet in document["packets"].items():
        assert re.fullmatch(r"[a-f0-9]{32}", label)
        label_count += 1
        if cohort == "atlas":
            assert set(packet) == {"charts", "windows"}
            for chart_name, chart in packet["charts"].items():
                assert re.fullmatch(r"[a-f0-9]{32}", chart_name)
                assert sorted(chart) == list(range(83))
                label_count += 1
        else:
            assert set(packet) == {"chart", "windows"} and sorted(packet["chart"]) == list(range(83))
        assert len(packet["windows"]) == 4
        for trace in packet["windows"]:
            assert set(trace) == {"glyphs", "names"} and len(trace["names"]) >= len(trace["glyphs"]) - 1
            assert all(0 <= g < 83 for g in trace["glyphs"])
            assert all(0 <= b < 83 for b in trace["names"])
    return label_count


def verify_cases(cohort, cases, normalized, spans, slopes):
    for case in cases.values():
        lang = case["language"]
        individual = (cohort, lang, case["case"])
        pool_members = (
            {tuple(w["key"][:2]) for w in case["windows"]}
            if cohort == "main" else {tuple(case["base_parameters"][:2])}
        )
        for pair in pool_members:
            assert slopes.setdefault(pair, individual) == individual
        for index, window in enumerate(case["windows"]):
            first = window["offset"]
            last = first + len(window["names"])
            source_slice = normalized[lang][window["rune"]][first:last]
            assert len(source_slice) == last - first
            assert sha256(source_slice.encode()).hexdigest() == window["sha256"]
            source = (window["rune"], first, last)
            assert spans.setdefault((*individual, index), source) == source


def verify_disjoint(spans):
    grouped = {}
    for (_, language, _, _), (rune, start, stop) in spans.items():
        grouped.setdefault((language, rune), []).append((start, stop))
    for intervals in grouped.values():
        ordered = sorted(intervals)
        assert all(left[1] <= right[0] for left, right in zip(ordered, ordered[1:]))


def count_extra(cases):
    stats = Counter()
    for (cohort, lang, _, _), (_, start, stop) in cases.items():
        stats[f"{cohort}/{lang}/spans"] += 1
        stats[f"{cohort}/{lang}/letters"] += stop - start
    return dict(stats)


def main():
    span_map, slopes, outputs, scripts = {}, {}, {}, {}
    normalized = {lang: independent_runes(lang) for lang in CORPORA}
    checked_cpu = 0.0
    for cohort, (fixture, checker_script, reviewer, receipt_path) in COHORTS.items():
        public_path = GENERATED / f"{cohort}_public.json"
        omitted_path = GENERATED / f"{cohort}_omitted.json"
        seal_path = GENERATED / f"{cohort}_seal.json"
        public, sealed = read_json(public_path), read_json(seal_path)
        receipt = read_json(RESULTS / receipt_path)
        published_hash = digest(public)
        assert published_hash == sealed["public_sha256"] == receipt["public_sha256"]
        omitted_hash = sha256(omitted_path.read_bytes().removesuffix(b"\n")).hexdigest()
        assert omitted_hash == public["commitment"] == receipt["omitted_sha256"]
        seal = pin(seal_path)
        assert seal["sha256"] == receipt["seal_sha256"]
        omitted = read_json(omitted_path)
        assert public["packets"].keys() == sealed["packets"].keys() == omitted["cases"].keys()
        for lang, corpus in CORPORA.items():
            assert omitted["books"][lang] == pin(corpus)["sha256"]
        labels = validate_public(public, cohort)
        verify_cases(cohort, omitted["cases"], normalized, span_map, slopes)
        command = f"python3 -B scripts/work/W145/"
        reproduction = [command + fixture, command + checker_script]
        if cohort == "main":
            reproduction.append(command + "audit.py " + seal["sha256"])
        reproduction.append(command + reviewer + " " + seal["sha256"])
        check_time = receipt["checker_cpu_seconds"]
        checked_cpu += sum(check_time.values()) if isinstance(check_time, dict) else check_time
        checked_cpu += receipt.get("review_total_cpu_seconds", receipt.get("review_cpu_seconds", 0))
        checked_cpu += receipt.get("reveal_cpu_seconds", 0)
        outputs[cohort] = {"bulk": [pin(public_path), pin(omitted_path), seal], "opaque_labels": labels,
                           "reproduce": reproduction, "receipt": pin(RESULTS / receipt_path)}
    verify_disjoint(span_map)
    diagnostic_files = (
        "oracles_receipt.json", "completed_keys_receipt.json", "no_double_receipt.json",
        "leaf_extension_receipt.json",
    )
    extra = {name: pin(RESULTS / name) for name in (
        "main_audit.json", *diagnostic_files, "reproduction_receipt.json", "omission_receipt.json"
    )}
    checked_cpu += read_json(RESULTS / "main_audit.json")["cpu_seconds"]
    for file in diagnostic_files:
        checked_cpu += read_json(RESULTS / file)["cpu_seconds"]
    reproduced = read_json(RESULTS / "reproduction_receipt.json")
    checked_cpu += sum(r["cpu_seconds"] for key in ("fixtures", "checkers") for r in reproduced[key])
    extension = pin(GENERATED / "leaf_extension_plan.json")
    assert extension["sha256"] == read_json(RESULTS / "leaf_extension_receipt.json")["selection_seal_sha256"]
    omission = pin(GENERATED / "omission_seal.json")
    omission_receipt = read_json(RESULTS / "omission_receipt.json")
    assert omission["sha256"] == omission_receipt["omission_seal_sha256"]
    checked_cpu += omission_receipt["checker_cpu_seconds"] + omission_receipt["review_cpu_seconds"]
    main_seal = outputs["main"]["bulk"][2]["sha256"]
    depth_seal = outputs["depth"]["bulk"][2]["sha256"]
    leaf_seal = outputs["leaf"]["bulk"][2]["sha256"]
    diagnostic_commands = [
        f"python3 -B scripts/work/W145/{name} {main_seal} {depth_seal}"
        for name in ("oracles.py", "enumerate_keys.py", "no_double.py")
    ] + [
        f"python3 -B scripts/work/W145/leaf_extend.py {leaf_seal}",
        f"python3 -B scripts/work/W145/leave_one_out.py {main_seal}",
        f"python3 -B scripts/work/W145/leave_one_out.py {main_seal} --review {omission['sha256']}",
        "python3 -B scripts/work/W145/reproduce.py",
        "python3 -B scripts/work/W145/verify_examples.py",
        "python3 -B scripts/work/W145/verify_bundle.py",
    ]
    for path in sorted(SCRIPT_ROOT.glob("*.py")):
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        scripts[path.name] = pin(path)
    other_sources = [
        ROOT / "scripts/work/W109" / name for name in
        ("common.py", "prepare.py", "rank_solver.py", "join_fixture.py", "join_screen.py")
    ] + [
        ROOT / "scripts/work/W076/qualify.py",
        ROOT / "scripts/work/W038/qualify.py",
        ROOT / "scripts/work/W013/qualify.py",
        ROOT / "scripts/work/W077/trades.py",
        ROOT / "scripts/work/W077/bound.py",
        ROOT / "scripts/work/W077/repair.py",
        ROOT / "scripts/work/W077/screen.py",
        ROOT / "scripts/work/W077/coverage.py",
    ]
    result_blobs = [row["receipt"] for row in outputs.values()] + list(extra.values())
    result_bytes = sum(row["bytes"] for row in result_blobs)
    assert all(row["bytes"] < 1024 ** 2 for row in result_blobs) and result_bytes < 5 * 1024 ** 2
    summary = {
        "python": sys.version.split()[0], "runtime_dependencies": "Python standard library",
        "corpora": [pin(path) for path in CORPORA.values()], "sources": scripts,
        "other_sources": [pin(path) for path in other_sources],
        "cohorts": outputs, "extra_receipts": extra,
        "extension_selection_seal": extension, "omission_seal": omission,
        "diagnostic_commands": diagnostic_commands,
        "source_separation": {"disjoint_spans": len(span_map), "distinct_base_slope_pairs": len(slopes),
                              "counts": count_extra(span_map)},
        "measured_checker_and_audit_cpu_seconds": checked_cpu,
        "result_bytes_before_manifest": result_bytes,
        "generated_bytes": extension["bytes"] + omission["bytes"] + sum(
            item["bytes"] for row in outputs.values() for item in row["bulk"]
        ),
    }
    write_json(RESULTS / "manifest.json", summary)
    manifest = pin(RESULTS / "manifest.json")
    assert manifest["bytes"] < 1024 ** 2 and result_bytes + manifest["bytes"] < 5 * 1024 ** 2
    print(f"{len(span_map)} disjoint source spans, {len(slopes)} distinct base slope pairs")
    print(f"{len(scripts)} scripts, {result_bytes + manifest['bytes']} compact result bytes, "
          f"{summary['generated_bytes']} bulk bytes, {checked_cpu:.3f} measured CPU s")
    print(f"manifest {manifest['sha256']}")


if __name__ == "__main__":
    main()
