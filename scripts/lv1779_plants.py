"""Draw non-adjacent practice decks and check the frozen reader's true-row oracle."""
from hashlib import sha256
import json
from random import Random
import re
from time import process_time
from urllib.error import URLError
from urllib.request import urlopen

from cz1759_sources import normalize
from el1774_model import IDENTITY, Practice, proposal
from fm1577_common import legal
from ft1578_runtime import ROOT, awake, pin, read, write
from lr1776_data import physical
from lv1779_runtime import FREEZE, OUT, WORK, checkpoint, deadline, export, git, stage, tick
from nj1606_common import mask
from nj1775_model import N, SITES, bank, practice_draw, separated
from nj1775_run import mirror, parse_body
import sh1723_run as frozen

FRAME = ROOT / "results/commtrim_1761_20261125/PROTOCOL.json"
BOOKS = {
    "EN": (121, "Northanger Abbey", "Jane Austen", "English"),
    "FI": (13976, "Köyhää kansaa; Salakari", "Minna Canth", "Finnish"),
}
CONTROL_SEEDS = {"EN": 177901840, "FI": 177902840}
ORDER = ("EN", "FI")
BOOK_RECEIPTS = (
    ("sealed83_840_1739_20261124/V4W_FREEZE.json", "books"),
    ("bracket83_1749_20261125/SEALED_PROTOCOL.json", "stage2_books"),
    ("hiddenw4_1772_20261125/OPEN_BOOKS.json", None),
    ("hiddenw4_1772_20261125/SEALED_PROTOCOL.json", "books"),
    ("sealcrib720_1773_20261125/FREEZE.json", "books"),
    ("layoutread_1776_20261125/PROTOCOL.json", "public_sources"),
)


def excluded_books():
    upstream = read(OUT / "START.json")["upstream"]
    records, specs = [], []
    for name, field in BOOK_RECEIPTS:
        path = "results/" + name
        payload = git("show", f"{upstream}:{path}").stdout
        value = json.loads(payload)
        value = value[field] if field else value
        if "books" in value:
            value = value["books"]
        specs.extend(spec for spec in value.values() if isinstance(spec, dict))
        records.append(dict(path=path, sha256=sha256(payload).hexdigest()))
    # 1767 reused 1739/1753 inputs, as pinned by its published freeze.
    source = ROOT / "results/cribshape83_1767_20261125/FREEZE.json"
    assert set(read(source)["input_receipts"]) == {"1739", "1753"}
    records.append(pin(source))
    return specs, records


def public_books():
    excluded, receipts = excluded_books()
    archived = json.dumps(excluded, ensure_ascii=False)
    bodies, specs = {}, {}
    for tag, (number, title, author, language) in BOOKS.items():
        tick(90)
        urls = (mirror(number), f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt",
                f"https://www.gutenberg.org/ebooks/{number}.txt.utf-8")
        path = WORK / "sources" / f"pg{number}.txt"
        locator = path.with_suffix(".url")
        if not path.exists():
            for url in urls:
                try:
                    with urlopen(url, timeout=30) as connection:
                        payload = connection.read(4_000_001)
                    assert 1_000 < len(payload) <= 4_000_000
                    parse_body(payload.decode("utf-8-sig"))
                except (URLError, ValueError, AssertionError):
                    continue
                path.write_bytes(payload)
                locator.write_text(url + "\n")
                break
            else:
                raise OSError(f"Public Gutenberg text {number} unavailable from the named sources")
        url = locator.read_text().strip()
        assert url in urls
        text = path.read_text(encoding="utf-8-sig")
        header, body = parse_body(text)
        if header.strip():
            assert re.search(rf"^Language:\s*{language}\s*$", header, re.M | re.I)
            assert re.search(rf"\beBook\s*#{number}\b", header, re.I)
            assert f"Title: {title}".casefold() in header.casefold()
        else:
            assert f"EBOOK {number} ***" in text[:100]
            assert body.startswith(normalize(title)) and normalize(author) in body[:200]
        assert len(body) > 25_000
        raw, digest = pin(path), sha256(body.encode()).hexdigest()
        assert all(item.casefold() not in archived.casefold()
                   for item in (f"/ebooks/{number}\"", f"pg{number}.txt", title, raw["sha256"], digest))
        spec = dict(id=number, title=title, author=author, language=language, url=url,
                    catalog=f"https://www.gutenberg.org/ebooks/{number}", raw=raw,
                    normalized_sha256=digest, normalized_characters=len(body))
        bodies[number], specs[tag] = body, spec
    assert len({s["normalized_sha256"] for s in specs.values()}) == len(specs)
    return Practice(read(FRAME)["framing"], bodies), specs, receipts


def draw(practice, book, master_seed):
    seeds = Random(master_seed)
    text_seed = seeds.getrandbits(64)
    text, _ = practice.source(book, text_seed)
    trials = []
    for attempt in range(64):
        tick(90)
        readers_seed, key_seed = seeds.getrandbits(64), seeds.getrandbits(64)
        sites = list(bank("no-adjacent", readers_seed))
        stats, ciphertext = practice_draw(practice, text, "L1249", sites, key_seed, audit=True)
        trials.append(stats["doubles"])
        if stats["doubles"] == 0:
            break
    else:
        raise RuntimeError("64 whole-deck draws exhausted without a natural zero-double packet")
    assert separated(sites, N)
    rng = Random(key_seed)
    reset = rng.sample(IDENTITY, N)
    rows = [proposal("L1249", x, rng) for x in range(len(SITES))]
    cuts = read(FREEZE)["cuts"]
    packet = mask(dict(n=N, a=len(sites), names=[], moves=[[0, IDENTITY]], lm="-",
                       source_model="-", sites=sites, ciphertext=ciphertext, crib=text), cuts)
    assert sum(sum(x is not None for x in body) for body in packet["crib"]) == 840
    key = dict(q=reset, T=rows, plaintext=text)
    replay = physical(packet, key, "L1249")
    return packet, key, dict(stats=stats, draws=len(trials), doubles_by_draw=trials,
                             text_seed=text_seed, reader_seed=readers_seed, key_seed=key_seed,
                             known_key_round_trip=replay)


