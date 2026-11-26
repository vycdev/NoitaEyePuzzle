"""Synthetic W6 practice packets, immutable archive checks, and grading."""

from datetime import datetime
from hashlib import sha256
from random import Random
import subprocess
import sys
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

WORK = ROOT / "generated/wide6_1806"
OUT = ROOT / "results/wide6_1806_20261126"
ARCHIVE = ROOT / "results/width83_1758_20261125"
ARCHIVE_WORK = ROOT / "generated/width83_1758"
LIMIT = 5 * 2**30
N = 83
A = 27
TOTAL = 1027
DEVELOPMENT = ("w6-en", "w6-fi", "dev-en", "dev-fi")
BOOKS = {
    "en": ((8902, "The Flight of the Shadow", "George MacDonald", "English"),
           (53468, "Pam and the Countess", "Edith Elise Cowper", "English"),
           (45471, "The Girls of Chequertrees", "", "English"),
           (44115, "Lady Sybil's Choice", "", "English"),
           (47305, "The Imprudence of Prue", "", "English")),
    "fi": ((52675, "Juoppohullu", "Santeri Alkio", "Finnish"),
           (78200, "Vanhempieni romaani", "Arvid Järnefelt", "Finnish"),
           (78554, "Keveä kesäinen tarina", "Albert Theodor Gnudtzmann", "Finnish"),
           (76657, "Nuppu", "Neil Munro", "Finnish"),
           (75862, "Meri : Romaani", "Bernhard Kellermann", "Finnish")),
}
SEEDS = {"smoke": 18060001, "dev-en": 18061001, "dev-fi": 18061002}


def setup():
    for name in ("tmp", "sources", "inputs", "evaluator", "solve", "logs", "assets"):
        (WORK / name).mkdir(parents=True, exist_ok=True)
    (WORK / "evaluator").chmod(0o700)
    OUT.mkdir(parents=True, exist_ok=True)
    environment(WORK / "tmp")


def origin():
    start = read(OUT / "START.json")
    offset = (datetime.fromisoformat(start["clock_anchor_utc"])
              - datetime.fromisoformat(start["utc"])).total_seconds()
    return start["clock_anchor_awake"] - offset


def checkpoint(name, **fields):
    used = awake() - origin()
    write(OUT / f"{name}.json", dict(utc=utc(), awake_seconds=round(used, 3),
                                    remaining_awake_seconds=round(12600 - used, 3), **fields))
    print(name, fields.get("status"), round(used, 3), flush=True)


def stage(number, seconds):
    name = f"STAGE{number}_START"
    previous = read(OUT / f"{name}.json")
    if previous:
        deadline = previous["deadline_awake"]
    else:
        began = origin() if number == 0 else awake()
        deadline = min(began + seconds, origin() + 12600 - 240)
        checkpoint(name, status="RUNNING", deadline_awake=deadline, free_bytes=free_disk())
    if awake() >= deadline:
        raise TimeoutError(f"Stage {number} reached its awake limit")
    return deadline


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, timeout=120)


def legal(row, letter, n, width):
    return (len(row) == n and sorted(row) == list(range(n))
            and sum(i != source for i, source in enumerate(row)) <= (width if letter else 0))


def replay(packet, key, width=6):
    import nj1606_common
    from lw1780_layout import check_packet

    def admits(row, letter, readers, law, n):
        return legal(row, letter, n, width)

    with patch.multiple(nj1606_common, check_packet=check_packet, legal=admits):
        result = nj1606_common.replay(packet, key, f"W{width}")
    return result


def derive(master, label):
    digest = sha256(f"WIDE6_1806/{master}/{label}".encode()).digest()[:16]
    return (1 << 128) | int.from_bytes(digest, "big")


