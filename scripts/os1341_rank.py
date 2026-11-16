#!/usr/bin/env python3
"""Rank recorded CDX flags before fetching their bytes; no live requests."""
from collections import Counter, defaultdict
from datetime import datetime
import csv
import importlib.util
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("survey", ROOT / "scripts/os1341_survey.py")
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


def main():
    s.clock("stage3_selection", "start")
    source = s.OUT / "flags.json"
    original = s.CACHE / "flags_initial.json"
    if not original.exists():
        original.write_bytes(source.read_bytes())
    rows_by_domain = {}
    for domain in s.DOMAINS:
        report = json.loads((s.OUT / (domain + "_summary.json")).read_text())
        rows_by_domain[domain] = s.parse_cdx((ROOT / report["full_query"]["body"]["path"]).read_bytes())
    all_flags = []
    for domain, rows in rows_by_domain.items():
        by_key = defaultdict(list)
        for row in rows:
            by_key[row["urlkey"]].append(row)
        flags = s.flag_rows(domain, rows)
        flagged = {f["urlkey"] for f in flags}
        # Include other successful non-HTML media, not just the nominated suffixes.
        for key, captures in by_key.items():
            good = sorted([r for r in captures if r["statuscode"] == "200"], key=lambda r: r["timestamp"])
            if key in flagged or not good:
                continue
            media = [r for r in good if r["mimetype"] not in ("text/html", "warc/revisit", "unk", "-")]
            if not media:
                continue
            chosen = min(media, key=lambda r: abs((datetime.strptime(r["timestamp"][:8], "%Y%m%d") - datetime(2020, 10, 15)).days))
            flags.append({"domain": domain, "urlkey": key, "original": chosen["original"], "first_success": good[0]["timestamp"],
                          "last_success": good[-1]["timestamp"], "successful_captures": len(good), "score": 1,
                          "reasons": ["other_non_html_mimetype"], "chosen": chosen, "neighbours": []})
        for flag in flags:
            good = sorted([r for r in by_key[flag["urlkey"]] if r["statuscode"] == "200"], key=lambda r: r["timestamp"])
            path = urlsplit(flag["original"]).path.lower()
            score = 0
            rationale = []
            for expression, weight, reason in [
                (r"eye|glyph|cipher|secret|alchem|hidden|crypt|rune", 80, "strong_puzzle_path"),
                (r"noita|fallingeverything", 60, "named_Noita_path"),
                (r"puzzl|/temp/|test", 30, "puzzle_or_test_path"),
                (r"\.txt$|\.js$|\.json$|\.pdf$", 20, "small_text_or_script"),
            ]:
                if re.search(expression, path):
                    score += weight
                    rationale.append(reason)
            if domain in ("noitagame.com", "nollagames.com"):
                score += 35
                rationale.append("official_Noita_or_Nolla_domain")
            if "digest_changed_near_launch" in flag["reasons"]:
                score += 12
            if "short_observed_window_not_proven_vanished" in flag["reasons"]:
                score += 4
            if flag["chosen"]["mimetype"] in ("text/html", "text/plain", "application/javascript", "text/javascript", "application/rss+xml"):
                score += 10
            # Feed/embed/trackback copies have less independent source value.
            if re.search(r"/feed/?$|/embed/?$|/trackback/?$|/amp/?$", path):
                score -= 45
                rationale.append("syndication_or_mirror_penalty")
            if re.search(r"\.zip$", path):
                score -= 10
            if re.search(r"\.exe$|\.dll$", path):
                score -= 100
                rationale.append("executable_not_prioritised")
            flag["selection_score"] = score
            flag["selection_rationale"] = rationale
            # Prefer an actual late-2020 capture; retain immediately adjacent
            # different digests on either side for a meaningful content diff.
            target = flag["chosen"]
            launch = [r for r in good if "202009" <= r["timestamp"][:6] <= "202102"]
            if launch:
                target = min(launch, key=lambda r: abs((datetime.strptime(r["timestamp"][:8], "%Y%m%d") - datetime(2020, 10, 15)).days))
            i = good.index(target)
            neighbours = []
            for sequence in (reversed(good[:i]), iter(good[i+1:])):
                neighbour = next((r for r in sequence if r["digest"] != target["digest"] and r["digest"] != "-"), None)
                if neighbour:
                    neighbours.append(neighbour)
            flag["chosen"] = target
            flag["neighbours"] = neighbours
        all_flags.extend(flags)
    all_flags.sort(key=lambda f: (-f["selection_score"], f["domain"], f["original"]))
    s.dump(s.CACHE / "flags_full.json", all_flags)
    compact = [{k: f[k] for k in ("domain", "urlkey", "original", "first_success", "last_success", "successful_captures", "reasons", "selection_score")} |
               {"selected_timestamp": f["chosen"]["timestamp"], "selected_mimetype": f["chosen"]["mimetype"]} for f in all_flags]
    # Per-domain TSVs keep each compact receipt below the artifact size cap.
    lists = []
    for domain in s.DOMAINS:
        path = s.OUT / ("flags_" + domain + ".tsv")
        lists.append(str(path.relative_to(ROOT)))
        with path.open("w") as stream:
            fields = list(compact[0])
            writer = csv.DictWriter(stream, fieldnames=fields, delimiter="\t", lineterminator="\n")
            writer.writeheader()
            for row in compact:
                if row["domain"] == domain:
                    writer.writerow(row | {"reasons": ";".join(row["reasons"])})
    legacy_list = s.OUT / "flags.tsv"
    if legacy_list.exists():
        (s.CACHE / "flags_expanded_first.tsv").write_bytes(legacy_list.read_bytes())
        legacy_list.unlink()
    s.dump(source, {"initial_flags": len(json.loads(original.read_text())), "expanded_flags": len(all_flags),
                    "by_domain": dict(Counter(f["domain"] for f in all_flags)),
                    "by_reason": dict(Counter(r for f in all_flags for r in f["reasons"])),
                    "full_record": s.pin(s.CACHE / "flags_full.json"), "initial_record": s.pin(original),
                    "compact_lists": lists,
                    "interpretation": "Overlapping retrieval flags, not discoveries. One-capture windows cannot establish vanished pages; a digest transition is not yet a semantic change."})
    selected, excluded, seen = [], [], set()
    for flag in all_flags:
        for row in [flag["chosen"], *flag["neighbours"]]:
            url = f'https://web.archive.org/web/{row["timestamp"]}id_/{row["original"]}'
            if url in seen:
                continue
            seen.add(url)
            # WARC length is compressed; a large value is a conservative reason
            # to skip, while a small value never guarantees a small response.
            if row["length"].isdigit() and int(row["length"]) >= 2 * 1024 * 1024:
                excluded.append({"url": url, "reason": "CDX_WARC_length_at_least_2MiB", "length": row["length"]})
                continue
            selected.append({"rank": len(selected) + 1, "flag": flag, "row": row, "url": url})
            if len(selected) >= 60:
                break
        if len(selected) >= 60:
            break
    plan = {"rule": "Descending source-relevance score, lexical tie-break, selected capture then closest prior/subsequent different-digest captures; skip known >=2MiB WARC records; max 60 exact snapshot URLs.",
            "maximum_snapshots": 60, "maximum_each_bytes": 2 * 1024 * 1024 - 1,
            "rank_is_exploratory": True, "not_selected_from_snapshot_contents": True,
            "selected": selected, "known_oversize_excluded_before_selection_end": excluded}
    plan_path = s.OUT / "snapshot_plan.json"
    if plan_path.exists():
        assert json.loads(plan_path.read_text()) == plan, "preserve existing selection; do not silently rerank after fetching"
    else:
        s.dump(plan_path, plan)
    s.clock("stage3_selection", "checkpoint", flags=len(all_flags), selected=len(selected), known_oversize_skips=len(excluded))
    for entry in selected:
        print(entry["rank"], entry["flag"]["selection_score"], entry["url"])


if __name__ == "__main__":
    main()
