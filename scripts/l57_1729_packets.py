"""Draw fresh local-source synthetic packets with the 1712 source and key law."""
import secrets
import sys
from unittest.mock import patch

import ch1704_native
from cl1466_engine import load_case
from ds1484_packets import graph
from dt1568_prepare import make_context
from ft1578_runtime import ROOT, pin, read, write
from h43_1607_packets import shuffle_checks
import l57_1729_run as run
from nj1606_common import CUTS_960, LENGTHS, check_packet, mask, protected_positions, replay, shuffle
from sc1409_replay_io import text_hash


def cuts_for(supplied):
    assert supplied == 840
    hidden = sum(CUTS_960) - supplied
    per_body, extra = divmod(hidden, len(CUTS_960))
    values = tuple(cut - per_body - (i < extra) for i, cut in enumerate(CUTS_960))
    assert sum(values) == supplied
    return values


def labels_for(mode):
    return ("en0", "fi0", "en1", "fi1") if mode == "sealed" else ("fi0",)


def tag_for(mode, rung, label):
    return f"{mode}-57-{label}-{rung}"


def vault_for(mode, rung):
    return run.WORK / f"{mode}-{rung}-evaluator"


SOURCE_RECEIPTS = (
    "generated/hidden57_1712/opened-evaluator/sources.json",
    "generated/hidden57_1712/sealed-evaluator/sources.json",
    "generated/rename57_1718/sealed-evaluator/sources.json",
    "generated/ladder57_1722/opened-899-evaluator/sources.json",
    "generated/sealed57_899_1725/opened-840-evaluator/sources.json",
    "generated/shuffleproof43_1710/sp1710_evaluator/sp1710_sources.json",
)
DRAW_RECEIPTS = (
    "generated/hidden57_1712/opened-intake.json",
    "generated/hidden57_1712/sealed-intake.json",
    "generated/rename57_1718/sealed-intake.json",
    "generated/ladder57_1722/opened-899-intake.json",
    "generated/sealed57_899_1725/opened-840-intake.json",
)


def local_sources(mode, rung, vault, labels):
    from hp1668_sources import normalized_body

    receipts = [ROOT / name for name in SOURCE_RECEIPTS]
    candidates = {work["id"]: work for path in receipts for work in read(path)["works"].values()}
    candidates = sorted(candidates.values(), key=lambda work: (-work["body"]["bytes"], work["id"]))
    used = set()
    if mode == "sealed":
        opened = read(run.WORK / f"opened-{rung}-intake.json")
        opened_source = read(run.file_of(opened["source_commitment"]))
        used.update(work["id"] for work in opened_source["works"].values())
    workdir = run.WORK / f"{mode}-{rung}-corpora/sources"
    workdir.mkdir(parents=True, exist_ok=True)
    works = {}
    for label in labels:
        work = next(row for row in candidates if row["language"] == label[:2] and row["id"] not in used)
        used.add(work["id"])
        original = run.file_of(work["body"])
        assert any(original.is_relative_to(path.parents[1]) for path in receipts), original
        body = original.read_bytes()
        assert len(normalized_body(body.decode())) >= 25000
        target = workdir / f"{label}.txt"
        target.write_bytes(body)
        works[label] = work | dict(body=pin(target), local_origin=work["body"])
    destination = vault / "sources.json"
    write(destination, dict(works=works, source_metadata=[pin(path) for path in receipts],
                            selection="Largest pinned eligible local body per language, distinct editions"))
    destination.chmod(0o600)
    return destination


def earlier_draws(mode, rung):
    seen, offsets, seeds = set(), {}, set()
    prior = [ROOT / path for path in DRAW_RECEIPTS]
    if mode == "sealed":
        prior.append(run.WORK / f"opened-{rung}-intake.json")
    for path in prior:
        for row in read(path)["commitments"].values():
            answer = read(run.file_of(row))
            seen.add(text_hash(answer["plaintext"]))
            if "base_seed" in answer:
                seeds.add(answer["base_seed"])
            offsets.setdefault(answer["source"], []).extend(answer["provenance"]["prose_draw_offsets"])
    old = ROOT / "generated/shuffleproof43_1710/sp1710_evaluator/sp1710_intake.json"
    for row in read(old)["answer_commitments"].values():
        answer = read(run.file_of(row))
        seen.add(text_hash(answer["plaintext"]))
        offsets.setdefault(answer["source"], []).extend(answer["provenance"]["prose_draw_offsets"])
    return seen, offsets, seeds


