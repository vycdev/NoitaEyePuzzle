"""Inspect two source-selected May WAK members; no game code execution.

Metadata and exact lexical locations only. Semantic findings require manual
review of the selected source; lexical matches alone are not an Eye link.
"""

import argparse
import hashlib
import json
from pathlib import Path
import re

from historical_wak_source import read_index

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "results/historical_wand_selector_v1"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def inspect_selected():
    scope_bytes = (RECORD / "SCOPE.json").read_bytes()
    scope = json.loads(scope_bytes)
    archive = ROOT / scope["archive"]
    size = archive.stat().st_size
    with archive.open("rb") as f:
        archive_hash = hashlib.file_digest(f, "sha256").hexdigest()
        assert size == scope["expected_bytes"]
        assert archive_hash == scope["expected_sha256"]
        f.seek(0)
        first, entries = read_index(f, size, scope["expected_entries"])
        selected = scope["members"]
        assert len(selected) == len(set(selected)) == 2
        total = sum(entries[name]["bytes"] for name in selected if name in entries)
        assert total <= scope["max_member_bytes_total"]
        members, sources = [], {}
        patterns = {
            "threshold_83": r"Random\s*\(\s*0\s*,\s*100\s*\)\s*<\s*83\b",
            "capacity_clamp_26": r'clamp\s*\(\s*gun\["deck_capacity"\]\s*,\s*2\s*,\s*26\s*\)',
            "capacity_eligibility_9": r"deck_capacity\s*<=\s*9\b",
            "modifier_enum": r"(?m)^\s*ACTION_TYPE_MODIFIER\s*=\s*(\d+)\b",
            "draw_many_enum": r"(?m)^\s*ACTION_TYPE_DRAW_MANY\s*=\s*(\d+)\b",
        }
        for name in selected:
            if name not in entries:
                members.append({"name": name, "present": False})
                continue
            entry = entries[name]
            f.seek(entry["offset"])
            raw = f.read(entry["bytes"])
            assert len(raw) == entry["bytes"]
            text = raw.decode("utf-8-sig")
            sources[name] = text
            hits = {}
            for key, pattern in patterns.items():
                hits[key] = [{"line": text.count("\n", 0, match.start()) + 1,
                              "character_offset": match.start(),
                              **({"enum_value": int(match.group(1))}
                                 if match.lastindex else {})}
                             for match in re.finditer(pattern, text)]
            members.append({**entry, "present": True, "sha256": sha(raw),
                            "lines": len(text.splitlines()), "lexical_hits": hits})
    result = {
        "schema": "historical-wand-selector-result-v1",
        "status": "SELECTED_SOURCE_METADATA",
        "archive_sha256": archive_hash, "archive_bytes": size,
        "entry_count": len(entries), "index_bytes": first,
        "members": members, "member_bytes_read": total,
        "scope_sha256": sha(scope_bytes),
        "source_sha256": sha(Path(__file__).read_bytes()),
        "index_reader_sha256": sha((ROOT / "scripts/historical_wak_source.py").read_bytes()),
        "limits": "Lexical hits may occur in comments; manual source review establishes active code and semantics. No source bodies saved, game code executed or Eye corpus opened.",
    }
    return result, sources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--show-context", action="store_true",
                        help="Print a bounded threshold window from the two allowlisted members only")
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    result, sources = inspect_selected()
    with args.output.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2)
        f.write("\n")
    print(json.dumps(result, indent=2))
    if args.show_context:
        for member in result["members"]:
            if member["present"]:
                lines = sources[member["name"]].splitlines()
                for hit in member["lexical_hits"]["threshold_83"]:
                    lo, hi = max(0, hit["line"] - 16), min(len(lines), hit["line"] + 16)
                    print(member["name"])
                    for i in range(lo, hi):
                        print(f"{i + 1}: {lines[i]}")


if __name__ == "__main__":
    main()