def draw(book, master, width=6):
    from el1774_model import IDENTITY, proposal
    from lw1780_data import practice
    from nj1775_model import bank, practice_draw

    model = practice({"book": book})
    text, offsets = model.source(book, derive(master, "text"))
    discarded = []
    for attempt in range(64):
        sites = list(bank("no-adjacent", derive(master, f"{attempt}/bank")))
        key_seed = derive(master, f"{attempt}/key")
        stats, ciphertext = practice_draw(model, text, f"W{width}", sites, key_seed, audit=True)
        if stats["doubles"] == 0:
            break
        discarded.append(stats["doubles"])
    else:
        raise ValueError("64 whole-deck draws had adjacent repeated glyphs")
    rng = Random(key_seed)
    q = rng.sample(range(N), N)
    rows = [proposal(f"W{width}", x, rng) for x in range(A)]
    packet = dict(n=N, a=A, sites=sites, names=[], moves=[[0, IDENTITY]], lm="-",
                  source_model="-", ciphertext=ciphertext, crib=text)
    key = dict(q=q, T=rows, plaintext=text)
    check = replay(packet, key, width)
    return packet, key, dict(book=book["id"], offsets=offsets, master_seed=master,
                             discarded_doubles=discarded, width=width, stats=stats, replay=check)


def packet_path(tag):
    if tag in ("w6-en", "w6-fi", "w4-en"):
        return ARCHIVE_WORK / "inputs" / f"{tag}.packet.json"
    return WORK / "inputs" / f"{tag}.json"


def answer_path(tag):
    if tag in ("w6-en", "w6-fi"):
        return ARCHIVE_WORK / "evaluator" / f"{tag}.answer.json"
    return WORK / "evaluator" / f"{tag}.json"


def save_draw(tag, book):
    packet, key, details = draw(book, SEEDS[tag])
    write(packet_path(tag), packet)
    write(answer_path(tag), key)
    answer_path(tag).chmod(0o600)
    return dict(packet=pin(packet_path(tag)), evaluator=pin(answer_path(tag)), **details)


def audited_sources(selected, label, *, require_clear=True):
    import sn1801_sources as audit

    required = audit.REQUIRED | {
        "scripts/sn1801_sources.py",
        "results/sealw4na720_1801_20261126/PILOT_INPUTS.json",
        "results/sealw4na720_1801_20261126/PILOT_PROTOCOL.json",
        "results/sealw4na720_1801_20261126/PILOT_SOURCES.json",
    }
    base_allowed = audit.allowed

    def allowed(name):
        return name in required or base_allowed(name)

    with patch.multiple(audit, WORK=WORK, OUT=OUT, git=git, REQUIRED=required, allowed=allowed), \
            patch.object(audit.panel, "checkpoint", checkpoint):
        return audit.audit(selected, label, require_clear=require_clear)


def sources(tags, label):
    import sw1791_floor as fetcher

    choices = {str(row[0]): dict(id=row[0], title=row[1]) for books in BOOKS.values() for row in books}
    conflicts = audited_sources(choices, label + "_CANDIDATES", require_clear=False)
    dev = read(OUT / "DEV_INPUTS.json")
    used = {source["id"] for source in dev["sources"].values()} if dev else set()
    selected = {}
    for tag in tags:
        for book in BOOKS[tag.rsplit("-", 1)[-1]]:
            if conflicts[str(book[0])] or book[0] in used:
                continue
            try:
                with patch.object(fetcher, "WORK", WORK):
                    selected[tag] = fetcher.fetch_book(book)
            except OSError:
                continue
            break
        else:
            raise ValueError(f"No provenance-clear book available for {tag}")
    audited_sources(selected, label)
    return selected


