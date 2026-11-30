"""Paths, clocks and the equality-label bridge for synthetic Separator sheets."""

from random import Random

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/cribtriage_2127_20261130"
WORK = OUT / "generated"
SIZES = tuple(range(8, 17))
DEV = ("EN3", "FI1")
PREVIOUS = ROOT / "results/englishcrib_2122_20261130"
LANE1 = ROOT.with_name("NoitaEyePuzzle")
LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")
SEED = "ct2127/20261130/v1"


def setup():
    environment(WORK / "tmp")


def check(deadline):
    if awake() >= deadline:
        raise TimeoutError("Measured awake deadline reached")
    return free_disk()


def checkpoint(name, **row):
    start = read(OUT / "START.json")["awake_start"]
    value = dict(utc=utc(), awake_s=round(awake() - start, 3), **row)
    write(OUT / f"{name}.json", value)
    print(name, value.get("status"), value["awake_s"], flush=True)
    return value


def stage(name, seconds=None):
    start = read(OUT / "START.json")["awake_start"]
    now = awake()
    limit = start + 14400 - 180
    if name == "STAGE0":
        limit = min(limit, start + seconds)
    elif seconds is not None:
        limit = min(limit, now + seconds)
    checkpoint(name + "_START", status="RUNNING", deadline_awake=limit, free_bytes=check(limit))
    return limit


def pinned(spec, base=ROOT):
    return ROOT / verify(spec, base / spec["path"])["path"]


def canonical(opening, space=26):
    """Return engine labels and the full input-label to engine-label map."""
    order = dict.fromkeys(label for row in opening for label in row if label != space)
    assert all(0 <= label < space for label in order)
    order.update(dict.fromkeys(a for a in range(space) if a not in order))
    forward = dict(zip(order, range(space), strict=True)) | {space: space}
    return rename(opening, forward), forward


def rename(rows, mapping):
    return [[mapping[label] for label in row] for row in rows]


def rename_witness(witness, mapping):
    sites = [0] * len(witness["sites"])
    for old, new in mapping.items():
        sites[new] = witness["sites"][old]
    return dict(witness, sites=sites, plaintext=rename(witness["plaintext"], mapping))


def permutation(label, space=26):
    rng = Random(f"{SEED}/{label}/relabel")
    return dict(enumerate([*rng.sample(range(space), space), space]))


def packet(glyphs, opening):
    return dict(n=83, reader_count=27, ciphertext=glyphs, pattern=canonical(opening)[0])


def opened_dev():
    """Open only the two released synthetic pilot inputs and their certified outputs."""
    grade = read(PREVIOUS / "STAGE2.json")
    manifest = read(PREVIOUS / "PILOT_PACKETS.json")
    assert grade["evaluator_opened"]
    for label in DEV:
        row = grade["rows"][label]
        archived = read(pinned(row["output"]))
        case = read(pinned(manifest["packets"][row["tag"]]))
        raw = read(pinned(row["recovery"]))
        key = raw["key"]
        assert key["advance"] == 1 and key["sites"][-1] == 0 and row["exact_reencrypted_bodies"] == 9
        witness = dict(q=key["physical"], separator_row=key["row"], sites=key["sites"],
                       plaintext=raw["plaintext"])
        assert canonical(archived_crib(witness))[0] == case["pattern"]
        yield label, case, witness, row["true_size"], archived


def archived_crib(witness):
    return [row[:30] for row in witness["plaintext"]]
