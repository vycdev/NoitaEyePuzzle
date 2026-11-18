"""Write the per-letter and per-pass NAMES83 tables and verify frozen pins."""
import csv

from nm1399_run import GLYPHS, LANGUAGES, OUT, ROOT, checkpoint, clock, load, verify


def write_root_tables(stage):
    cases = stage["cases"]
    with (OUT / "ROOT_ROWS.tsv").open("w", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(["letter", *[f"{lang}_{mode}" for lang in LANGUAGES
                                     for mode in ("unknown_1397", "planted", "deranged")]])
        for x, glyph in enumerate(GLYPHS):
            row = [glyph if glyph != " " else "space"]
            for lang in LANGUAGES:
                case = cases[lang]
                wrong = case["wrong"]
                if wrong["counts_reconciled"]:
                    wrong_count = wrong["rows"][x]
                else:
                    wrong_count = "UNSAT before index" if case["wrong_status"] == "UNSAT" and not wrong["rows"] else "unreconciled"
                row.extend([case["historical_unknown"][x], case["right"]["rows"][x], wrong_count])
            writer.writerow(row)

    with (OUT / "ROOT_PASSES.tsv").open("w", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(["language", "names", "pass", "seconds", "rows_removed", "rows_remaining"])
        for lang in LANGUAGES:
            case = cases[lang]
            for mode in ("right", "wrong"):
                root = case[mode]
                writer.writerow([lang, mode, "setup", f"{root['setup_seconds']:.6f}", "",
                                 sum(root["initial_rows"]) if root["initial_rows"] else "UNSAT before index"])
                for i, record in enumerate(root["passes"], start=1):
                    writer.writerow([lang, mode, i, f"{record['seconds']:.6f}",
                                     record["rows_removed"], sum(record["rows"])])


def main():
    clock("before_final_pin_audit")
    build = load(OUT / "BUILD.json")
    freeze = load(OUT / "FREEZE.json")
    manifest = load(OUT / "BULK_MANIFEST.json")
    pins = [*build["baseline"], build["changed"], build["binary"], build["diff"], *manifest["files"]]
    for key in ("tables", "plants", "inputs", "historical_receipts"):
        pins.extend(freeze[key].values())
    unique = {}
    for item in pins:
        path = item["path"]
        if path in unique:
            assert unique[path] == item, path
        else:
            unique[path] = verify(ROOT / path, item)
    if (OUT / "STAGE1.json").exists():
        stage = load(OUT / "STAGE1.json")
        write_root_tables(stage)
        for lang in LANGUAGES:
            for cap in (600, 1800):
                path = OUT / f"SEAL_{lang}_all_{cap}.json"
                if path.exists():
                    assert load(path)["root"]["rows"] == stage["cases"][lang]["right"]["rows"]
    checkpoint("CLOSE_DATA", status="PASS", checked_artifacts=len(unique))


if __name__ == "__main__":
    main()