def draw(mode, rung, intake):
    if mode not in ("opened", "sealed"):
        raise ValueError(mode)

    def offline(event, _args):
        if event in {"socket.connect", "socket.getaddrinfo"}:
            raise PermissionError("Use local puzzle corpora only")

    sys.addaudithook(offline)
    import hl1712_packets as generator
    import px1695_packets as law
    from ft1578_runtime import environment

    environment(run.TMP)
    vault = vault_for(mode, rung)
    primary = run.WORK / f"{mode}-{rung}-solver"
    for folder in (vault, primary):
        folder.mkdir(exist_ok=True)
    vault.chmod(0o700)
    cuts = cuts_for(rung)
    labels = labels_for(mode)
    source = local_sources(mode, rung, vault, labels)
    works = read(source)["works"]
    assert len({row["id"] for row in works.values()}) == len(labels)
    geometry = read(ROOT / law.GEOMETRY)
    branches = read(ROOT / law.CONTRACT)["selections"]["S3"]["optimal_edit_sets"]
    protected = protected_positions()
    assert tuple(geometry["lengths"]) == LENGTHS and len(branches) == 940 and len(protected) == 185
    ch1704_native.NATIVE_LIBRARY = generator.ASSETS / "sp1710_root.dylib"
    native = ch1704_native.NativeRoot(vault / "prefix-export")
    inputs, answers, checks, fingerprints = {}, {}, {}, {}
    seen, offsets, seeds = earlier_draws(mode, rung)
    for label in labels:
        tag = tag_for(mode, rung, label)
        work = works[label]
        for attempt in range(1, 101):
            seed = secrets.randbits(63)
            if seed in seeds:
                continue
            with patch.multiple(law, SEED=seed, LABELS=labels):
                packet, truth, draws, provenance = law.source_and_packet(label, work, 57, geometry, branches)
            fingerprint = text_hash(truth["plaintext"])
            earlier = offsets.get(work["id"], ())
            if fingerprint not in seen and all(
                abs(offset-old) >= sum(LENGTHS) for offset in provenance["prose_draw_offsets"] for old in earlier
            ):
                break
        else:
            raise RuntimeError(f"No fresh local source passage for {tag}")
        seeds.add(seed)
        offsets.setdefault(work["id"], []).extend(provenance["prose_draw_offsets"])
        seen.add(fingerprint)
        fingerprints[tag] = fingerprint
        plant = mask(packet, cuts)
        physical = replay(plant, truth, "L1249")
        model = make_context(plant["sites"])
        assert model["decrypt"](plant["ciphertext"], truth, 57) == truth["plaintext"]
        assert model["encrypt"](truth["plaintext"], truth, 57) == plant["ciphertext"]
        file, root = (primary / f"{tag}.{field}.json" for field in ("packet", "root"))
        assert not file.exists() and not root.exists()
        write(file, plant)
        domains = generator.roots(native, file, root, truth)
        inputs[tag] = dict(packet=pin(file), root=pin(root), language=work["language"])
        answer = vault / f"{tag}.answer.json"
        write(answer, truth | dict(draw=draws, provenance=provenance, source=work["id"],
                                   base_seed=seed))
        answer.chmod(0o600)
        answers[tag] = pin(answer)
        checks[tag] = dict(physical=physical, root=domains, source=work["id"], base_seed=seed)
        if label.endswith("0"):
            null, evidence = shuffle(plant, cuts, protected, draws["seeds"]["shuffle"])
            check_packet(null, 57)
            changed = shuffle_checks(plant, null, cuts, protected, evidence)
            assert changed > 0
            null_path, null_root = (primary / f"{tag}-shuffle.{field}.json" for field in ("packet", "root"))
            write(null_path, null)
            assert graph(load_case(file).packet()) == graph(load_case(null_path).packet())
            null_root.hardlink_to(root)
            inputs[f"{tag}-shuffle"] = dict(packet=pin(null_path), root=pin(null_root),
                                            language=work["language"], shuffle_changed=changed)
            checks[tag]["shuffle"] = evidence
    private = vault / "intake.json"
    write(private, dict(checks=checks, sources=pin(source), text_fingerprints=fingerprints))
    private.chmod(0o600)
    common = dict(mode=mode, inputs=inputs, commitments=answers, source_commitment=pin(source),
                  evaluator_intake=pin(private), cuts=cuts, supplied=rung, cards=57,
                  distinct_editions=True, fresh_text_checked=True)
    if mode == "opened":
        common.update(text_fingerprints=fingerprints, checks=checks)
    write(intake, common)
    (run.WORK / f"{mode}-{rung}-corpora/sources").chmod(0)
    vault.chmod(0)
