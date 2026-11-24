"""Inventory and verify run-owned practice artifacts without opening sealed answers."""
import json
import stat
from unittest.mock import patch

import c43_1735_runtime as rt

GIB = 1 << 30
TMP_SUFFIXES = (".log", ".tmp", ".o", ".export.json", ".prefix.txt")


def inventory():
    return [p for p in rt.WORK.rglob("*") if p.is_file()]


def worker_totals():
    timings = [rt.read(path) for path in sorted(rt.TMP.glob("*.timing.json"))]
    assert all(row["reaped"] for row in timings)
    return dict(children=len(timings), cpu_seconds=round(sum(row["cpu_seconds"] for row in timings), 3),
                max_rss_bytes=max((row["peak_rss_bytes"] for row in timings), default=0),
                max_sampled_threads=max((row["peak_sampled_threads"] for row in timings), default=0))


def retain(files, sealed):
    sizes = {p: p.stat().st_size for p in files}
    before = sum(sizes.values())
    disposable = sorted((p for p in files if (p.is_relative_to(rt.TMP) and p.name.endswith(TMP_SUFFIXES))
                         or (p.is_relative_to(rt.RUNS) and p.name.endswith(".scores.json"))),
                        key=lambda p: -sizes[p])
    removed = []
    total = before
    for p in disposable:
        if total <= GIB:
            break
        removed.append(rt.pin(p))
        p.unlink()
        total -= sizes[p]
    # All run menus and development and sealed files stay available.
    for p in (p for p in files if p.exists()):
        if p in sealed:
            assert p.stat().st_size == sealed[p]["bytes"] and stat.S_IMODE(p.stat().st_mode) == 0
    kept = [sealed[p] if p in sealed else rt.pin(p) for p in sorted(files) if p.exists()]
    assert sum(row["bytes"] for row in kept) == total
    return dict(pre_cleanup_bytes=before, retained_bytes=total, removed=removed, retained=kept)


def check_opened():
    intake = rt.read(rt.OUT / "OPENED_INPUTS.json")
    if not intake:
        return None
    from c43_1735_inputs import SOURCES
    from nj1606_common import mask, protected_positions, replay, shuffle
    import px1695_packets as law
    from sc1409_replay_io import text_hash

    sources = rt.read(SOURCES["bracket"])["works"]
    geometry = rt.read(rt.ROOT / law.GEOMETRY)
    branches = rt.read(rt.ROOT / law.CONTRACT)["selections"]["S3"]["optimal_edit_sets"]
    results = {}

    def same(left, right):
        return json.dumps(left, sort_keys=True) == json.dumps(right, sort_keys=True)

    order = intake["plant_order"]
    for label, tag in zip(("en0", "fi0"), order, strict=True):
        draw = intake["draws"][tag]
        with patch.multiple(law, LABELS=("en0", "fi0"), SEED=draw["seed"]):
            full, key, details, provenance = law.source_and_packet(
                label, sources[label], 43, geometry, branches)
        answer = rt.read(rt.at(intake["answer_commitments"][tag]))
        assert all(same(answer[field], key[field]) for field in ("q", "T", "plaintext"))
        assert same(draw["draw"], details) and same(draw["provenance"], provenance)
        assert draw["text_sha256"] == text_hash(key["plaintext"])
        packet = rt.read(rt.at(intake["inputs"][tag]["packet"]))
        rt.verify(intake["inputs"][tag]["root"])
        assert same(mask(full, intake["cuts"]), packet)
        results[tag] = replay(packet, key, "L1249")
        if tag == order[0]:
            null, evidence = shuffle(packet, intake["cuts"], protected_positions(), details["seeds"]["shuffle"])
            expected = intake["inputs"][f"{tag}-shuffle"]
            assert same(null, rt.read(rt.at(expected["packet"])))
            assert same(evidence, expected["shuffle"]["messages"])
            assert rt.verify(expected["root"])["sha256"] == intake["inputs"][tag]["root"]["sha256"]
            results[f"{tag}-shuffle"] = dict(seed_replay=True, same_root=True)
    return results


def close():
    rt.start()
    prior = rt.read(rt.OUT / "STAGE0.json")
    rules = rt.read(rt.OUT / "MENU_RULE_M43.json")
    if rules and prior["status"] == "PASS":
        for spec in (*rules["code"], *rules["dependencies"], *rules["worker_assets"]):
            rt.verify(spec)
    intake = rt.read(rt.OUT / "SEALED_INPUTS_M43.json") or {}
    for case in intake.get("inputs", {}).values():
        rt.verify(case["packet"])
        rt.verify(case["root"])
    sealed_specs = [*intake.get("answer_commitments", {}).values()]
    if "provenance_commitment" in intake:
        sealed_specs.append(intake["provenance_commitment"])
    blind = {rt.ROOT / spec["path"]: spec for spec in sealed_specs}
    opened = check_opened()
    resources = worker_totals()
    retained = retain(inventory(), blind)
    rt.checkpoint("MANIFEST", status="RETAINED", **retained,
                  regen=dict(precheck="python -B scripts/c43_1735_precheck.py",
                             report_only="python -B scripts/c43_1735_run.py stage1",
                             menu_freeze="python -B scripts/c43_1735_run.py stage2",
                             opened="python -B scripts/c43_1735_run.py stage3",
                             replay_metadata="python -B scripts/c43_1735_close.py",
                             dependencies="Frozen 43 libraries and local public corpora pinned by the rule; "
                                          "restore published packet/root files before replaying a scored run.",
                             seed_receipts="STAGE0.json and OPENED_INPUTS.json carry opened seeds. "
                                           "A sealed provenance commitment keeps sealed seeds local."))
    return rt.checkpoint("CLOSEOUT", status="CHECKED", **resources,
                         opened_seed_replays=opened,
                         retained_files=len(retained["retained"]),
                         retained_bytes=retained["retained_bytes"],
                         removed_files=len(retained["removed"]),
                         manifest=rt.pin(rt.OUT / "MANIFEST.json"))


if __name__ == "__main__":
    close()
