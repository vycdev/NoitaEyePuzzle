"""Draw local public-text practice packets and inspect only named graded cases."""
from contextlib import contextmanager
import secrets
from unittest.mock import patch

import c43_1735_runtime as rt
import ld1719_runtime as ladder


SOURCES = {
    "bracket": rt.ROOT / "generated/bracket43_1726/evaluator/ld1719_opened_sources.json",
    "ladder": rt.ROOT / "generated/ladder43_1719/ld1719_evaluator/ld1719_opened_sources.json",
}
HISTORICAL = ("sealed-en0-720", "opened-en0-600", "opened-fi0-600", "sealed-fi1-720",
              "sealed-en0-720-shuffle", "sealed-fi0-720-shuffle")


def pair(entry):
    return tuple(rt.at(entry[k]) for k in ("packet", "root"))


def old(tag):
    assert tag in HISTORICAL
    record = rt.read(rt.HISTORY / f"{tag}.json")
    spec = record.get("answer")
    if tag.startswith("sealed") and not tag.endswith("shuffle"):
        graded = rt.read(rt.HISTORY / "STAGE2_S3_GRADE.json")["grades"]
        assert tag.split("-")[1] in graded or tag in graded
        spec = rt.read(rt.HISTORY / "SEALED_INPUTS.json")["answer_commitments"][tag]
    return pair(record["input"]), record["case"], spec


@contextmanager
def read_answer(spec):
    path = rt.ROOT / spec["path"]
    original = path.stat().st_mode & 0o777
    if original == 0:
        path.chmod(0o600)
    try:
        yield rt.read(rt.at(spec))
    finally:
        if original == 0:
            path.chmod(0)


def known_draw(end):
    from nj1606_common import replay

    work = rt.read(SOURCES["ladder"])["works"]["en0"]
    full, key, provenance = sample("en0", ("en0",), work, set())
    # This direct control is fresh and uses the full, named key.
    result = replay(full, key, "L1249")
    assert result == dict(decoded=True, forward=True, reverse=True, letters=1027, messages=9)
    assert rt.awake() < end
    return result | provenance


def sample(label, labels, work, excluded):
    from nj1606_common import LENGTHS
    import px1695_packets as generator
    from sc1409_replay_io import text_hash

    geometry = rt.read(rt.ROOT / generator.GEOMETRY)
    branches = rt.read(rt.ROOT / generator.CONTRACT)["selections"]["S3"]["optimal_edit_sets"]
    assert len(branches) == 940
    for _ in range(100):
        seed = secrets.randbits(63)
        with patch.multiple(generator, LABELS=labels, SEED=seed):
            full, key, details, provenance = generator.source_and_packet(label, work, 43, geometry, branches)
        offsets = provenance["prose_draw_offsets"]
        digest = text_hash(key["plaintext"])
        if all(digest != previous["text_sha256"] and (
                work["id"] != previous["source"] or all(abs(i-j) >= sum(LENGTHS)
                for i in offsets for j in previous["offsets"])) for previous in excluded):
            return full, key, dict(seed=seed, draw=details, provenance=provenance,
                                   source=work["id"], offsets=offsets, text_sha256=digest)
    raise RuntimeError(f"No nonoverlapping public passage for {label}")


def earlier_passages():
    from sc1409_replay_io import text_hash

    excluded = []
    for label in ("opened-en0-600", "opened-fi0-600"):
        _, _, spec = old(label)
        with read_answer(spec) as answer:
            excluded.append(dict(source=answer["source"],
                                 offsets=answer["provenance"]["prose_draw_offsets"],
                                 text_sha256=text_hash(answer["plaintext"])))
    return excluded


def draw(mode, end):
    """Create held-out or sealed packets after the caller verifies publication."""
    import ld1719_packets as packets
    from nj1606_prepare import cuts_for

    assert mode in ("opened", "sealed")
    label_list = ("en0", "fi0") if mode == "opened" else ("en0", "fi0", "en1", "fi1")
    opened = rt.OUT / "OPENED_INPUTS.json"
    destination = opened if mode == "opened" else rt.OUT / "SEALED_INPUTS_M43.json"
    if destination.exists():
        return rt.read(destination)
    excluded = earlier_passages()
    if mode == "sealed":
        excluded.extend(rt.read(opened)["draws"].values())
    sources = rt.read(SOURCES["bracket"])["works"]
    entries, answers, draws = {}, {}, {}
    order = tuple(f"m43-{mode}-{label}-600" for label in label_list)
    edition = {lang: sources[f"{lang}0"] for lang in ("en", "fi")}
    for label, tag in zip(label_list, order, strict=True):
        lang = label[:2]
        full, truth, draw_receipt = sample(label, label_list, edition[lang], excluded)
        excluded.append(draw_receipt)
        entries[tag], checks = packets.build_plant(full, truth, tag, 600, lang, end)
        draws[tag] = draw_receipt | dict(replay=checks["replay"], domains=checks["domains"],
                                        export_timing=checks["export_timing"])
        answer = ladder.EVALUATOR / f"{tag}.answer.json"
        rt.write(answer, truth | draw_receipt)
        answers[tag] = rt.pin(answer)
        answer.chmod(0 if mode == "sealed" else 0o600)
        if label == "en0" or (mode == "sealed" and label == "fi0"):
            null = packets.build_shuffle(tag, 600, lang, draw_receipt["draw"]["seeds"]["shuffle"])
            entries[f"{tag}-shuffle"] = null if mode == "opened" else {
                key: val for key, val in null.items() if key != "shuffle"
            }
    receipt = dict(mode=mode, cards=43, framing="L1249", cuts=cuts_for(600), supplied=600,
                   plant_order=order, inputs=entries, answer_commitments=answers,
                   public_source_bodies={lang: work["body"] for lang, work in edition.items()})
    if mode == "opened":
        receipt["draws"] = draws
    else:
        vault_receipt = ladder.EVALUATOR / "m43-sealed-provenance.json"
        rt.write(vault_receipt, draws)
        receipt["provenance_commitment"] = rt.pin(vault_receipt)
        vault_receipt.chmod(0)
    rt.write(destination, receipt)
    return receipt
