"""Fresh 57-card plants and matched shuffles from lane-local public text."""
from pathlib import Path
import secrets
from unittest.mock import patch

from c57_1734_run import WORK
from ft1578_runtime import ROOT, pin, read, verify, write
from nj1606_common import CUTS_960, LENGTHS, check_packet, mask, protected_positions, replay, shuffle

SOURCES = {
    "opened": "generated/hidden57_1712/opened-evaluator/sources.json",
    "sealed": "generated/hidden57_1712/sealed-evaluator/sources.json",
}
EDITIONS = {
    ("opened", 840): (("en0", "sealed", "en1"), ("fi0", "opened", "fi-opened")),
    ("opened", 800): (("en0", "opened", "en-opened"), ("fi0", "sealed", "fi1")),
    ("sealed", 800): (("en0", "sealed", "en0"), ("fi0", "sealed", "fi0"),
                      ("en1", "sealed", "en1"), ("fi1", "opened", "fi-opened")),
}


def cuts_for(supplied):
    equal, extra = divmod(sum(CUTS_960)-supplied, len(CUTS_960))
    cuts = tuple(cut - equal - (i < extra) for i, cut in enumerate(CUTS_960))
    assert sum(cuts) == supplied
    return cuts


def source_for(section, language):
    row = read(ROOT / SOURCES[section])["works"][language]
    body = ROOT / row["body"]["path"]
    assert body.is_relative_to(ROOT / "generated/hidden57_1712/sources")
    verify(row["body"])
    return row


def historical_fingerprints():
    from c57_1732_run import HIST, HIST_OUT

    opened_en = read(ROOT / "results/sealed57_899_1725_20261124/STAGE4.json")["inputs"]
    opened_fi = read(HIST / "opened-840-intake.json")
    recovered = read(HIST_OUT / "GRADE.json")["plants"]
    return set(opened_en["text_fingerprints"].values()) | set(opened_fi["text_fingerprints"].values()) | {
        row["text_sha256"] for row in recovered.values() if row.get("text_sha256")}


def draw(mode, supplied, output):
    import sys

    def offline(event, _):
        if event in {"socket.connect", "socket.getaddrinfo"}:
            raise PermissionError("Synthetic input generation uses lane-local corpora")

    sys.addaudithook(offline)
    from cl1466_engine import load_case
    import ch1704_native
    from ds1484_packets import graph
    from h43_1607_packets import shuffle_checks
    from hl1712_packets import roots
    import px1695_packets as law
    from sc1409_replay_io import text_hash
    from sp1710_run import ASSETS

    supplied = int(supplied)
    editions = EDITIONS[mode, supplied]
    labels = tuple(label for label, _, _ in editions)
    base = WORK / f"{mode}-{supplied}"
    public, vault = base / "solver", base / "evaluator"
    public.mkdir(parents=True, exist_ok=True)
    vault.mkdir(mode=0o700, exist_ok=True)
    ch1704_native.NATIVE_LIBRARY = ASSETS / "sp1710_root.dylib"
    native = ch1704_native.NativeRoot(base / "prefix-export")
    geometry = read(ROOT / law.GEOMETRY)
    branches = read(ROOT / law.CONTRACT)["selections"]["S3"]["optimal_edit_sets"]
    assert tuple(geometry["lengths"]) == LENGTHS and len(branches) == 940
    protected = protected_positions()
    cuts = cuts_for(supplied)
    inputs, commitments, checks, provenance = {}, {}, {}, {}
    seen = historical_fingerprints()
    previous_offsets, previous_seeds = {}, set()
    for previous in (WORK / "opened-840-intake.json", WORK / "opened-800-intake.json"):
        if previous.is_file():
            for record in read(previous)["checks"].values():
                seen.add(record["text_sha256"])
                previous_seeds.add(record["base_seed"])
                previous_offsets.setdefault(record["source"], []).extend(record["prose_draw_offsets"])
    for label, section, edition in editions:
        tag = f"{mode}-57-{label}-{supplied}"
        work = source_for(section, edition)
        for _ in range(100):
            seed = secrets.randbits(63)
            if seed in previous_seeds:
                continue
            with patch.multiple(law, LABELS=labels, SEED=seed):
                packet, key, drawn, source = law.source_and_packet(label, work, 57, geometry, branches)
            digest = text_hash(key["plaintext"])
            old_offsets = previous_offsets.get(work["id"], ())
            if digest not in seen and all(abs(offset-old) >= sum(LENGTHS)
                                          for offset in source["prose_draw_offsets"] for old in old_offsets):
                break
        else:
            raise RuntimeError(f"Could not draw a fresh passage for {label}")
        seen.add(digest)
        previous_seeds.add(seed)
        packet = mask(packet, cuts)
        exact = replay(packet, key, "L1249")
        path, root = (public / f"{tag}.{kind}.json" for kind in ("packet", "root"))
        write(path, packet)
        domains = roots(native, path, root, key)
        inputs[tag] = dict(packet=pin(path), root=pin(root), source_language=work["language"])
        answer = vault / f"{tag}.answer.json"
        write(answer, key | dict(base_seed=seed, draw=drawn, source=work["id"], provenance=source))
        commitments[tag] = pin(answer)
        answer.chmod(0 if mode == "sealed" else 0o600)
        checks[tag] = dict(physical=exact, root=domains, source=work["id"], base_seed=seed,
                           text_sha256=digest, prose_draw_offsets=source["prose_draw_offsets"])
        provenance[label] = dict(id=work["id"], language=work["language"], body=work["body"])
        if (mode == "opened" and label == "en0") or (mode == "sealed" and label.endswith("0")):
            null, evidence = shuffle(packet, cuts, protected, drawn["seeds"]["shuffle"])
            check_packet(null, 57)
            changed = shuffle_checks(packet, null, cuts, protected, evidence)
            assert changed > 0
            null_file, null_root = (public / f"{tag}-shuffle.{kind}.json" for kind in ("packet", "root"))
            write(null_file, null)
            assert graph(load_case(path).packet()) == graph(load_case(null_file).packet())
            null_root.hardlink_to(root)
            inputs[f"{tag}-shuffle"] = dict(packet=pin(null_file), root=pin(null_root),
                                            source_language=work["language"], shuffle_changed=changed)
    intake = dict(mode=mode, supplied=supplied, cards=57, cuts=cuts,
                  inputs=inputs, commitments=commitments, sources=provenance)
    if mode == "opened":
        intake["checks"] = checks
    else:
        evaluator_intake = vault / "checks.json"
        write(evaluator_intake, checks)
        intake["evaluator_checks"] = pin(evaluator_intake)
        evaluator_intake.chmod(0)
        vault.chmod(0)
    write(Path(output), intake)
