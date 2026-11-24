"""Draw fresh local-source synthetic packets with the 1712 source and key law."""
import json
from pathlib import Path
import secrets
import sys
from unittest.mock import patch

import ch1704_native
from cl1466_engine import load_case
from ds1484_packets import graph
from dt1568_prepare import make_context
from ft1578_runtime import ROOT, pin, read, verify, write
from h43_1607_packets import shuffle_checks
import s57_1725_run as run
from nj1606_common import CUTS_960, LENGTHS, check_packet, mask, protected_positions, replay, shuffle
from sc1409_replay_io import text_hash


def cuts_for(supplied):
    assert supplied in (899, 840)
    hidden = sum(CUTS_960) - supplied
    per_body, extra = divmod(hidden, len(CUTS_960))
    values = tuple(cut - per_body - (i < extra) for i, cut in enumerate(CUTS_960))
    assert sum(values) == supplied
    return values


def labels_for(mode):
    return ("en0", "fi0", "en1", "fi1") if mode == "sealed" else ("en0",)


def tag_for(mode, rung, label):
    return f"{mode}-57-{label}-{rung}"


def vault_for(mode, rung):
    return run.WORK / f"{mode}-{rung}-evaluator"


def local_sources(mode, rung, vault, labels):
    import hl1712_packets as generator
    import px1695_packets as law
    import rn1718_packets as local

    prior = read(generator.ARCHIVED / "FREEZE.json")
    archive_pin = next(row for row in prior["source_catalogue"]
                       if Path(row["path"]).name == "nlfcl-fi-vrt.zip")
    verify(archive_pin, local.CATALOGUE / "nlfcl-fi-vrt.zip")
    history = {ROOT / row["path"] for row in prior["source_inputs"]}
    history.update(ROOT / "results" / name for name in generator.SOURCE_RECEIPTS)
    for folder, stem in ((run.BASE, "OPENED_INPUTS"), (run.BASE, "SEALED_INPUTS"),
                         (generator.ARCHIVED, "SEALED_INPUTS"), (run.V3, "SEALED_INPUTS")):
        history.add(run.file_of(read(folder / f"{stem}.json")["source_commitment"]))
    for older in (899, 840):
        if mode == "sealed" or older != rung:
            path = run.LADDER_WORK / f"opened-{older}-evaluator/sources.json"
            if path.is_file():
                history.add(path)
    records = []
    for path in sorted(history):
        text = path.read_text()
        source_rows = json.loads(text).get("works")
        if source_rows:
            text = json.dumps(dict(works=source_rows))
        records.append((pin(path), text))
    corpus_dir = run.WORK / f"{mode}-{rung}-corpora"
    (corpus_dir / "sources").mkdir(parents=True, exist_ok=True)
    destination = vault / "sources.json"
    with patch.multiple(law, WORK=corpus_dir, prior_records=lambda: records,
                        public_english=local.english, public_finnish=local.finnish), \
         patch.object(local.control, "WORK", corpus_dir):
        try:
            law.select_sources(labels, destination)
            reused_editions_allowed = False
        except ValueError as exc:
            if not str(exc).startswith("No eligible public "):
                raise
            # The experiment requires fresh passages. A previously used edition
            # is eligible when its draw offsets and full text are disjoint.
            with patch.object(law, "prior_records", lambda: []):
                law.select_sources(labels, destination)
            reused_editions_allowed = True
    sources = read(destination)
    write(destination, sources | dict(reused_editions_allowed=reused_editions_allowed))
    destination.chmod(0o600)
    return destination


def earlier_draws(mode, rung):
    seen, offsets, seeds = set(), {}, set()

    def add(answer):
        seen.add(text_hash(answer["plaintext"]))
        if "base_seed" in answer:
            seeds.add(answer["base_seed"])
        offsets.setdefault(answer["source"], []).extend(answer["provenance"]["prose_draw_offsets"])

    for folder, name in ((run.BASE, "OPENED_INPUTS"), (run.BASE, "SEALED_INPUTS"),
                         (run.V3, "SEALED_INPUTS")):
        for row in read(folder / f"{name}.json")["commitments"].values():
            add(read(run.file_of(row)))
    for earlier in (899, 840):
        if mode == "sealed" or earlier != rung:
            data = read(run.LADDER_WORK / f"opened-{earlier}-intake.json")
            if data is not None:
                for row in data["commitments"].values():
                    add(read(run.file_of(row)))
    if mode == "opened":
        for row in read(run.OUT / "SEALED_INPUTS.json")["commitments"].values():
            add(read(run.file_of(row)))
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
    import rn1718_packets  # Load the inherited corpus helpers before resetting TMPDIR.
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
    if mode == "sealed":
        for path in (run.WORK / f"{mode}-{rung}-corpora").iterdir():
            if path.is_dir():
                path.chmod(0)
        vault.chmod(0)
