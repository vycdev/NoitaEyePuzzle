"""Generate 43-card plants with the step-1714 nested floor layouts."""
import json
import secrets

import fl1714_packets as ladder
import px1695_packets as generator
from cl1466_engine import load_case
from ds1484_packets import graph
from h43_1607_packets import shuffle_checks
from nj1606_common import check_packet, mask, protected_positions, replay, shuffle
from nj1606_prepare import cuts_for

from ld1719_runtime import (
    ASSETS, BASE, EVALUATOR, PACKETS, TMP, at, awake, good, launch, pin, read, write,
)
from ld1719_sources import LABELS, source_receipt

CARDS = 43
RUNGS = (899, 840)


def pair(tag):
    return tuple(PACKETS / f"ld1719_{tag}.{kind}.json" for kind in ("packet", "root"))


def answer_path(cohort, label):
    return EVALUATOR / f"ld1719_{cohort}-{label}.answer.json"


def tag_for(cohort, label, rung):
    return f"{cohort}-{label}-{rung}"


def generate(cohort, label, work):
    config = read(BASE)
    geometry = read(at(config["source_geometry"]))
    branches = read(at(config["source_contract"]))["selections"]["S3"]["optimal_edit_sets"]
    assert len(branches) == 940
    generator.LABELS = LABELS[cohort]
    destination = answer_path(cohort, label)
    prior = read(destination)
    generator.SEED = prior["draw_seed"] if prior else secrets.randbits(63)
    full, key, draw, provenance = generator.source_and_packet(label, work, CARDS, geometry, branches)
    truth = key | dict(draw_seed=generator.SEED, draw=draw, provenance=provenance, source=work["id"])
    if prior:
        assert json.dumps(truth, sort_keys=True) == json.dumps(prior, sort_keys=True), (
            "Saved evaluator packet differs from regenerated plant"
        )
    else:
        write(destination, truth)
        destination.chmod(0o600)
    return full, truth, pin(destination)


def build_plant(full, truth, tag, rung, lang, end):
    def exporter(entry, args, label, cap):
        timing = launch(entry, args, label, cap, end)
        assert good(timing), timing
        return timing

    ladder.ASSETS, ladder.TMP, ladder.child = ASSETS, TMP, exporter
    cuts = cuts_for(rung)
    assert sum(cuts) == rung
    path, root = pair(tag)
    plant = mask(full, cuts)
    check_packet(plant, CARDS)
    physical = replay(plant, truth, "L1249")
    write(path, plant)
    diagnostics, timing = ladder.export(path, root, lang, truth, f"ld1719_{tag}", end)
    return dict(packet=pin(path), root=pin(root), language=lang, supplied=rung), dict(
        replay=physical, domains=diagnostics, export_timing=timing)


def build_shuffle(tag, rung, lang, seed):
    path, root = pair(tag)
    plant = read(path)
    protected, cuts = protected_positions(), cuts_for(rung)
    assert len(protected) == 185
    null, evidence = shuffle(plant, cuts, protected, seed)
    changed = shuffle_checks(plant, null, cuts, protected, evidence)
    check_packet(null, CARDS)
    dest, null_root = pair(f"{tag}-shuffle")
    write(dest, null)
    assert graph(load_case(path).packet()) == graph(load_case(dest).packet())
    if not null_root.exists():
        null_root.hardlink_to(root)
    assert pin(null_root)["sha256"] == pin(root)["sha256"]
    return dict(packet=pin(dest), root=pin(null_root), language=lang, supplied=rung,
                shuffle=dict(seed=seed, protected=len(protected), changed=changed, messages=evidence))


def prepare_sealed(rung, end):
    works = read(source_receipt("sealed"))["works"]
    tags = [tag_for("sealed", label, rung) for label in LABELS["sealed"]]
    inputs, answers = {}, {}
    for label, tag in zip(LABELS["sealed"], tags, strict=True):
        full, truth, answers[tag] = generate("sealed", label, works[label])
        lang = label[:2]
        inputs[tag], _ = build_plant(full, truth, tag, rung, lang, end)
        if label.endswith("0"):
            null = build_shuffle(tag, rung, lang, truth["draw"]["seeds"]["shuffle"])
            inputs[f"{tag}-shuffle"] = {k: v for k, v in null.items() if k != "shuffle"}
    return dict(tags=tags, inputs=inputs, answer_commitments=answers,
                source_commitment=pin(source_receipt("sealed")))


def choose_sources(cohort, end):
    if source_receipt(cohort).exists():
        return read(source_receipt(cohort))["works"]
    attempts = list(TMP.glob(f"ld1719_{cohort}-sources-*.timing.json"))
    for _ in range(2 - len(attempts)):
        timing = launch("ld1719_sources.py", (cohort,), f"{cohort}-sources", 600, end)
        if good(timing):
            return read(source_receipt(cohort))["works"]
        if timing["watchdog"] != "threads":
            raise RuntimeError(f"{cohort} public source lookup failed: {timing['log']['path']}")
    raise RuntimeError(f"{cohort} public source lookup reached the thread guard twice")
