"""Check the frozen W4 wires and account for retained step 1927 evidence."""

from collections import Counter
from hashlib import sha256

from lf1927_inputs import OUT, ROOT, WORK, begin, checkpoint, materials, pin, read, same_bytes


def parse_wire(path):
    with path.open() as stream:
        cards, letters, bodies = map(int, next(stream).split())
        sites = tuple(map(int, next(stream).split()))
        reset = tuple(map(int, next(stream).split()))
        rows = [tuple(map(int, next(stream).split())) for _ in range(letters)]
        glyphs = []
        supplied = {}
        for body in range(bodies):
            length = int(next(stream))
            line = []
            for time in range(length):
                known, glyph = map(int, next(stream).split())
                line.append(glyph)
                if known >= 0:
                    supplied[(body, time)] = known
            glyphs.append(line)
        assert not stream.read()
    return (cards, letters, sites, reset, rows, supplied), glyphs


def check_wires(frozen):
    geometry = read(ROOT / frozen["geometry"]["path"])["header"]
    sources = {case: materials(case) for case in frozen["placement"]}
    for case, pair in frozen["wires"].items():
        deck, arm, variant, rung = case.split("_")
        original, mask, truth = sources[deck]
        parsed = {}
        for kind, spec in pair["files"].items():
            path = ROOT / spec["path"]
            same_bytes(pin(path), spec)
            parsed[kind] = parse_wire(path)
        head, glyphs = parsed["plant"]
        null_head, null_glyphs = parsed["shuffle"]
        assert head == null_head
        cards, letters, sites, reset, rows, supplied = head
        assert (cards, letters) == (83, 27) and sites == tuple(original["sites"])
        assert reset == (-1,) * cards
        expected_rows = frozen["support"][deck][variant]
        assert len(expected_rows) == (27 if variant == "all" else 21)
        assert rows[0] == (1, *range(cards))
        for row, wire_row in enumerate(rows[1:], 1):
            moved = [p for p, q in enumerate(truth["T"][row]) if p != q]
            assert wire_row == ((0, len(moved), *moved) if row in expected_rows else (-1,))
        assert glyphs == original["ciphertext"]
        chosen = frozen["placement"][deck]["cell_order"][arm][:int(rung)]
        assert len(supplied) == int(rung) and set(supplied) == set(map(tuple, chosen))
        for (m, t), known in supplied.items():
            assert mask["mask"][m][t] == 1 and known == original["crib"][m][t]
            assert glyphs[m][t] == null_glyphs[m][t]
        for i, j, fork in geometry["opening_pairs"]:
            assert null_glyphs[i][:fork] == null_glyphs[j][:fork]
            assert null_glyphs[i][fork] != null_glyphs[j][fork]
        changed = 0
        for old, new in zip(glyphs, null_glyphs, strict=True):
            assert Counter(old) == Counter(new) and all(x != y for x, y in zip(new, new[1:]))
            changed += sum(x != y for x, y in zip(old, new, strict=True))
        assert changed == pair["shuffle_changed"] > 0
    return 2 * len(frozen["wires"])


def retained_files():
    files = [p for p in WORK.rglob("*") if p.is_file()]
    digest = sha256()
    total_bytes = 0
    for file in sorted(files):
        payload = file.read_bytes()
        total_bytes += len(payload)
        digest.update(f"{file.relative_to(WORK)} {len(payload)} {sha256(payload).hexdigest()}\n".encode())
    return len(files), total_bytes, digest.hexdigest()


def main():
    begin("CLOSEOUT")
    frozen = read(OUT / "FREEZE.json")
    wire_count = check_wires(frozen)
    suite = {file.stem: read(file) for file in (OUT / "STAGE0.json", OUT / "TOYS.json", OUT / "STAGE4.json")}
    intake_cpu = sum(x["native"]["solver_cpu_seconds"] for x in suite["STAGE0"]["cases"].values())
    toy_cpu = suite["TOYS"]["cpu_seconds"]
    ladder_cpu = suite["STAGE4"]["ladder_solver_cpu_seconds"]
    file_count, size, manifest = retained_files()
    assert size < 1024**3
    checkpoint(
        "CLOSEOUT", status="PASS", independently_verified_wires=wire_count,
        cpu_seconds=dict(intake=intake_cpu, finite_checks=toy_cpu, ladder=ladder_cpu,
                         total=round(intake_cpu + toy_cpu + ladder_cpu, 6)),
        retention=dict(path=str(WORK.relative_to(ROOT)), files=file_count, bytes=size,
                       manifest_sha256=manifest, manifest_format="Sorted path bytes sha256 lines",
                       cleanup="No task outputs exceeded the 1 GiB cleanup threshold",
                       kept="The compiled sources, input copies, frozen wires, native receipts and "
                            "synthetic witnesses for reproducible verification."),
        regeneration=dict(
            dependencies="Python 3.12 standard library, macOS CLOCK_UPTIME_RAW, Apple clang 21.0.0",
            inputs=suite["STAGE0"]["inputs"], seeds=frozen["seeds"],
            commands=["PYTHONDONTWRITEBYTECODE=1 python scripts/lf1927_run.py intake freeze",
                      "PYTHONDONTWRITEBYTECODE=1 python scripts/lf1927_run.py toys pilot panel readout",
                      "PYTHONDONTWRITEBYTECODE=1 python scripts/lf1927_verify.py"],
            replay="Use an isolated lane clone with the pinned source packets and a fresh START clock. "
                   "After rebuilding, restore the committed FREEZE and FREEZE_PUSHED receipts before "
                   "running the toy and ladder commands. Compare wire and witness digests."),
    )


if __name__ == "__main__":
    main()
