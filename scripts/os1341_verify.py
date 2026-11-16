#!/usr/bin/env python3
"""Independent offline receipts and raw comment handoff for the puzzle survey."""
import base64
from collections import Counter
from datetime import datetime
from email.utils import parsedate_to_datetime
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("survey", ROOT / "scripts/os1341_survey.py")
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


def source_comment(body):
    found = [m for m in re.finditer(rb"<!--(.*?)-->", body, re.S) if b"Welcome" in m.group(1) and b"inquisitive" in m.group(1)]
    assert len(found) == 1
    match = found[0]
    return match.group(1), match.start(1), match.end(1)


def main():
    s.clock("independent_checks", "start")
    # Meaningful parser controls: a duplicate payload, changed digest,
    # non-200 capture and two calendar controls; HTML failures must not be [].
    header = s.FIELDS.split(",")
    toy = [header,
           ["com,example)/a", "20190601000000", "http://example.com/a", "text/html", "200", "A", "10"],
           ["com,example)/a", "20190602000000", "http://example.com/a", "text/html", "200", "A", "10"],
           ["com,example)/a", "20201001000000", "http://example.com/a", "text/html", "200", "B", "10"],
           ["com,example)/b", "20210601000000", "http://example.com/b", "text/plain", "404", "C", "10"]]
    parsed = s.parse_cdx(json.dumps(toy).encode())
    assert s.parse_cdx(gzip.compress(json.dumps(toy).encode())) == parsed
    report = s.summary(parsed)
    assert report["captures"] == 4 and report["distinct_urlkeys"] == 2
    assert [r["captures"] for r in report["controls"]] == [2, 1]
    october = next(r for r in report["monthly"] if r["month"] == "202010")
    assert october["changed_urlkeys"] == 1 and october["digest_transitions"] == 1
    assert s.parse_cdx(b"[]") == []
    rejected = False
    try:
        s.parse_cdx(b"<html>503 Temporarily Offline</html>")
    except ValueError:
        rejected = True
    assert rejected
    independent = []
    stats = []
    for domain in s.DOMAINS:
        original = json.loads((s.OUT / (domain + "_summary.json")).read_text())
        raw = (ROOT / original["full_query"]["body"]["path"]).read_bytes()
        data = json.loads(gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else raw)
        # Deliberately avoid the production parser/summary for this recount.
        position = {name: i for i, name in enumerate(data[0])}
        rows = data[1:]
        months = Counter(row[position["timestamp"]][:6] for row in rows)
        urls = {row[position["urlkey"]] for row in rows}
        spellings = {row[position["original"]] for row in rows}
        mimes = Counter(row[position["mimetype"]] for row in rows)
        assert all("2019" <= row[position["timestamp"]][:4] <= "2021" for row in rows)
        assert len(rows) == original["captures"]
        assert len(urls) == original["distinct_urlkeys"] == original["collapsed_urlkeys"]
        assert len(spellings) == original["distinct_original_urls"]
        assert dict(mimes) == original["mimetypes"]
        assert all(months[record["month"]] == record["captures"] for record in original["monthly"])
        independent.append({"domain": domain, "captures": len(rows), "canonical_urlkeys": len(urls),
                            "original_url_spellings": len(spellings), "monthly_and_mimetype_recount": "PASS"})
        by_day = Counter(row[position["timestamp"]][:8] for row in rows)
        flags = [f for f in json.loads((s.CACHE / "flags_full.json").read_text()) if f["domain"] == domain]
        stats.append({"domain": domain, "most_captured_days": by_day.most_common(5),
                      "october_2_2020_captures": by_day["20201002"],
                      "flag_count": len(flags), "single_successful_capture_flags": sum(f["successful_captures"] == 1 for f in flags),
                      "reasons": dict(Counter(reason for f in flags for reason in f["reasons"])),
                      "october_2019_and_2021_supplemental_descriptive_controls": [r for r in original["monthly"] if r["month"] in ("201910", "202110")]})
    manifest = json.loads((s.OUT / "snapshot_manifest.json").read_text())
    plan = json.loads((s.OUT / "snapshot_plan.json").read_text())["selected"]
    snapshot_checks = []
    for record, selection in zip(manifest["snapshots"], plan):
        assert record["url"] == selection["url"]
        assert s.pin(ROOT / record["body"]["path"]) == record["body"]
        if record.get("status") == 200:
            body = (ROOT / record["body"]["path"]).read_bytes()
            assert len(body) < 2 * 1024 * 1024 and not record["oversize"]
            digest = base64.b32encode(hashlib.sha1(body).digest()).decode().rstrip("=")
            assert digest == selection["row"]["digest"]
            headers = {k.lower(): v for k, v in record["headers"].items()}
            assert parsedate_to_datetime(headers["memento-datetime"]).strftime("%Y%m%d%H%M%S") == record["timestamp"]
            snapshot_checks.append(record["index"] + 1)
    assert len(plan) == 60 and len({entry["url"] for entry in plan}) == 60
    # Extract the actual source bytes, preserving CRLFs, whitespace and typos.
    candidates = s.CACHE / "candidates"
    candidates.mkdir(exist_ok=True)
    occurrences = []
    texts = []
    for number in (35, 34, 36):
        record = manifest["snapshots"][number-1]
        raw = (ROOT / record["body"]["path"]).read_bytes()
        text, lo, hi = source_comment(raw)
        texts.append(text)
        occurrences.append({"snapshot": number, "timestamp": record["timestamp"], "url": record["url"],
                            "source_body": record["body"], "comment_byte_start": lo, "comment_byte_end": hi})
    assert len(set(texts)) == 1
    comment_path = candidates / "seeker_comment_verbatim.txt"
    comment_path.write_bytes(texts[0])
    text = texts[0].decode("ascii")
    assert "knwo" in text and "Elixer" in text
    live = [r for r in json.loads((s.OUT / "stage4_manifest.json").read_text()) if r["kind"] == "candidate_current_source_check"][0]
    current_comment, _, _ = source_comment((ROOT / live["body"]["path"]).read_bytes())
    assert current_comment == texts[0]
    # Prior-record lookup excludes owned outputs and forbidden concurrent paths.
    notes = subprocess.check_output(["git", "ls-files", "notes"], cwd=ROOT, text=True).splitlines()
    excluded = ("mr1338", "ls1339", "tl1340", "trajlazy_1340", "tctime_1298_resume", "tc1326")
    prior = [name for name in notes if name.endswith(".md") and not name.startswith("notes/pending/")
             and name != "notes/OUTSIDE_SOURCES_20261116.md" and not any(word in name.lower() for word in excluded)]
    phrase = re.compile(r"Celestial Ruby|The Elixer|Welcome fellow seeker|inquisitive mind", re.I)
    hits = [name for name in prior if phrase.search((ROOT / name).read_text(errors="replace"))]
    handoff = {"id": "OS1341-C01", "kind": "developer_website_hidden_comment_crib_candidate",
               "preview_under_25_words": "Welcome fellow seeker of knowledge",
               "verbatim": s.pin(comment_path), "source_characters_with_outer_CRLF": len(text), "whitespace_words": len(text.split()),
               "alphabetic_characters": sum(c.isalpha() for c in text),
               "occurrences": occurrences, "current_source": live["body"], "same_comment_on_current_page": True,
               "prior_record_lookup": {"allowed_notes": len(prior), "matching_notes": hits,
                                       "scope": "Exact phrase lookup in allowed tracked notes; no community novelty claim or exhaustive old-code-string search."},
               "preserve_spelling": ["knwo", "Elixer"], "normalisation": "NONE; raw ASCII/CRLF comment bytes only",
               "eye_connection": "NOT_ESTABLISHED", "furnishes_fixed_cipher_or_key": False,
               "literal_trials": 0, "eye_reads_or_fits": 0,
               "handoff": "notes/pending/step1341_IDEAS_ROWS.md; candidate source for lanes 1-2, not an approved alignment or decrypted passage",
               "reason_no_literal_trial": "No source-specified cipher, key, framing or plaintext alignment; using the prose as a guessed key would invent a trial. The task expressly permits crib handoff instead."}
    s.dump(s.OUT / "candidate_manifest.json", handoff)
    requests = [json.loads(line) for line in (s.CACHE / "requests.jsonl").read_text().splitlines()]
    times = [datetime.fromisoformat(r["requested_utc"]).timestamp() for r in requests]
    spacings = [b-a for a,b in zip(times, times[1:])]
    assert min(spacings) >= 2, min(spacings)
    assert len({r["url"] for r in requests}) == len(requests), "cached URL was re-requested"
    s.dump(s.OUT / "verification.json", {"independent_full_CDX_recounts": independent, "parser_controls": "PASS",
               "successful_snapshot_payload_sha1_and_memento_checks": len(snapshot_checks), "snapshot_numbers_checked": snapshot_checks,
               "max_snapshot_bytes": max(r["body"]["bytes"] for r in manifest["snapshots"]),
               "snapshot_requests": len(plan), "cached_GET_request_units": len(requests),
               "minimum_seconds_between_recorded_GET_starts": min(spacings), "duplicate_requested_URLs": 0,
               "all_successful_snapshots_under_2MiB": True, "candidate_exact_raw_bytes_and_current_match": "PASS",
               "eye_inputs_read": 0, "eye_trials": 0,
               "baseline_git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()})
    s.dump(s.OUT / "churn_and_sampling.json", stats)
    s.clock("independent_checks", "checkpoint", cdx_captures=sum(r["captures"] for r in independent),
            successful_snapshots=len(snapshot_checks), candidate_words=len(text.split()), cached_requests=len(requests))


if __name__ == "__main__":
    main()
