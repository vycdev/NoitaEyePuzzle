#!/usr/bin/env python3
"""Serial, cached public-source survey for the Noita Eye puzzle (step 1341)."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
import hashlib
import gzip
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/outside_1341_20261116"
CACHE = ROOT / "generated/os1341"
DOMAINS = ("noitagame.com", "nollagames.com", "kloonigames.com", "hempuli.com")
START = datetime(2026, 11, 16, 22, 2, 33, tzinfo=timezone.utc).timestamp()
DEADLINE = START + 10800
FIELDS = "urlkey,timestamp,original,mimetype,statuscode,digest,length"
WORDS = re.compile(r"eye|glyph|cipher|secret|orb|alchem|puzzl|hidden|crypt|rune|test|backup|old|temp|\.zip$|\.swf$", re.I)
ASSETS = {".txt", ".js", ".zip", ".png", ".gif", ".wav", ".ogg", ".swf", ".pdf"}
_last_request = 0.0


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def pin(path):
    b = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}


def clock(stage, status, **detail):
    now = time.time()
    if now > DEADLINE:
        raise TimeoutError("step 1341 three-hour deadline reached")
    OUT.mkdir(parents=True, exist_ok=True)
    record = {"utc": datetime.fromtimestamp(now, timezone.utc).isoformat(),
              "elapsed_seconds": round(now - START, 3), "monotonic_seconds": time.monotonic(),
              "stage": stage, "status": status, **detail}
    with (OUT / "checkpoints.jsonl").open("a") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(json.dumps(record, ensure_ascii=False), flush=True)


def get(url, directory, label, maximum=32 * 1024 * 1024, timeout=35):
    """One GET per exact URL; cache HTTP error bodies as well as successful bodies."""
    global _last_request
    directory.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha256(url.encode()).hexdigest()[:16]
    base = directory / (label + "_" + key)
    meta_path = Path(str(base) + ".json")
    body_path = Path(str(base) + ".body")
    # Preserve/reuse the first HTTP receipt from the pre-fix filename writer.
    # with_suffix had incorrectly treated the domain's dot as a suffix.
    if not meta_path.exists():
        for existing in sorted(directory.glob("*.json")):
            candidate = json.loads(existing.read_text())
            if candidate.get("url") == url and "body" in candidate:
                meta_path = existing
                body_path = ROOT / candidate["body"]["path"]
                break
    if meta_path.exists():
        meta = json.loads(meta_path.read_text())
        assert meta["url"] == url
        if body_path.exists():
            assert pin(body_path)["sha256"] == meta["body"]["sha256"]
        return meta, body_path.read_bytes() if body_path.exists() else b""
    clock("network", "before_request", url=url)
    wait = max(0, _last_request + 2.1 - time.monotonic())
    if wait:
        time.sleep(wait)
    meta = {"url": url, "requested_utc": datetime.now(timezone.utc).isoformat(), "maximum_bytes": maximum}
    body = b""
    _last_request = time.monotonic()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "NoitaOutsideSourceSurvey/1341 (public read-only hobby research)",
                                                   "Accept-Encoding": "identity"})
        try:
            response = urllib.request.urlopen(req, timeout=timeout)
        except urllib.error.HTTPError as exc:
            response = exc
        with response:
            meta.update(status=response.code, final_url=response.geturl(), headers=dict(response.headers.items()))
            body = response.read(maximum + 1)
            if len(body) > maximum:
                meta["oversize"] = True
                body = body[:maximum]
            else:
                meta["oversize"] = False
    except Exception as exc:
        meta.update(status=None, error=type(exc).__name__ + ": " + str(exc))
    body_path.write_bytes(body)
    meta["body"] = pin(body_path)
    meta["elapsed_request_seconds"] = round(time.monotonic() - _last_request, 3)
    dump(meta_path, meta)
    with (CACHE / "requests.jsonl").open("a") as f:
        f.write(json.dumps(meta, ensure_ascii=False) + "\n")
    print(json.dumps({"url": url, "status": meta.get("status"), "bytes": len(body), "error": meta.get("error")}), flush=True)
    return meta, body


def parse_cdx(body):
    if body[:2] == b"\x1f\x8b":
        body = gzip.decompress(body)
    data = json.loads(body)
    if data == []:
        return []
    if not isinstance(data, list) or not data or not isinstance(data[0], list):
        raise ValueError("not a CDX JSON table")
    header = data[0]
    if not {"timestamp", "original", "digest", "mimetype", "statuscode"}.issubset(header):
        raise ValueError("CDX fields missing")
    rows = []
    for row in data[1:]:
        if not isinstance(row, list) or len(row) != len(header):
            raise ValueError("malformed CDX row or resume marker")
        record = dict(zip(header, row))
        if not re.fullmatch(r"\d{14}", record["timestamp"]):
            raise ValueError("malformed CDX timestamp")
        rows.append(record)
    return rows


def summary(rows):
    months = Counter(r["timestamp"][:6] for r in rows)
    by_url = defaultdict(list)
    for row in rows:
        by_url[row.get("urlkey", row["original"])].append(row)
    changes = Counter()
    opportunities = defaultdict(set)
    changed = defaultdict(set)
    for key, captures in by_url.items():
        successful = sorted((r for r in captures if r["statuscode"] == "200" and r["digest"] != "-"), key=lambda r: r["timestamp"])
        for before, after in zip(successful, successful[1:]):
            month = after["timestamp"][:6]
            opportunities[month].add(key)
            if before["digest"] != after["digest"]:
                changes[month] += 1
                changed[month].add(key)
    monthly = []
    for year in range(2019, 2022):
        for month in range(1, 13):
            m = f"{year}{month:02d}"
            selected = [r for r in rows if r["timestamp"].startswith(m)]
            monthly.append({"month": m, "captures": months[m], "distinct_urlkeys": len({r.get("urlkey", r["original"]) for r in selected}),
                            "digest_transitions": changes[m], "changed_urlkeys": len(changed[m]),
                            "urlkeys_with_previous_successful_capture": len(opportunities[m])})
    return {"captures": len(rows), "distinct_original_urls": len({r["original"] for r in rows}),
            "distinct_urlkeys": len(by_url), "mimetypes": dict(sorted(Counter(r["mimetype"] for r in rows).items())),
            "statuscodes": dict(sorted(Counter(r["statuscode"] for r in rows).items())),
            "extensions": dict(sorted(Counter(Path(urllib.parse.urlsplit(r["original"]).path).suffix.lower() or "(none)" for r in rows).items())),
            "monthly": monthly, "controls": [r for r in monthly if r["month"] in ("201906", "202106")],
            "interpretation": "Captures and observed digest changes only. Index absence does not establish deletion; digest changes can be ordinary site churn."}


def flag_rows(domain, rows):
    by_url = defaultdict(list)
    for r in rows:
        by_url[r.get("urlkey", r["original"])].append(r)
    flags = []
    for key, captures in sorted(by_url.items()):
        captures.sort(key=lambda r: r["timestamp"])
        good = [r for r in captures if r["statuscode"] == "200"]
        if not good:
            continue
        path = urllib.parse.urlsplit(good[0]["original"]).path
        reasons = []
        score = 0
        if WORDS.search(path):
            reasons.append("keyword_or_odd_path")
            score += 8
        if Path(path).suffix.lower() in ASSETS:
            reasons.append("nominated_non_html_extension")
            score += 2
        if "/." in path or "//" in path:
            reasons.append("unusual_path_shape")
            score += 4
        first, last = good[0]["timestamp"], good[-1]["timestamp"]
        if "20190101" < first[:8] <= "20210331" and "20200901" <= last[:8] < "20211231":
            span = (datetime.strptime(last[:8], "%Y%m%d") - datetime.strptime(first[:8], "%Y%m%d")).days
            if span <= 120:
                reasons.append("short_observed_window_not_proven_vanished")
                score += 3
        transitions = [(a, b) for a, b in zip(good, good[1:]) if a["digest"] != b["digest"] and "202009" <= b["timestamp"][:6] <= "202102"]
        if transitions:
            reasons.append("digest_changed_near_launch")
            score += 4
        if not reasons:
            continue
        chosen = transitions[0][1] if transitions else min(good, key=lambda r: abs(int(r["timestamp"][:8]) - 20201015))
        index = good.index(chosen)
        neighbours = good[max(0, index - 1):min(len(good), index + 2)]
        flags.append({"domain": domain, "urlkey": key, "original": chosen["original"], "first_success": first,
                      "last_success": last, "successful_captures": len(good), "score": score, "reasons": reasons,
                      "chosen": chosen, "neighbours": neighbours})
    return sorted(flags, key=lambda r: (-r["score"], r["original"]))


def cdx():
    clock("stage2", "start")
    results = []
    all_flags = []
    for domain in DOMAINS:
        good_body = None
        probes = []
        for scheme in ("http", "https"):
            query = urllib.parse.urlencode({"url": domain, "matchType": "domain", "output": "json", "from": "2019", "to": "2021",
                                           "collapse": "urlkey", "fl": FIELDS})
            url = f"{scheme}://web.archive.org/cdx/search/cdx?{query}"
            meta, body = get(url, CACHE / "cdx", domain + "_urlkey_" + scheme)
            probes.append(meta)
            try:
                if meta.get("status") == 200 and not meta.get("oversize"):
                    parsed = parse_cdx(body)
                    good_body = body
                    break
            except (ValueError, json.JSONDecodeError):
                pass
            # Back off after failure; the cached URL is never requested again.
            time.sleep(5)
        if good_body is None:
            results.append({"domain": domain, "status": "BLOCKED_CDX_NO_VALID_JSON", "distinct_urls": None,
                            "captures": None, "monthly": None, "file_types": None, "probes": probes})
            continue
        collapse_rows = parse_cdx(good_body)
        query = urllib.parse.urlencode({"url": domain, "matchType": "domain", "output": "json", "from": "2019", "to": "2021", "fl": FIELDS, "limit": "150000"})
        meta, body = get("https://web.archive.org/cdx/search/cdx?" + query, CACHE / "cdx", domain + "_full", maximum=64 * 1024 * 1024, timeout=60)
        try:
            if meta.get("status") != 200 or meta.get("oversize"):
                raise ValueError("full-capture query unavailable")
            rows = parse_cdx(body)
            if len(rows) >= 150000:
                raise ValueError("capture limit reached; full counts unavailable")
            report = {"domain": domain, "status": "OK", "collapsed_urlkeys": len(collapse_rows), "full_query": meta, **summary(rows)}
            flags = flag_rows(domain, rows)
            all_flags.extend(flags)
            report["flags"] = len(flags)
            dump(OUT / (domain + "_summary.json"), report)
            results.append(report)
        except (ValueError, json.JSONDecodeError) as exc:
            results.append({"domain": domain, "status": "PARTIAL_URLKEY_ONLY", "collapsed_urlkeys": len(collapse_rows),
                            "captures": None, "error": str(exc), "probes": probes, "full_query": meta})
    dump(OUT / "cdx_summary.json", results)
    dump(OUT / "flags.json", sorted(all_flags, key=lambda r: (-r["score"], r["original"])))
    clock("stage2", "checkpoint", domains_ok=sum(r["status"] == "OK" for r in results), flags=len(all_flags))


class SourceParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.comments, self.hidden, self.metadata, self.links, self.text = [], [], [], [], []

    def handle_comment(self, data):
        self.comments.append(data)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "hidden" in attrs or re.search(r"display\s*:\s*none|visibility\s*:\s*hidden", attrs.get("style", ""), re.I):
            self.hidden.append({"tag": tag, "attributes": attrs})
        if tag == "meta":
            self.metadata.append(attrs)
        for key in ("href", "src"):
            if key in attrs:
                self.links.append(attrs[key])

    def handle_data(self, data):
        if data.strip():
            self.text.append(data)


def inspect_body(body):
    text = body.decode("utf-8", errors="replace")
    parser = SourceParser()
    parser.feed(text)
    return {"comments": parser.comments, "hidden_elements": parser.hidden, "metadata": parser.metadata,
            "links": parser.links, "keyword_lines": [line for line in text.splitlines() if WORDS.search(line)],
            "text": "\n".join(parser.text)}


def snapshots():
    clock("stage3", "start")
    flags_path = CACHE / "flags_full.json"
    flags = json.loads((flags_path if flags_path.exists() else OUT / "flags.json").read_text())
    if not flags:
        dump(OUT / "snapshot_manifest.json", {"status": "NOT_RUN_NO_CDX_FLAGS", "snapshots": [], "count": 0})
        clock("stage3", "checkpoint", status_reason="No usable CDX flags; no guessed snapshots requested")
        return
    plan_path = OUT / "snapshot_plan.json"
    if not plan_path.exists():
        raise ValueError("Run os1341_rank.py first to record the ranked snapshot plan")
    plan = json.loads(plan_path.read_text())
    selected = [(entry["flag"], entry["row"], entry["url"]) for entry in plan["selected"]]
    assert len(selected) <= 60 and len({x[2] for x in selected}) == len(selected)
    receipts = []
    for i, (flag, row, url) in enumerate(selected):
        meta, body = get(url, CACHE / "snap", f"s{i:02d}", maximum=2 * 1024 * 1024 - 1)
        receipt = {"index": i, "flag_original": flag["original"], "timestamp": row["timestamp"], **meta}
        if meta.get("status") == 200 and not meta.get("oversize") and urllib.parse.urlsplit(meta.get("final_url", "")).hostname == "web.archive.org":
            inspection = inspect_body(body)
            inspection_path = CACHE / "snap" / f"s{i:02d}_inspection.json"
            dump(inspection_path, inspection)
            receipt["inspection"] = pin(inspection_path)
        receipts.append(receipt)
        # Checkpoint every response, allowing an interrupted survey to resume
        # entirely from cache without exceeding the 60-URL request menu.
        dump(OUT / "snapshot_manifest.json", {"status": "FETCHING", "count": len(receipts), "snapshots": receipts})
        if meta.get("status") != 200:
            time.sleep(5)
    dump(OUT / "snapshot_manifest.json", {"status": "FETCHED_REVIEW_REQUIRED", "count": len(receipts), "snapshots": receipts})
    clock("stage3", "checkpoint", attempted=len(receipts))


def stage4():
    clock("stage4", "start", chosen="Current official-domain robots.txt and declared sitemap discovery")
    records = []
    for domain in DOMAINS:
        url = "https://" + domain + "/robots.txt"
        meta, body = get(url, CACHE / "live", domain + "_robots", maximum=1024 * 1024)
        record = {"kind": "robots", "domain": domain, **meta}
        declared = []
        if meta.get("status") == 200 and not meta.get("oversize"):
            declared = re.findall(r"^Sitemap:\s*(https?://\S+)", body.decode("utf-8", errors="replace"), re.I | re.M)
            record["declared_sitemaps"] = declared
        records.append(record)
        # Only public, explicitly declared maps on the same developer domain.
        for j, sitemap in enumerate(declared[:2]):
            host = urllib.parse.urlsplit(sitemap).hostname or ""
            if host != domain and not host.endswith("." + domain):
                continue
            smeta, sbody = get(sitemap, CACHE / "live", domain + f"_sitemap{j}", maximum=2 * 1024 * 1024 - 1)
            records.append({"kind": "declared_sitemap", "domain": domain, **smeta})
    # Follow the concrete stage-3 source candidate on its current public page
    # to distinguish a vanished comment from a still-present one. No extra
    # Wayback snapshot is requested beyond the fixed 60-URL menu.
    meta, body = get("https://noitagame.com/release_notes/", CACHE / "live", "noitagame_release_notes", maximum=2 * 1024 * 1024 - 1)
    records.append({"kind": "candidate_current_source_check", "domain": "noitagame.com", **meta})
    dump(OUT / "stage4_manifest.json", records)
    clock("stage4", "checkpoint", requests=len(records))


def offline():
    clock("verification", "start")
    checks = []
    for meta_path in sorted((CACHE / "cdx").glob("*.json")):
        meta = json.loads(meta_path.read_text())
        body_path = ROOT / meta["body"]["path"]
        assert pin(body_path) == meta["body"]
        record = {"metadata": str(meta_path.relative_to(ROOT)), "hash_ok": True}
        try:
            rows = parse_cdx(body_path.read_bytes())
            record.update(valid_cdx=True, rows=len(rows))
            if "_full_" in meta_path.name:
                domain = meta_path.name.split("_full_")[0]
                expected = json.loads((OUT / (domain + "_summary.json")).read_text())
                actual = summary(rows)
                assert all(expected[k] == v for k, v in actual.items())
                record["offline_summary_matches"] = True
        except (ValueError, json.JSONDecodeError) as exc:
            record.update(valid_cdx=False, parse_error=type(exc).__name__)
        checks.append(record)
    dump(OUT / "offline_replay.json", {"checks": checks, "valid_cdx_responses": sum(c["valid_cdx"] for c in checks),
                                      "summary_replay_status": "PASS" if any(c.get("offline_summary_matches") for c in checks) else "BLOCKED_NO_VALID_CDX_RESPONSE"})
    manifest = [pin(p) for p in sorted(CACHE.rglob("*")) if p.is_file()]
    dump(OUT / "cache_manifest.json", manifest)
    clock("verification", "checkpoint", cache_files=len(manifest))


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    (CACHE / ".gitignore").write_text("*\n")
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("cdx", "snapshots", "stage4", "offline", "checkpoint"))
    parser.add_argument("--label", default="stage1")
    args = parser.parse_args()
    if args.stage == "checkpoint":
        clock(args.label, "checkpoint")
    else:
        {"cdx": cdx, "snapshots": snapshots, "stage4": stage4, "offline": offline}[args.stage]()


if __name__ == "__main__":
    main()
