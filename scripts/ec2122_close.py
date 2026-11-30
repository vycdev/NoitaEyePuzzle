"""Record the bounded experiment and inventory only this step's retained files."""

from ec2122_common import OUT, ROOT, WORK, checkpoint
from ft1578_runtime import pin, read


def close():
    pilot = read(OUT / "STAGE2.json")
    if not (OUT / "STAGE3.json").exists():
        assert pilot["status"] != "PASS"
        checkpoint("STAGE3", status="GATED", reason="The Stage 2 pilot bar was unmet.",
                   packets_drawn=0, eyes_accessed=False, price_issued=False)
    gate = read(OUT / "STAGE3.json")
    manifests = [value for name in ("PILOT_PACKETS.json", "P38_PACKETS.json")
                 if (value := read(OUT / name))]
    sealed = {item["evaluator"]["path"]: item["evaluator"] for item in manifests}
    removed, retained = [], []
    for file in sorted(WORK.rglob("*")):
        if not file.is_file():
            continue
        relative = str(file.relative_to(ROOT))
        n_bytes = file.stat().st_size
        if file.suffix in (".cnf", ".lrat", ".drat") or n_bytes > (1 << 30):
            removed.append(dict(path=relative, bytes=n_bytes))
            file.unlink()
        elif file.stat().st_mode & 0o400:
            retained.append(pin(file))
        elif relative in sealed:
            retained.append(sealed[relative] | {"locked": True})
        else:
            retained.append(dict(path=relative, bytes=n_bytes, locked=True))
    checkpoint("RETAINED", status="PASS", files=retained, bytes=sum(item["bytes"] for item in retained),
               deleted=removed, deleted_bytes=sum(item["bytes"] for item in removed),
               temp_root=str(WORK.relative_to(ROOT)), eye_glyphs_accessed=False)
    rows = pilot.get("rows", {})
    control = read(OUT / "STAGE2_CORRECTNESS.json") or {}
    controls = control.get("rows", {})
    checkpoint("TRACKED_ROW", status=pilot["status"], step=2122, solver="cs2122-v1",
               known_cells_per_body=30, size_min=8, size_max=16, size_supplied=False,
               pilot_cap_cpu_s_per_sheet=2400, workers=2, stage2_cap_awake_s=6000,
               opened_fixed_size_ceiling_cpu_s=1200,
               proof_cap_cpu_s_per_size=95, reader_cpu_s_per_visit=480,
               english_fresh_reads=pilot.get("eng_reads"), english_fresh_count=4,
               finnish_fresh_read=pilot.get("fin_read"), fresh_tree_keyless=pilot.get("tree_keyless"),
               opened_keyless_controls=sum(row["verdict"] == "KEYLESS" for row in controls.values()),
               recorded_pilot_cpu_s=sum(row.get("cpu_s") or 0 for row in rows.values()),
               p38_sealed=gate["status"] == "SEALED_UNRUN", eye_attempts=0,
               report="notes/ENGLISHCRIB_20261130.md")


if __name__ == "__main__":
    close()
