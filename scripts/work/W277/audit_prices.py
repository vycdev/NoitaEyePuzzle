"""Drive the independent integer check of the stored unrestricted price bounds."""

from argparse import ArgumentParser
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[3]
BULK = ROOT / "generated/work_W277"
OUT = ROOT / "results/work/W277"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    parser = ArgumentParser()
    parser.add_argument("--utc", required=True)
    args = parser.parse_args()
    audit = read(OUT / "native_audit.json")
    rows = []
    for arm in ("first9", "first5"):
        result = read(OUT / f"price_{arm}.json")
        proof = result["certificate"]
        strict = read(BULK / f"{arm}_csv_strict.json")
        assert strict == read(BULK / f"{arm}_physical_strict.json")
        payload = [[proof["slots"], proof["scale"], proof["price"], proof["total"], len(strict)],
                   proof["weights"], *([len(bag), *bag] for bag in strict)]
        cert = BULK / f"checked_price_{arm}.txt"
        cert.write_text("".join(" ".join(map(str, row)) + "\n" for row in payload),
                        encoding="utf-8")
        for name in audit["catalogs"][arm]["files"]:
            response = subprocess.run([BULK / "verify_price", cert, BULK / name],
                                      check=True, capture_output=True, text=True)
            count, cheap, total, bound, cpu = response.stdout.split()
            assert int(count) == result["complete_catalog_rows"]
            assert (int(cheap), int(total), int(bound)) == (
                len(strict), proof["total"], proof["lower_bound"])
            rows.append({"arm": arm, "catalog": name, "columns": int(count),
                         "strict": int(cheap), "integer_total": int(total),
                         "verified_lower_bound": int(bound), "cpu_seconds": float(cpu)})
    output = {"utc": args.utc, "checks": rows}
    (OUT / "price_replay.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(output, flush=True)


if __name__ == "__main__":
    main()
