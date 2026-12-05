"""Verify W329 pins and record compact provenance for generated artifacts."""

import hashlib
import json
from collections import Counter

from protocol import FAMILIES, GENERATED, LENGTHS, RESULTS, ROOT, now, read, sha, write
from run import Table

FREEZES = ("primary_protocol_initial.json", "primary_protocol_transition_fix.json",
           "primary_protocol.json", "phase_protocol.json", "sweep_protocol.json",
           "conflicts_protocol.json", "terminal_protocol.json", "naming_protocol.json",
           "hall_protocol.json", "regroup_protocol.json")


def archive_freezes():
    settings = {name: read(RESULTS / name) for name in FREEZES}
    for name in FREEZES[2:]:
        frozen = settings[name]
        for path, digest in {**frozen.get("inputs", {}), **frozen.get("source_scripts", {}),
                             **frozen.get("script_pins", {})}.items():
            assert sha(ROOT / path) == digest, (name, path)
    note = ROOT / "notes/work/WORK_W329.md"
    required = {frozen["note_sha256_at_freeze"] for frozen in settings.values()}
    excerpts = {}
    hasher = hashlib.sha256()
    retained = RESULTS / "frozen_note.json"
    data = read(retained)["text"].encode() if retained.exists() else note.read_bytes()
    length = 0
    for line in data.splitlines(keepends=True):
        hasher.update(line)
        length += len(line)
        if hasher.hexdigest() in required:
            excerpts[hasher.hexdigest()] = length
    assert excerpts.keys() == required, required - excerpts.keys()
    if not retained.exists():
        write(retained, {"utc": now(), "text": data[:max(excerpts.values())].decode(),
                         "prefix_lengths_by_sha256": excerpts})
    snapshots = GENERATED / "note_snapshots"
    snapshots.mkdir(exist_ok=True)
    for name, frozen in settings.items():
        digest = frozen["note_sha256_at_freeze"]
        path = snapshots / f"{name.removesuffix('.json')}.md"
        path.write_bytes(data[:excerpts[digest]])
        assert sha(path) == digest


def primary_summary():
    sealed = read(RESULTS / "primary_seal.json")["packets"]
    grades = {p["id"]: p for p in read(RESULTS / "primary_results.json")["rows"]}
    summary = {k: {"joint_horizon": Counter(), "conditional_unanimous": {},
                   "qualified": 0, "packets": 0} for k in ("common", "split", "null")}
    for ticket in sealed:
        identity = ticket["id"]
        kind = identity.split("_")[0]
        grade = grades[identity]
        counts = summary[kind]
        counts["packets"] += 1
        assert not (ticket["common_cap"] or ticket["separate_cap"])
        path = GENERATED / "primary_tables" / f"{identity}_common.bin"
        assert sha(path) == ticket["common_table_sha256"]
        table = Table.load(path, (0,), ticket["common_rows"])
        max_shared = 0
        for offset in range(0, len(table.depths), 9):
            depths = table.depths[offset:offset + 9]
            max_shared = max(max_shared, min(136 if d == n else d for d, n in zip(depths, LENGTHS)))
        counts["joint_horizon"][max_shared] += 1
        if kind == "common":
            qualified = grade["metrics"]["truth_shared"]
        elif kind == "split":
            qualified = (grade["metrics"]["truth_split"] and not grade["witnesses"]["shared"]
                         and min(grade["metrics"]["separate_minus_joint"]) >= 3)
        else:
            qualified = not any(grade["witnesses"].values())
        counts["qualified"] += qualified
        family = FAMILIES[grade["disturbed_family"]]
        for arm, observed in grade["arms"].items():
            selection = counts["conditional_unanimous"].setdefault(arm, Counter())
            for b, count in enumerate(observed["unanimous_counts"]):
                group = "disturbed" if b in family else "other"
                selection[group + "_cells"] += count
                if "unanimous_wrong" in observed:
                    selection[group + "_wrong"] += observed["unanimous_wrong"][b]
    assert all(v["packets"] == v["qualified"] == 16 for v in summary.values())
    write(RESULTS / "primary_summary.json", {"utc": now(), "groups": summary})


def manifest():
    files = [{"path": str(p.relative_to(ROOT)), "bytes": p.stat().st_size, "sha256": sha(p)}
             for p in sorted(GENERATED.rglob("*")) if p.is_file()]
    write(RESULTS / "generated_manifest.json", {"utc": now(), "files": files,
                                               "generated_bytes": sum(r["bytes"] for r in files)})
    results = [p for p in RESULTS.iterdir() if p.is_file()]
    sizes = {p.name: p.stat().st_size for p in results}
    assert max(sizes.values()) < 2**20 and sum(sizes.values()) < 5 * 2**20
    for name in sizes:
        read(RESULTS / name)
    print(json.dumps({"results_files": len(sizes), "results_bytes": sum(sizes.values()),
                      "largest_result_bytes": max(sizes.values()), "generated_files": len(files)}))


def paired_terminal_check():
    # Reset changes only the initial card labeling within a body. For equal
    # plaintext the body-local transposition census should be identical.
    terminal = read(RESULTS / "terminal_seal.json")["packets"]
    packets = {p["id"]: p["sha256"] for p in terminal}
    assert len(packets) == 32
    for i in range(16):
        assert packets[f"common_{i:02}"] == packets[f"split_{i:02}"]


if __name__ == "__main__":
    archive_freezes()
    primary_summary()
    paired_terminal_check()
    manifest()
