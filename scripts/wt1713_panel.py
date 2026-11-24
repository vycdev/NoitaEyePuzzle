"""Freeze and generate the fresh bilingual whole-text practice panel."""
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import collections
import random
import secrets
import subprocess
import sys

from ft1578_runtime import ROOT, pin, read, utc, verify, write
from wt1713_run import OLD, OUT, WORK, bulk
import ws1709_generate as old

BOOKS = {
    "fresh-en0": dict(id=1709, title="New Grub Street", author="George Gissing", language="English"),
    "fresh-en1": dict(id=2084, title="The Way of All Flesh", author="Samuel Butler", language="English"),
    "fresh-fi0": dict(id=15514, title="Maaemon lapsia: Kertomus", author="Arvid Järnefelt", language="Finnish"),
    "fresh-fi1": dict(id=43798, title="Haaksirikkoiset", author="Kyösti Wilkuna", language="Finnish"),
}
MIRRORS = {
    1709: "New-Grub-Street_1709/master/1709-0.txt",
    2084: "The-Way-of-All-Flesh_2084/master/2084.txt",
    15514: "Maaemon-lapsiaKertomus_15514/master/15514-8.txt",
    43798: "Haaksirikkoiset_43798/master/43798-8.txt",
}
PRIOR = (*old.PRIOR,
         str((OLD / "FREEZE.json").relative_to(ROOT / "results")),
         "sealed57_1709_20261123/SEALED_INPUTS.json",
         "exacthit57_1708_20261123/PILOT_INPUTS.json",
         "jointend780_37_1707_20261123/SEALED_INPUTS.json",
         "shuffleproof43_1710_20261123/SEALED_INPUTS.json",
         "hidden57_1712_20261124/FREEZE.json",
         "hidden57_1712_20261124/SEALED_INPUTS.json",
         "multipin750_37_1711_20261124/mp1711_draws.json")


def local(tag):
    return bulk(tag, "packet.json"), bulk(tag, "root.json")


def answer_path(tag):
    return WORK / "wt1713_evaluator" / f"wt1713_{tag}.answer.json"


def sources():
    def dest(tag):
        return bulk(tag, "book.txt")

    with patch.multiple(old, BOOKS=BOOKS, MIRRORS=MIRRORS, PRIOR=PRIOR, source_path=dest):
        return old.prepare_sources()


def generate(revision, output):
    from ch1704_inputs import audit_domains
    from cl1466_engine import LayoutCase, load_case
    from ds1484_packets import encrypt
    from nj1606_common import check_packet, replay
    from rr1702_inputs import generate_key, specifications
    from ws1709_worker import export_root
    from wt1713_worker import shuffle_case

    freeze_file = OUT / "FREEZE.json"
    assert subprocess.check_output(
        ["git", "show", f"{revision}:{freeze_file.relative_to(ROOT)}"], cwd=ROOT
    ) == freeze_file.read_bytes()
    freeze = read(freeze_file)
    for spec in freeze["code"].values():
        verify(spec)
    verify(freeze["framing"]["geometry"], old.GEOMETRY)
    verify(freeze["native"])
    verify(freeze["ranker"])
    answer_path("dummy").parent.mkdir(mode=0o700, exist_ok=True)
    sky = read(old.GEOMETRY)
    scope = dict(collections=collections, random=random, L=sky["lengths"], A=27,
                 NODES=sky["opening_tree"], PAIRS=sky["opening_pairs"], geometry=lambda: sky)
    specifications("eg1279_common.py", {"Union", "partition"}, scope)
    specifications("eg1279_priors.py", {"lcp"}, scope)
    specifications("eg1279_generator.py", {"source", "tree_source"}, scope)
    n, a = 83, 27
    readers = [n * x // a for x in range(a)]
    inputs, commitments, provenance = {}, {}, {}
    for index, tag in enumerate(BOOKS):
        book = freeze["sources"]["books"][tag]
        body = old.text_body((ROOT / verify(book["source"])["path"]).read_bytes())
        assert sha256(body.encode()).hexdigest() == book["normalized_sha256"]
        corpus = [26 if c == " " else ord(c) - 97 for c in body]
        rejected = []
        for draw in range(32):
            text_seed = 1713000000 + 100 * index + draw
            try:
                text, draw_record = scope["source"](corpus, text_seed, "P")
                break
            except AssertionError:
                rejected.append(text_seed)
        else:
            raise ValueError(f"All frozen geometry attempts failed for {tag}")
        key_seed = secrets.randbits(64)
        key = generate_key(n, readers, key_seed)
        key["plaintext"] = text
        cipher = encrypt(text, key["q"], key["T"], readers)
        assert all(scope["lcp"](cipher[i], cipher[j]) == depth for i, j, depth in scope["PAIRS"])
        case = LayoutCase(n, a, {}, {0: list(range(n))}, cipher, text, "-", "-", readers)
        packet = asdict(case) | {"names": [], "moves": [[0, case.moves[0]]]}
        check_packet(packet, n)
        known = replay(packet, key, "L1249")
        packet_path, root_path = local(tag)
        write(packet_path, packet)
        export_root(packet_path, root_path)
        root = read(root_path)
        assert root["status"] == "ROOT_COMPLETE"
        domain_count = audit_domains(load_case(packet_path), root, key)
        shuffle_tag = f"{tag}-shuffle"
        evidence = bulk(shuffle_tag, "evidence.json")
        shuffle_case(packet_path, root_path, *local(shuffle_tag), evidence, seed=17131000 + index)
        witness = answer_path(tag)
        assert not witness.exists()
        write(witness, dict(key, key_seed=key_seed, text_seed=text_seed, draw=draw_record))
        witness.chmod(0o600)
        commitments[tag] = pin(witness)
        provenance[tag] = dict(book=book["catalogue"], text_seed=text_seed, geometry_retries=rejected,
                               known_key_replay=known, root_masks=domain_count, shuffle=read(evidence))
        for unit in (tag, shuffle_tag):
            paths = local(unit)
            inputs[unit] = dict(packet=pin(paths[0]), root=pin(paths[1]))
    write(output, dict(status="INPUTS_SEALED", utc=utc(), freeze_commit=revision,
                       inputs=inputs, evaluator_commitments=commitments, provenance=provenance))


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    if action == "sources":
        write(Path(args[0]), sources())
    elif action == "generate":
        generate(args[0], Path(args[1]))
    else:
        raise ValueError(action)
