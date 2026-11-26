"""Reset-anchored W6 practice experiment and checkpointing."""

from collections import Counter
from datetime import datetime
from random import Random
import sys

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from wd1806_data import ARCHIVE, DEVELOPMENT, OUT as WIDE, replay

WORK = ROOT / "generated/resetanchor_1818"
OUT = ROOT / "results/resetanchor_1818_20261126"
SUPPORT = ROOT / "results/support6_1809_20261126"
NULL = "w6-en-shuffle"
STAGE_SECONDS = (1200, 4800, 4200, 3000)
HARD_SECONDS = 14400
WIDTH = 6


def setup():
    environment(WORK / "tmp")
    for name in ("inputs", "decisions", "logs"):
        (WORK / name).mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)


def checkpoint(name, **fields):
    start = read(OUT / "START.json")
    used = awake() - start["start_awake"]
    write(OUT / (name + ".json"), dict(utc=utc(), awake_seconds=round(used, 3),
          remaining_awake_seconds=round(HARD_SECONDS - used, 3), **fields))
    print(name, fields.get("status"), round(used, 3), flush=True)


def stage(number):
    file = OUT / f"STAGE{number}_START.json"
    if not file.exists():
        start = read(OUT / "START.json")["start_awake"]
        deadline = min(start + HARD_SECONDS - 240,
                       (start if number == 0 else awake()) + STAGE_SECONDS[number])
        checkpoint(file.stem, status="RUNNING", deadline_awake=deadline, free_bytes=free_disk())
    deadline = read(file)["deadline_awake"]
    if awake() >= deadline:
        raise TimeoutError(f"Stage {number} awake limit reached")
    return deadline


def fresh(packet, seed, *, exact_six=False):
    """Keep the public practice framing and draw an independent W6 key."""
    from fm1577_common import encrypt

    rng = Random(seed)
    n = packet["n"]
    q = rng.sample(range(n), n)
    rows = [list(range(n))]
    for _ in range(1, packet["a"]):
        size = WIDTH if exact_six else rng.choice((0, 2, 3, 4, 5, 6, 6, 6))
        support = rng.sample(range(n), size)
        sources = support.copy()
        while size:
            rng.shuffle(sources)
            if all(a != b for a, b in zip(support, sources, strict=True)):
                break
        row = list(range(n))
        for target, source in zip(support, sources, strict=True):
            row[target] = source
        rows.append(row)
    text = packet["crib"]
    return dict(packet, ciphertext=encrypt(text, q, rows, packet["sites"])), dict(q=q, T=rows, plaintext=text)


def preflight(start_utc):
    setup()
    if not (OUT / "START.json").exists():
        anchor = utc()
        elapsed = (datetime.fromisoformat(anchor) - datetime.fromisoformat(start_utc)).total_seconds()
        write(OUT / "START.json", dict(utc=start_utc, clock_anchor_utc=anchor, start_awake=awake()-elapsed,
              hard_awake_seconds=HARD_SECONDS, workers=2, step=1818, lane=1))
    deadline = stage(0)
    queries = ("reset-anchored trajector", "trajectory vot", "advance deviation", "untouched trajector",
               "voted reset names", "1806-W6-RESET", "1809-SUPPORT", "1614-proof", "return-path")
    hits = {}
    for relative in ("notes/IDEAS.md", "data/research-map.json"):
        lines = (ROOT / relative).read_text().splitlines()
        hits[relative] = {term: [i for i, line in enumerate(lines, 1) if term in line.lower()]
                          for term in (q.lower() for q in queries)}
    prior = read(SUPPORT / "SUPPORT_PROTOCOL.json")
    dev = read(WIDE / "DEV_INPUTS.json")["inputs"]
    records = {}
    for name in DEVELOPMENT:
        if name.startswith("w6-"):
            historical = read(ARCHIVE / f"INPUT_{name}.json")
            spec, answer = historical["packet"], historical["evaluator_commitment"]
        else:
            spec, answer = dev[name]["packet"], dev[name]["evaluator"]
        packet = read(ROOT / verify(spec)["path"])
        clean = read(ROOT / verify(prior["inputs"][name])["path"])
        key = read(ROOT / verify(answer)["path"])
        assert all(clean[field] == packet[field]
                   for field in ("n", "a", "sites", "crib", "ciphertext"))
        records[name] = dict(packet=spec, answer=answer, support_packet=prior["inputs"][name],
                             replay=replay(packet, key, WIDTH))
        # The solver sees only the support-study packet and its starting deck.
        write(WORK / "inputs" / (name + ".json"), dict(clean, reset=key["q"],
              moves=packet["moves"], names=[]))
    null_spec = verify(prior["inputs"][NULL])
    null = read(ROOT / null_spec["path"])
    base = read(WORK / "inputs/w6-en.json")
    assert all(null[k] == base[k] for k in ("n", "a", "sites", "ciphertext"))
    assert all(x[0] == y[0] and Counter(x) == Counter(y)
               for x, y in zip(base["crib"], null["crib"], strict=True))
    changed = sum(a != b for x, y in zip(base["crib"], null["crib"], strict=True)
                  for a, b in zip(x, y, strict=True))
    assert changed == prior["shuffle"]["changed"] == 932
    write(WORK / "inputs" / (NULL + ".json"),
          dict(null, reset=base["reset"], moves=base["moves"], names=[]))
    fresh_packet, fresh_key = fresh(base, 18180001, exact_six=True)
    assert awake() < deadline
    checkpoint("STAGE0", status="PASS", overlap=dict(hits=hits, exact_repeat=False,
        prior="1806 used bounded reset clauses in a prefix row solver and held-other-row oracles. "
              "1809 shared reset paths without names. 1598 used return cuts and 1614 bounded "
              "touch counts. No all-window named-reset support menu or voted-name release was found."),
        archived=records, shuffle=dict(packet=null_spec, changed=changed,
        prior_status=read(SUPPORT / "STAGE1_FINAL.json")["cases"][NULL]["status"]),
        fresh=dict(seed=18180001, replay=replay(fresh_packet, fresh_key, WIDTH)), free_bytes=free_disk())


if __name__ == "__main__":
    command, *args = sys.argv[1:]
    if command == "preflight":
        preflight(*args)
    else:
        from ra1818_panel import main

        main(command, *args)
