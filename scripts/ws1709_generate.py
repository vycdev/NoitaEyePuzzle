"""Generate and seal synthetic L1249 witnesses in a separate evaluator child."""
from collections import Counter
from dataclasses import asdict, replace
from hashlib import sha256
import json
from pathlib import Path
import collections
import random
import re
import secrets
import subprocess
import sys
import unicodedata
from urllib.request import Request, urlopen

from ft1578_runtime import ROOT, pin, read, utc, verify, write
from ws1709_run import OUT, WORK, local

GEOMETRY = ROOT / "results/eyegeom_1279_20261110/EYE_GEOMETRY.json"
CUTS = (86, 89, 103, 88, 119, 108, 103, 104, 99)
BOOKS = {
    "en0": dict(id=308, title="Three Men in a Boat", author="Jerome K. Jerome", language="English"),
    "en1": dict(id=619, title="The Warden", author="Anthony Trollope", language="English"),
    "fi0": dict(id=12780, title="Laulu tulipunaisesta kukasta", author="Johannes Linnankoski", language="Finnish"),
    "fi1": dict(id=11879, title="Vaaralla: Kuvia laitakaupungilta", author="Teuvo Pakkala", language="Finnish"),
}
MIRRORS = {
    308: "Three-Men-in-a-Boat_308/master/308-0.txt",
    619: "The-Warden_619/master/619.txt",
    12780: "Laulu-tulipunaisesta-kukasta_12780/master/12780-8.txt",
    11879: "VaarallaKuvia-laitakaupungilta_11879/master/11879-8.txt",
}
PRIOR = (
    "decktext83_1568_20261121/STAGE0.json",
    "fulltextlong_1578_20261122/INPUTS.json",
    "wholetext57_1694_20261123/FREEZE.json",
    "wholetextlong_1700_20261123/FREEZE.json",
    "rowrepair57_1702_20261123/PILOT_INPUTS.json",
    "corehit57_1704_20261123/PILOT_INPUTS.json",
    "multistart43_1705_20261123/SEALED_INPUTS.json",
    "prefixrepair43_1695_20261123/SEALED43_INPUTS.json",
    "hiddenengine43_1699_20261123/SEALED_SOURCES.json",
    "exacthit57_1708_20261123/FREEZE.json",
)


def answer_path(tag):
    return WORK / "evaluator" / f"ws1709_{tag}.answer.json"


def source_path(tag):
    return WORK / "assets" / f"ws1709_{tag}-book.txt"


def normalize(text):
    value = unicodedata.normalize("NFKD", text.casefold())
    return re.sub("[^a-z]+", " ", "".join(c for c in value if not unicodedata.combining(c))).strip()


def decode_source(data):
    try:
        return data.decode("utf-8-sig"), "utf-8-sig"
    except UnicodeDecodeError:
        return data.decode("iso-8859-1"), "iso-8859-1"


def text_body(data):
    raw, _ = decode_source(data)
    marker = r"^\*\*\*\s*{mark} OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*"
    start, end = [re.search(marker.format(mark=mark), raw, re.M | re.I) for mark in ("START", "END")]
    if start is None or end is None or start.end() >= end.start():
        raise ValueError("Missing the expected Gutenberg body markers")
    body = normalize(raw[start.end():end.start()])
    if len(body) < 25000:
        raise ValueError("Public prose body is too short")
    return body


def prepare_sources():
    metadata = [ROOT / "results" / item for item in PRIOR]
    records = {str(path.relative_to(ROOT)): json.dumps(read(path), ensure_ascii=False)
               for path in metadata if path.is_file()}
    result = {}
    for tag, book in BOOKS.items():
        number = book["id"]
        catalogue = f"https://www.gutenberg.org/ebooks/{number}"
        ids = re.compile(rf"(?:\bpg[:_-]?|ebooks/|epub/){number}\b", re.I)
        title = " " + normalize(book["title"]) + " "
        duplicates = [path for path, data in records.items()
                      if ids.search(data) or title in f" {normalize(data)} "]
        if duplicates:
            raise ValueError(f"Book {number} appears in prior practice metadata: {duplicates}")
        urls = (f"https://raw.githubusercontent.com/GITenberg/{MIRRORS[number]}",
                f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt",
                f"https://www.gutenberg.org/files/{number}/{number}-0.txt",
                f"https://www.gutenberg.org/ebooks/{number}.txt.utf-8")
        attempts = []
        destination = source_path(tag)
        for url in urls:
            try:
                with urlopen(Request(url, headers={"User-Agent": "Noita synthetic puzzle research"}),
                             timeout=12) as response:
                    raw = response.read(2_000_000)
                body = text_body(raw)
                header, encoding = decode_source(raw[:4000])
                title_field = re.search(r"^Title:\s*(.+)$", header, re.I | re.M)
                language = re.search(r"^Language:\s*(.+)$", header, re.I | re.M)
                if (not title_field or not normalize(book["title"]).startswith(normalize(title_field[1]))
                        or not language or language[1].strip().casefold() != book["language"].casefold()):
                    raise ValueError("Public book header does not match the expected title")
            except (OSError, ValueError) as error:
                attempts.append(f"{url}: {error}")
                continue
            destination.write_bytes(raw)
            break
        else:
            raise RuntimeError("Public book download failed: " + " | ".join(attempts))
        body_hash = sha256(body.encode()).hexdigest()
        file_pin = pin(destination)
        assert all(body_hash not in data and file_pin["sha256"] not in data for data in records.values())
        result[tag] = dict(book, catalogue=catalogue, download=url,
                           source=file_pin, normalized_sha256=body_hash, length=len(body), encoding=encoding)
    assert len({item["normalized_sha256"] for item in result.values()}) == 4
    return dict(books=result, checked=list(records), missing=[name for name in PRIOR
                   if name not in {path.removeprefix("results/") for path in records}])


