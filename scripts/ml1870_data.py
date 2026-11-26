"""Source audit and L1249 practice packets for the paired move-menu test."""

from collections import Counter
from hashlib import sha256
from random import Random
import re
from subprocess import run
from unittest.mock import patch

from el1774_model import IDENTITY, proposal
from ft1578_runtime import ROOT, free_disk, pin, read, verify, write
from lw1780_data import FRAME, practice
from lw1780_layout import physical
from nj1606_common import LENGTHS, mask, shuffle
from nj1775_model import bank, practice_draw, separated
from sw1791_floor import fetch_book

OUT = ROOT / "results/menul_1870_20261126"
WORK = OUT / "generated"
PANEL = ROOT / "results/sealw4na2_1791_20261125"
BOOKS = {
    "en0": (19069, "The Silent House", "Fergus Hume", "English"),
    "en1": (2868, "The Green Mummy", "Fergus Hume", "English"),
    "fi0": (50804, "Kaukainen onni", "Arvi Järventaus", "Finnish"),
    "fresh-en0": (56241, "The Indian Bangle", "Fergus Hume", "English"),
    "fresh-en1": (55510, "Lady Jim of Curzon Street", "Fergus Hume", "English"),
    "fresh-fi0": (61746, "Pahkakuppi ynnä muita kertomuksia", "Kalle Kajander", "Finnish"),
    "fresh-fi1": (61049, "Kruununtorppari", "Väinö Kataja", "Finnish"),
    "lower-en": (24769, "The Opal Serpent", "Fergus Hume", "English"),
}
PILOT = ("en0", "en1", "fi0")
FRESH = ("fresh-en0", "fresh-en1", "fresh-fi0", "fresh-fi1")
EXCLUDED = re.compile(r"letterem_1868|sattrack_1867|LE[T]?TEREM_|SATTRACK_", re.I)
META = re.compile(
    r"(?:^|_)(?:sources?|books?|protocol|source_audit|source_exclusion|freeze|reservation|"
    r"stage0|opened_inputs|sealed_inputs|tracked_rows?|manifest)(?:_AT_FREEZE)?\.(?:json|md)$", re.I)


def git_bytes(*args):
    return run(["git", "-c", "pack.threads=1", "-c", "grep.threads=1", *args],
               cwd=ROOT, check=True, capture_output=True, timeout=150).stdout


def source_catalog(tags):
    import sw1791_floor

    with patch.object(sw1791_floor, "WORK", WORK):
        return {tag: fetch_book(BOOKS[tag]) for tag in tags}


def source_audit(sources, revision, since=None):
    """Compare recorded public editions across the tracked research history."""
    areas = ("--", "notes/", "scripts/", "results/")
    if since is None:
        tracked = git_bytes("ls-tree", "-r", "--name-only", revision, *areas)
    else:
        tracked = git_bytes("diff", "--no-renames", "--diff-filter=AM", "--name-only", since, revision, *areas)
    paths = [p for p in tracked.decode().splitlines() if not EXCLUDED.search(p) and (
        p.startswith(("notes/", "scripts/")) or
        (p.count("/") == 2 and META.search(p.rsplit("/", 1)[-1])))]
    patterns, literals = {}, {}
    for tag, source in sources.items():
        number = source["id"]
        literals[tag] = (source["title"].casefold(), source["raw"]["sha256"], source["normalized_sha256"])
        patterns[tag] = re.compile("|".join((
            rf"(?:pg|/(?:ebooks|epub|files)/){number}(?!\d)",
            rf'"(?:id|ebook|book|book_id|gutenberg_id|work)"\s*:\s*"?{number}(?!\d)',
            rf"\(\s*{number}\s*,\s*['\"]",
        )))
    matches = {tag: [] for tag in sources}
    batch = git_bytes_batch(revision, paths)
    offset = 0
    for path in paths:
        end = batch.index(b"\n", offset)
        _, kind, size = batch[offset:end].split()
        assert kind == b"blob", path
        finish = end + 1 + int(size)
        data = batch[end + 1:finish].decode("utf-8", errors="replace").casefold()
        for tag, query in patterns.items():
            if any(term in data for term in literals[tag]) or (
                    str(sources[tag]["id"]) in data and query.search(data)):
                matches[tag].append(path)
        offset = finish + 1
    assert offset == len(batch)
    assert len({spec["normalized_sha256"] for spec in sources.values()}) == len(sources)
    return dict(revision=revision, since=since, compared_paths=len(paths), scope="Tracked notes, source declarations and named public metadata across earlier steps.",
                matches=matches, fields=["edition ID", "title", "raw SHA-256", "normalized SHA-256"])


