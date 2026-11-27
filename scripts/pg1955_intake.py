"""Replay one complete prior practice law, then count published window coordinates."""

from collections import Counter
from dataclasses import asdict
from fractions import Fraction
import subprocess
from unittest.mock import patch

from ft1578_runtime import ROOT, free_disk, pin, read, verify
from pe1952_detector import VERSION as OLD_VERSION, detect as historical_detect, toys
from pg1955_links import VERSION, geometry
from pg1955_runtime import LINK_FREEZE, OUT, WORK, checkpoint, start, tick
import pw1953_practice as predecessor
from pw1953_test import PRIMARY, TARGET, deck_value, test


def git(*args):
    return subprocess.check_output(["git", "-c", "pack.threads=1", *args], cwd=ROOT,
                                   timeout=90, text=True).strip()


def check_frozen(paths):
    remote = git("rev-parse", "refs/remotes/origin/main")
    for path in paths:
        relative = str(path.relative_to(ROOT))
        assert git("rev-parse", f"{remote}:{relative}") == git("hash-object", relative)
    return remote


def history_check():
    prior = predecessor.prior
    archive = read(prior.OUT / "DISJOINT_FREEZE.json")
    assert archive["version"] == OLD_VERSION
    detector = next(row for row in archive["code"] if row["path"] == "scripts/pe1952_detector.py")
    verify(detector)
    older_protocol = read(predecessor.OUT / "PROTOCOL.json")
    by_path = {row["path"]: row for row in older_protocol["pinned_code"]}
    for name in ("scripts/pw1953_practice.py", "scripts/pw1953_test.py"):
        verify(by_path[name])

    law = "L1249"
    archived = read(predecessor.OUT / "PILOT_DECKS.json")[law]
    specs = read(predecessor.OUT / "SEEDS.json")["cohorts"]["pilot"]
    historic = read(predecessor.OUT / "STAGE2.json")
    scored, panels, links = [], 0, 0
    with patch.object(predecessor, "WORK", WORK), predecessor.local_sources():
        predecessor.prepare_sources()
        source = prior.sources()
        for expected, item in zip(archived, specs, strict=True):
            tick()
            key = predecessor.key(law, item["bank_seed"], item["moves"][law])
            pool, nulls = [], []
            for index, spec in enumerate(item["panels"]):
                text, _, _ = prior.plant_resumes(source.draw(spec), spec)
                cipher = prior.old.roundtrip(text, key)
                _, detected = historical_detect(cipher)
                pool.extend([index, len(x.survivors), len(x.shared)]
                            for x in detected if x.gap <= predecessor.G)
                panels += 1
                if index:
                    continue
                for j in range(1, len(text)):
                    replaced = prior.replacement(spec, text, j)
                    undo = cipher.copy()
                    undo[j] = prior.old.roundtrip([replaced[j]], key)[0]
                    _, control = historical_detect(undo, {(i, j) for i in range(j)})
                    nulls.extend(dict(asdict(row), gap=row.gap) for row in control)
            selected = deck_value(pool, item["subsets"][law])
            replay = dict(label=item["label"], pool=pool, null_links=nulls, **selected)
            assert replay == expected, item["label"]
            scored.append(Fraction(selected["value"]))
            links += len(pool)

    exclusions = {}
    for other in predecessor.LAWS:
        cell = read(predecessor.OUT / f"TABLE_{other}.json")[str(TARGET)][str(PRIMARY)]
        flags = Counter(test(value, cell) for value in scored)
        counts = dict(excluded=flags[True], scored=len(scored)-flags[None], planned=len(scored),
                      share=flags[True] / (len(scored)-flags[None]))
        assert counts == historic["matrix"][law][other]
        exclusions[other] = counts["excluded"]
    return dict(detector_pin=detector, detector_toys=toys(), replay_law=law, practice_panels=panels,
                replayed_decks=len(scored), replayed_links=links, replacement_panels=8*len(scored),
                matrix_exclusions=exclusions)


def main():
    start("STAGE0")
    assert not (OUT / "STAGE0.json").exists()
    detector = ROOT / "scripts/pg1955_links.py"
    freeze = read(LINK_FREEZE)
    assert freeze["version"] == VERSION and freeze["detector_sha256"] == pin(detector)["sha256"]
    remote = check_frozen([LINK_FREEZE, detector])
    historical = history_check()
    tick()
    # Deliberately project only the raw window tuples. Do not use any glyph fields.
    archive = predecessor.OUT / "STAGE3.json"
    windows = read(archive)["windows"]
    assert len(windows) == 18 and all(len(row) == 5 for row in windows)
    candidates = geometry(windows)
    checkpoint("STAGE0", status="PASS" if candidates else "STOP_NO_SUPPLY",
               freeze_on_origin=remote, free_bytes=free_disk(), historical=historical,
               coordinate_source=str(archive.relative_to(ROOT)), coordinates_seen=len(windows),
               n=len(candidates), links=[dict(asdict(x), offsets=x.offsets, gaps=x.gaps,
                                             gap=x.gap) for x in candidates],
               raw_eye_reads=0, ledger_checked=["notes/IDEAS.md", "notes/EYE_FACTS.md",
                                                "data/research-map.json"],
               relevant_facts=[20, 144, 149], exact_repeat=False)


if __name__ == "__main__":
    main()