def make_shuffle(plant, seed, destination):
    from h43_1607_packets import shuffle_checks
    from nj1606_common import check_packet, mask, protected_positions, shuffle

    protected = protected_positions()
    prefix = mask(plant, CUTS)
    null, evidence = shuffle(prefix, CUTS, protected, seed)
    check_packet(null, 57)
    changed = shuffle_checks(prefix, null, CUTS, protected, evidence)
    assert sum(CUTS) == 899 and all(row["changed"] > 0 for row in evidence)
    for source, permuted in zip(plant["ciphertext"], null["ciphertext"], strict=True):
        assert Counter(source) == Counter(permuted)
        assert all(a != b for a, b in zip(permuted, permuted[1:]))
    write(destination, null)
    return dict(seed=seed, protected_cells=len(protected), supplied=sum(CUTS),
                changed=changed, messages=evidence)


def export_case(case, root_path):
    from ch1704_native import NativeRoot
    import ch1704_native
    from ws1709_worker import NATIVE

    ch1704_native.NATIVE_LIBRARY = NATIVE
    native = NativeRoot(WORK / "tmp" / f"{root_path.stem}.export")
    result = native.propagate(case, [], (), cap=90)
    assert result is not None
    sealed_root = {k: result[k] for k in ("status", "root_domains", "root_complete", "root_consistent")}
    write(root_path, sealed_root)
    return sealed_root


def generate_packets(revision, output):
    from ch1704_inputs import audit_domains
    from cl1466_engine import LayoutCase, load_case
    from ds1484_packets import encrypt, graph
    from nj1606_common import check_packet, replay
    from rr1702_inputs import generate_key, specifications

    freeze_file = OUT / "FREEZE.json"
    revision_copy = subprocess.check_output(
        ["git", "show", f"{revision}:{freeze_file.relative_to(ROOT)}"], cwd=ROOT)
    assert revision_copy == freeze_file.read_bytes()
    freeze = read(freeze_file)
    verify(freeze["framing"]["geometry"], GEOMETRY)
    verify(freeze["native"])
    for spec in freeze["code"].values():
        verify(spec)
    (WORK / "evaluator").chmod(0o700)
    sky = read(GEOMETRY)
    scope = dict(collections=collections, random=random, L=sky["lengths"], A=27,
                 NODES=sky["opening_tree"], PAIRS=sky["opening_pairs"], geometry=lambda: sky)
    specifications("eg1279_common.py", {"Union", "partition"}, scope)
    specifications("eg1279_priors.py", {"lcp"}, scope)
    specifications("eg1279_generator.py", {"source", "tree_source"}, scope)
    n, a = 57, 27
    readers = [n * x // a for x in range(a)]
    public_inputs, commitments, provenance = {}, {}, {}
    for index, (tag, book) in enumerate(freeze["public_sources"]["books"].items()):
        body = text_body((ROOT / verify(book["source"])["path"]).read_bytes())
        assert sha256(body.encode()).hexdigest() == book["normalized_sha256"]
        corpus = [26 if c == " " else ord(c) - 97 for c in body]
        rejected = []
        for draw in range(32):
            text_seed = 1709000000 + 100 * index + draw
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
        check_packet(packet, 57)
        known = replay(packet, key, "L1249")
        packet_path, root_path = local(tag)
        write(packet_path, packet)
        root = export_case(case, root_path)
        assert root["status"] == "ROOT_COMPLETE"
        domain_count = audit_domains(case, root, key)
        shuffle_tag = tag + "-shuffle"
        shuffle_packet, shuffle_root = local(shuffle_tag)
        evidence = make_shuffle(packet, 1709100000 + index, shuffle_packet)
        null = load_case(shuffle_packet)
        # The root propagation depends only on the shared observed prefix.
        assert graph(null.packet()) == graph(replace(case, crib=null.crib).packet())
        export_case(null, shuffle_root)
        witness = answer_path(tag)
        assert not witness.exists()
        write(witness, dict(key, key_seed=key_seed, text_seed=text_seed, draw=draw_record))
        witness.chmod(0o600)
        commitments[tag] = pin(witness)
        provenance[tag] = dict(book=book["catalogue"], text_seed=text_seed, geometry_retries=rejected,
                               known_key_replay=known, applicable_root_masks=domain_count, shuffle=evidence)
        for unit in (tag, shuffle_tag):
            packet_path, root_path = local(unit)
            public_inputs[unit] = dict(packet=pin(packet_path), root=pin(root_path))
    write(output, dict(status="SEALED_INPUTS_ANSWERS_SEPARATE", utc=utc(), freeze_commit=revision,
                       inputs=public_inputs, evaluator_commitments=commitments, provenance=provenance))


if __name__ == "__main__":
    generate_packets(sys.argv[1], Path(sys.argv[2]))
