"""Create and independently replay nine-message synthetic 83-card puzzles."""
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path
import collections
import random
import secrets
import sys

from ft1578_runtime import ROOT, pin, read, verify, write

WORK = ROOT / "generated/sealed83_1716"
OUT = ROOT / "results/sealed83_1716_20261124"
ARCHIVE = ROOT / "results/wholetext83_1713_20261124"
OLD57 = ROOT / "generated/sealed57_1709"
GEOMETRY = ROOT / "results/eyegeom_1279_20261110/EYE_GEOMETRY.json"
SOURCES = {
    "en0": OLD57 / "assets/ws1709_en0-book.txt",
    "en1": OLD57 / "assets/ws1709_en1-book.txt",
    "fi0": OLD57 / "assets/ws1709_fi0-book.txt",
    "fi1": OLD57 / "assets/ws1709_fi1-book.txt",
    "hidden-en": ROOT / "results/near_class_replication_20261025/generated/sources/pg1400.txt",
    "hidden-fi": ROOT / "results/near_class_replication_20261025/generated/sources/pg11940.txt",
}
READERS = [83 * x // 27 for x in range(27)]


def file(tag, suffix):
    return WORK / f"sd1716_{tag}.{suffix}"


def answer_file(tag):
    return WORK / "sd1716_evaluator" / f"sd1716_{tag}.answer.json"


def archive_cases():
    return {tag: tuple(Path(verify(row["inputs"][kind])["path"]) for kind in ("packet", "root"))
            for tag, row in read(ARCHIVE / "STAGE0.json")["archives"].items()}


def source_info(path):
    from ws1709_generate import text_body

    text = text_body(path.read_bytes())
    return text, dict(source=pin(path), normalized_sha256=sha256(text.encode()).hexdigest())


def plant(tag, source, source_seed, key_seed, *, hidden=False):
    from cl1466_engine import LayoutCase
    from ds1484_packets import encrypt
    from nj1606_common import CUTS_960, mask
    from rr1702_inputs import generate_key, specifications

    body, _ = source_info(source)
    corpus = [26 if c == " " else ord(c) - 97 for c in body]
    sky = read(GEOMETRY)
    scope = dict(collections=collections, random=random, L=sky["lengths"], A=27,
                 NODES=sky["opening_tree"], PAIRS=sky["opening_pairs"], geometry=lambda: sky)
    specifications("eg1279_common.py", {"Union", "partition"}, scope)
    specifications("eg1279_priors.py", {"lcp"}, scope)
    specifications("eg1279_generator.py", {"source", "tree_source"}, scope)
    for offset in range(32):
        try:
            text, provenance = scope["source"](corpus, source_seed + offset, "P")
        except AssertionError:
            continue
        break
    else:
        raise ValueError(f"No geometry-compatible local draw for {tag}")
    key = generate_key(83, READERS, key_seed)
    key["plaintext"] = text
    cipher = encrypt(text, key["q"], key["T"], READERS)
    assert all(scope["lcp"](cipher[i], cipher[j]) == depth for i, j, depth in scope["PAIRS"])
    assert all(x != y for line in cipher for x, y in zip(line, line[1:]))
    case = LayoutCase(83, 27, {}, {0: list(range(83))}, cipher, text, "-", "-", READERS)
    packet = asdict(case) | {"names": [], "moves": [[0, case.moves[0]]]}
    if hidden:
        packet = mask(packet, CUTS_960)
    return packet, dict(key, source_seed=source_seed + offset, key_seed=key_seed, draw=provenance)


def controls():
    from nj1606_common import replay

    old = {Path(row["path"]).name: row for row in read(ARCHIVE / "RETENTION.json")["files"]}
    receipts = {}
    for tag, (packet, _) in archive_cases().items():
        witness = verify(old[f"wt1713_{tag}.witness.json"])
        receipts[tag] = dict(packet=pin(packet), witness=witness,
                             roundtrip=replay(read(packet), read(ROOT / witness["path"]), "L1249"))
    packet, key = plant("control", SOURCES["hidden-en"], 1716000000, 1716990000)
    packet_path, key_path = file("control", "packet.json"), file("control", "witness.json")
    write(packet_path, packet)
    write(key_path, key)
    receipts["fresh"] = dict(packet=pin(packet_path), witness=pin(key_path),
                             roundtrip=replay(packet, key, "L1249"))
    return receipts


def generate(freeze, tags):
    from ch1704_inputs import audit_domains
    from cl1466_engine import load_case
    from nj1606_common import replay
    from ws1709_worker import export_root
    from wt1713_worker import shuffle_case

    answer_file(tags[0]).parent.mkdir(mode=0o700, exist_ok=True)
    inputs, witnesses, evidence = {}, {}, {}
    for tag in tags:
        index = list(SOURCES).index(tag)
        spec = freeze["sources"][tag]
        path = ROOT / verify(spec["source"])["path"]
        assert source_info(path)[1] == spec
        assert not answer_file(tag).exists()
        packet, answer = plant(tag, path, 1716000100 + 100*index, secrets.randbits(64),
                               hidden=tag.startswith("hidden-"))
        packet_path, root_path = file(tag, "packet.json"), file(tag, "root.json")
        write(packet_path, packet)
        export_root(packet_path, root_path)
        root = read(root_path)
        assert root["status"] == "ROOT_COMPLETE" and root["root_consistent"]
        masks = audit_domains(load_case(packet_path), root, answer)
        checked = replay(packet, answer, "L1249")
        write(answer_file(tag), answer)
        answer_file(tag).chmod(0o600)
        witnesses[tag] = pin(answer_file(tag))
        inputs[tag] = dict(packet=pin(packet_path), root=pin(root_path))
        evidence[tag] = dict(root_masks=masks, roundtrip=checked)
        if tag in ("en0", "fi0"):
            control = tag + "-shuffle"
            null_packet, null_root = file(control, "packet.json"), file(control, "root.json")
            record = file(control, "construction.json")
            shuffle_case(packet_path, root_path, null_packet, null_root, record, seed=17161000 + index)
            inputs[control] = dict(packet=pin(null_packet), root=pin(null_root))
            evidence[control] = read(record)
    return dict(inputs=inputs, evaluator_commitments=witnesses, construction=evidence)


if __name__ == "__main__":
    action, target, *tags = sys.argv[1:]
    result = controls() if action == "controls" else generate(read(OUT / "FREEZE.json"), tags)
    write(Path(target), result)