def git_bytes_batch(revision, paths):
    if not paths:
        return b""
    return run(["git", "cat-file", "--batch"], cwd=ROOT, check=True, capture_output=True,
               input="".join(f"{revision}:{p}\n" for p in paths).encode(), timeout=150).stdout


def seed(master, label):
    return int.from_bytes(sha256(f"MENUL1870/{master}/{label}".encode()).digest()[:16], "big")


def cuts(total):
    if total == sum(LENGTHS):
        return list(LENGTHS)
    basis = read(PANEL / "FLOOR_PROTOCOL.json")["cuts"]
    quotas = [divmod(total * count, sum(basis)) for count in basis]
    remainder = total - sum(whole for whole, _ in quotas)
    extra = set(sorted(range(9), key=lambda i: (-quotas[i][1], i))[:remainder])
    return [whole + (i in extra) for i, (whole, _) in enumerate(quotas)]


def draw(model, source, master, supplied):
    text, offsets = model.source(source, seed(master, "text"))
    for attempt in range(64):
        free_disk()
        sites = list(bank("no-adjacent", seed(master, f"{attempt}/bank")))
        key_seed = seed(master, f"{attempt}/key")
        stats, cipher = practice_draw(model, text, "L1249", sites, key_seed, audit=True)
        if stats["doubles"] == 0:
            break
    else:
        raise RuntimeError("No natural-zero deck in 64 draws")
    rng = Random(key_seed)
    q = rng.sample(range(83), 83)
    rows = [proposal("L1249", letter, rng) for letter in range(27)]
    assert separated(sites, 83)
    key = dict(q=q, T=rows, plaintext=text)
    packet = mask(dict(n=83, a=27, sites=sites, names=[], moves=[[0, IDENTITY]],
                       lm="-", source_model="-", ciphertext=cipher, crib=text), cuts(supplied))
    return packet, key, dict(stats=stats, attempts=attempt + 1, offsets=offsets,
                             replay=physical(packet, key, frozen_law=False))


def shuffled(packet, supplied, master):
    from cz1759_model import prefix_lengths

    frame = read(FRAME)["framing"]
    protected = {(m, t+k) for i, s, j, u, width in frame["planted_windows"]
                 for m, t in ((i, s), (j, u)) for k in range(width)}
    protected.update((m, t) for i, j, depth in frame["opening_pairs"]
                     for m in (i, j) for t in range(depth + 1))
    result, detail = shuffle(packet, cuts(supplied), protected, seed(master, "shuffle"))
    assert result["crib"] == packet["crib"]
    for before, after, count in zip(packet["ciphertext"], result["ciphertext"], cuts(supplied), strict=True):
        assert before[:count] == after[:count]
        assert Counter(before) == Counter(after)
        assert before != after and all(a != b for a, b in zip(after, after[1:]))
    assert all(result["ciphertext"][m][t] == packet["ciphertext"][m][t] for m, t in protected)
    assert prefix_lengths(result["ciphertext"]) == list(map(tuple, frame["opening_pairs"]))
    return result, detail


def control_source():
    source = read(PANEL / "FLOOR_PROTOCOL.json")["sources"]["floor-en1"]
    verify(source["raw"])
    return source


def save_draw(tag, packet, key):
    path = WORK / "inputs" / f"{tag}.packet.json"
    write(path, packet)
    answer = None
    if key is not None:
        answer = WORK / "evaluator" / f"{tag}.key.json"
        write(answer, key)
        answer.chmod(0o600)
    return dict(packet=pin(path), answer=pin(answer) if answer else None)