def row_witnesses(packet, key):
    sites, text = packet["sites"], key["plaintext"]
    used = {x for body in text for x in body[:-1]}
    forbidden = []
    for letter, row in enumerate(key["T"]):
        if legal(row, letter, sites, "L1249", N):
            continue
        successors = [x for x, site in enumerate(sites) if (row[site] + 1) % N == sites[letter]]
        assert len(successors) == 1
        successor = successors[0]
        possible_pair = (letter, successor)
        assert all(pair != possible_pair for body in text for pair in zip(body, body[1:]))
        forbidden.append(dict(letter=letter, would_double_before=successor, used=letter in used,
                              destination=sites[successor], advanced_source=sites[letter],
                              planted_transition_occurrences=0))
    return dict(total_used_rows=len(used), used_rows=sorted(used),
                excluded_used_rows=sum(item["used"] for item in forbidden),
                excluded_rows=forbidden)


def true_rows(tag, packet, key):
    """Use the frozen ranked reader with exact move rows and a reset-neutral hint."""
    import os

    end = min(deadline() - 90, awake() + 3000)
    tick(90)
    started = process_time()
    fixed = packet | {"moves": list(enumerate(key["T"]))}
    pair, _ = export(f"{tag}-oracle", fixed)
    root = read(pair[1])
    root_cpu = process_time() - started
    domains = read(pair[1])["root_domains"]
    conflicts = row_witnesses(packet, key)
    if root["root_consistent"]:
        bits = [1 << ((old + 1) % N) for row in key["T"] for old in row]
        assert all(domain == bit for domain, bit in zip(domains[:len(bits)], bits, strict=True))
    else:
        assert conflicts["excluded_rows"], "True rows were rejected without a structural conflict"
    proposal_path = WORK / "inputs" / f"{tag}-oracle.proposal.json"
    output = WORK / "workers" / f"{tag}-oracle.engine.json"
    write(proposal_path, dict(q=IDENTITY, T=key["T"], rankings=[[row] for row in key["T"]],
                              menu_counts=[1] * len(SITES), prefix_hits=None))
    worker = frozen.Worker(output.stem, "engine", 1500,
                           (*pair, proposal_path, "-", output, end, os.getpid()))
    timing = frozen.wait(worker, end)
    raw = read(output) or {}
    status = raw.get("status", "ERROR") if timing["status"] == "FINISHED" else timing["status"]
    if status == "ERROR":
        raise RuntimeError((ROOT / timing["log"]["path"]).read_text())
    result = dict(status=status, root_status=root["status"], root_cpu_seconds=round(root_cpu, 6),
                  timing=timing, supplied_rows=len(SITES), supplied_reset_names=0,
                  reset_hint="Identity permutation independent of the plant",
                  inputs=list(map(pin, (*pair, proposal_path))), output=pin(output) if output.exists() else None,
                  **conflicts)
    if status == "REPLAY":
        from nj1606_common import replay

        witness = raw["certificate"]["witness"]
        assert witness["T"] == key["T"]
        result["replay"] = replay(fixed, witness, "L1249")
        result["correct"] = sum(x == y for actual, expected in zip(witness["plaintext"], key["plaintext"], strict=True)
                                for x, y in zip(actual, expected, strict=True))
        result["qualifies"] = timing["cpu_seconds"] <= 1500 and result["correct"] >= 1007
    return result


def controls():
    stage("STAGE0_CONTROLS")
    practice, specs, exclusions = public_books()
    checkpoint("CONTROL_INPUTS", status="PINNED", sources=specs, exclusions=exclusions,
               framing=pin(FRAME), generator=pin(ROOT / "scripts/nj1775_model.py"),
               control_seeds=CONTROL_SEEDS, oracle_case=ORDER[0])
    results, cases = {}, {}
    for tag in ORDER:
        packet, key, info = draw(practice, specs[tag], CONTROL_SEEDS[tag])
        tag = f"{tag}-control"
        paths = [WORK / "plants" / f"{tag}.{part}.json" for part in ("packet", "key")]
        for path, item in zip(paths, (packet, key), strict=True):
            write(path, item)
        results[tag] = info | row_witnesses(packet, key) | dict(files=list(map(pin, paths)))
        cases[tag] = packet, key
    checkpoint("ROUND_TRIPS", status="PASS", cases=results)
    stage("STAGE0_ORACLE")
    tag = f"{ORDER[0]}-control"
    oracle = true_rows(tag, *cases[tag])
    passed = oracle["status"] == "REPLAY" and oracle["timing"]["cpu_seconds"] <= 1500
    checkpoint("STAGE0", status="PASS" if passed else "STOP_TRUE_ROWS",
               pins=pin(OUT / "PINS.json"), floor=pin(OUT / "FLOOR.json"),
               controls=pin(OUT / "ROUND_TRIPS.json"), oracle_case=tag, oracle=oracle)
    return passed


if __name__ == "__main__":
    from ft1578_runtime import environment, interruptible
    from lv1779_runtime import configure

    environment(WORK / "tmp")
    interruptible()
    assert read(OUT / "FLOOR.json")["status"] == "PASS"
    configure()
    controls()
