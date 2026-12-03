"""Verify the earlier-cut alias in full printed lines and pin W128 artifacts."""

import ast
from pathlib import Path

from replay import physical_tokens
from screen import BOOK, BULK, LETTERS, RESULTS, ROOT, digest, read, utc, write


SCRIPT_NAMES = ("acquisition", "alternating", "closeout", "hidden_roles", "marker_free", "replay", "role_alias",
                "screen", "seams", "source_followups", "split_carriers", "stem_bank", "transport")
RECEIPT_NAMES = ("acquisition", "alternating", "corpus", "hidden_roles", "locality", "marker_free", "profile_null",
                 "replay", "role_alias", "seams", "separate_bridges", "split_carriers", "stem_bank",
                 "synthetic", "transport")
BULK_NAMES = ("inputs", "answers", "predictions", "seal")


def earlier_cut_check():
    verse, _ = physical_tokens()
    answer = read(BULK / "answers.json")
    actual_ordinary, actual_suffix = answer["charts"]
    alternate = read(RESULTS / "seams.json")["primary_replay"]["-1"]["full_compatible_charts"]
    token_chars = 0
    printed_chars = 0
    stems = 0
    for cell in answer["cells"]:
        suffix_width = 1 if cell["role"] < 2 else 3
        token = cell["spelling"]
        end_stem = len(token) - suffix_width
        carrier = cell["carrier"]
        raw = verse[carrier["line"]]
        prefix = "".join(letter for letter in raw[:carrier["start"]] if letter in LETTERS)
        rest = "".join(letter for letter in raw[carrier["stop"]:] if letter in LETTERS)
        assert all(alternate[0][letter] == actual_ordinary[letter] for letter in token[:end_stem - 1])
        ordinary = [actual_ordinary[letter] for letter in prefix]
        ordinary += [82, *[actual_ordinary[letter] for letter in token[:end_stem - 1]]]
        shifted = ordinary + [alternate[1][letter] for letter in token[end_stem - 1:]]
        shifted.extend([82, *[actual_ordinary[letter] for letter in rest]])
        assert shifted == cell["printed"]
        moved = token[end_stem - 1]
        assert alternate[1][moved] == actual_ordinary[moved]
        assert all(alternate[1][letter] == actual_suffix[letter] for letter in token[end_stem:])
        printed_chars += len(shifted)
        token_chars += len(token)
        stems += 1
    assert len(set(alternate[1].values())) == len(LETTERS)
    return {"rows_with_shifted_cut": stems, "total_printed_glyphs": printed_chars,
            "token_glyphs": token_chars}


def item(path):
    return {"path": str(path.relative_to(ROOT)), "sha256": digest(path), "bytes": path.stat().st_size}


def detect_summary():
    main = read(RESULTS / "synthetic.json")
    exact = [main["results"]["two-role"]["counts"][f"half{half}-fourth"].get("exact", 0)
             for half in (1, 2)]
    earlier = [main["results"]["earlier-split"]["counts"][f"half{half}-fourth"].get("exact", 0)
               for half in (1, 2)]
    corpus = read(RESULTS / "corpus.json")
    assert exact == earlier == [16, 16] and not main["synthetic_threshold_passed"]
    assert corpus["observed"]["pooled"]["grids"] == 189
    assert not read(RESULTS / "profile_null.json")["robust_enrichment"]
    assert read(RESULTS / "split_carriers.json")["capacities"]["128"]["disjoint_lower_bound"] == 0
    assert read(RESULTS / "separate_bridges.json")["first_qualified_rung"] == 1
    assert read(RESULTS / "transport.json")["first_qualifier"] == {"greedy": 4, "uniform": 16}
    assert read(RESULTS / "alternating.json")["first_qualified_rung"] == 64
    return {"primary_true_fourths": exact, "primary_earlier_fourths": earlier,
            "primary_synthetic_screen": "failed", "owner_recovery_gate": "unused"}


def main():
    scripts = [Path(__file__).parent / f"{name}.py" for name in SCRIPT_NAMES]
    for file in scripts:
        contents = file.read_text(encoding="utf-8")
        ast.parse(contents, filename=str(file), feature_version=(3, 9))
        assert contents.endswith("\n") and all(line.rstrip() == line for line in contents.splitlines())
    compact = [item(RESULTS / f"{name}.json") for name in RECEIPT_NAMES]
    bulk = [item(BULK / f"{name}.json") for name in BULK_NAMES]
    main_stats = read(RESULTS / "synthetic.json")
    assert bulk[0]["sha256"] == main_stats["seal"]["inputs_sha256"]
    assert bulk[1]["sha256"] == main_stats["answers_sha256"]
    assert bulk[2]["sha256"] == main_stats["seal"]["predictions_sha256"]
    result = {
        "utc": utc(),
        "pinned_source": item(BOOK),
        "scripts": list(map(item, scripts)),
        "compact_receipts": compact,
        "reproducible_bulk_files": bulk,
        "regenerate_bulk_in_order": [f"python3 -B scripts/work/W128/screen.py {op}"
                                     for op in ("generate", "predict")],
        "volatile_bulk_fields": {"seal.json": ["utc"]},
        "complete_earlier_cut_replay": earlier_cut_check(),
        "cross_check": detect_summary(),
    }
    assert all(receipt["bytes"] < 2 ** 20 for receipt in compact)
    assert sum(receipt["bytes"] for receipt in compact) < 5 * 2 ** 20
    write(RESULTS / "receipt.json", result)
    print(result["complete_earlier_cut_replay"], sum(receipt["bytes"] for receipt in compact))


if __name__ == "__main__":
    main()