def replay_inputs():
    """Recreate only the opened development inputs from the pinned book editions."""
    from urllib.request import urlopen

    history = read(OUT / "DEV_INPUTS.json")
    for tag, book in history["sources"].items():
        raw = ROOT / book["raw"]["path"]
        if not raw.exists():
            with urlopen(book["fetch_url"], timeout=25) as stream:
                contents = stream.read(book["raw"]["bytes"] + 1)
            assert len(contents) == book["raw"]["bytes"]
            assert sha256(contents).hexdigest() == book["raw"]["sha256"]
            raw.write_bytes(contents)
        packet, answer, details = draw(book, history["inputs"][tag]["master_seed"])
        for label, path, value in (("packet", packet_path(tag), packet),
                                   ("evaluator", answer_path(tag), answer)):
            if not path.exists():
                write(path, value)
                if label == "evaluator":
                    path.chmod(0o600)
            verify(history["inputs"][tag][label])
            assert read(path) == value
        assert details["stats"] == history["inputs"][tag]["stats"]
        print(tag, "exact input and key replay", flush=True)


def recursive_pins(value):
    if isinstance(value, dict):
        if {"path", "bytes", "sha256"} <= value.keys():
            yield verify(value)
        else:
            for nested in value.values():
                yield from recursive_pins(nested)
    elif isinstance(value, list):
        for nested in value:
            yield from recursive_pins(nested)


def preflight():
    from el1774_model import proposal

    stage(0, 1200)
    freeze = read(ARCHIVE / "FREEZE.json")
    direct = list(recursive_pins(freeze))
    inherited = []
    for name in ("baseline", "exact_settings", "start_schedule"):
        spec = freeze[name]
        top = read(ROOT / spec["path"])
        # These protocols contain explicit code and asset sections. A nested
        # data commitment is a separate experiment, outside this replay.
        for field in ("code", "inherited_code", "assets"):
            inherited.extend(recursive_pins(top.get(field, [])))

    dec = read(ARCHIVE / "DECISION_w4-en.json")
    key = read(ROOT / verify(dec["witness"])["path"])
    replayed = replay(read(packet_path("w4-en")), key, 4)
    rng = Random(18060000)
    for i in range(10000):
        letter = 1 + i % 26
        row = proposal("W6", letter, rng)
        too_wide = proposal("W7", letter, rng)
        assert legal(row, letter, N, 6)
        assert legal(too_wide, letter, N, 7) and not legal(too_wide, letter, N, 6)
    from nj1775_run import parse_body

    book = freeze["sources"]["en0"]
    raw = book["source"]
    _, body = parse_body((ROOT / raw["path"]).read_text(encoding="utf-8-sig"))
    book = dict(book, raw=raw, normalized_sha256=sha256(body.encode()).hexdigest())
    known = draw(book, SEEDS["smoke"])[2]
    ledger = ROOT / "notes/IDEAS.md"
    research_map = ROOT / "data/research-map.json"
    references = {
        str(path.relative_to(ROOT)): [
            line for line, value in enumerate(path.read_text().splitlines(), 1)
            if any(term in value.casefold() for term in ("w6", "width six", "width-six", "six-card"))
        ]
        for path in (ledger, research_map)
    }
    checkpoint("STAGE0", status="PASS", direct_pins=len(direct), inherited_pins=len(inherited),
               freeze=pin(ARCHIVE / "FREEZE.json"), archive_replay=replayed,
               accepted=10000, too_wide_rejected=10000, known_key=known,
               overlap=dict(hits=references, disposition="1758 proposal and older supplied-name support "
                            "controls overlap. Full-text cross-read trajectories with reset recovery "
                            "on non-adjacent W6 decks are a separate method."),
               free_bytes=free_disk())


if __name__ == "__main__":
    setup()
    if sys.argv[1:] == ["preflight"]:
        preflight()
    elif sys.argv[1:] == ["replay-inputs"]:
        replay_inputs()
    elif sys.argv[1:] == ["audit-development"]:
        audited_sources(read(OUT / "DEV_INPUTS.json")["sources"], "DEV_EXPANDED")
    elif sys.argv[1:] == ["development"]:
        stage(1, 3600)
        books = sources(("dev-en", "dev-fi"), "DEV")
        checkpoint("DEV_INPUTS", status="DRAWN", sources=books,
                   inputs={tag: save_draw(tag, book) for tag, book in books.items()})
