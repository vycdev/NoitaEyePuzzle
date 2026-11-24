"""Select from the frozen candidate schedule and adapt its winner to P8F+J."""

import shutil

from ss1686_moves import frequency, load_ranks, prefix_hits
from mp1711_runtime import ASSETS, NATIVE, ROOT, at, awake, child, copy, external, pin, read, success, write
from mp1711_stock import proposal

MS = ROOT / "results/multistart43_1705_20261123"
SCHEDULE = MS / "FREEZE.json"
MULTI_CAP = 600
START_CAP = 210


def build(end):
    archive = ROOT.with_name("NoitaEyePuzzle") / "generated/hiddenengine43_1699/assets/rank.dylib"
    expected = read(SCHEDULE)["native"]["rank.dylib"]
    if not archive.is_file():
        raise FileNotFoundError(f"The frozen native rank library is missing from {archive}")
    rank = copy(archive, ASSETS / "rank.dylib", expected)
    timing = external(("clang++", "-O3", "-std=c++20", "-ffp-contract=off", "-dynamiclib",
                       ROOT / "scripts/mp1711_sinkhorn.cpp", "-o", ASSETS / "mp1711_sinkhorn.dylib"),
                      "mp1711_sinkhorn-build", min(60, end - awake()))
    success(timing)
    normalization = ASSETS / "mp1711_normalization.json"
    comparison = child("mp1711_worker.py", ("check", normalization), "mp1711_normalization",
                       min(60, end - awake()))
    success(comparison)
    return dict(rank=rank, normalization=read(normalization), timing=[timing, comparison],
                compiled=pin(ASSETS / "mp1711_sinkhorn.dylib"))


def multistart(packet, root, directory, end, budget=MULTI_CAP):
    started = awake()
    end = min(end, started + budget)
    data = read(packet)
    scores = []
    for index, spec in enumerate(read(SCHEDULE)["starts"]):
        cap = min(START_CAP, end - awake())
        if cap < 3:
            scores.append(dict(index=index, method=spec["method"], status="NOT_RUN_HARD_LIMIT"))
            continue
        output = directory / f"mp1711_start{index:02d}.json"
        timing = child("mp1711_worker.py", ("start", packet, root, SCHEDULE, output, index),
                       f"mp1711_start{index:02d}", cap, directory)
        row = dict(index=index, method=spec["method"], status="INCOMPLETE", timing=timing)
        if timing["returncode"] == 0 and timing["watchdog"] is None:
            candidate = read(output)
            hits = prefix_hits(data, candidate)
            assert hits == candidate["prefix_hits"]
            row.update(status="COMPLETE", hits=hits, loss=candidate["stats"]["best_surrogate_loss"],
                       iterations=candidate["stats"]["iterations"], candidate=pin(output))
        elif timing["watchdog"] != "time":
            success(timing)
        scores.append(row)
    complete = [row for row in scores if row["status"] == "COMPLETE"]
    best = min(complete, key=lambda row: (-row["hits"], row["loss"], row["index"]), default=None)
    return dict(scores=scores, selected=best, n_complete=len(complete), budget=budget,
                awake_seconds=awake() - started)


def compare43(directory, end):
    base = ROOT.with_name("NoitaEyePuzzle")
    config = read(SCHEDULE)
    selection = read(MS / "STAGE2.json")["selections"]["EN-76681"]
    for field in ("packet", "root"):
        spec = config["inputs"]["EN-76681"][field]
        original = base / spec["path"]
        local = directory / f"mp1711_check43.{field}.json"
        copy(original, local, spec)
    prior = base / "generated/multistart43_1705/starts/EN-76681"
    saved = [read(prior / f"{i:02d}.json")["prefix_hits"] for i in range(16)]
    expected = [row["hits"] for row in selection["scores"]]
    assert saved == expected
    diff = multistart(directory / "mp1711_check43.packet.json",
                      directory / "mp1711_check43.root.json", directory, end, 1600)
    counts = [row.get("hits") for row in diff["scores"]]
    assert counts == expected, (counts, expected)
    assert diff["selected"]["index"] == selection["selected_start"]
    return dict(expected=expected, actual=counts, selected_start=selection["selected_start"], latest=diff)


def adapt(packet, winner, directory, end):
    import numpy as np

    candidate_path = at(winner["candidate"])
    candidate = read(candidate_path)
    data = read(packet)
    n, a = data["n"], data["a"]
    soft = directory / "soft.txt"
    with np.load(candidate_path.with_suffix(".npz"), allow_pickle=False) as arrays:
        # The native row scorer skips the name matrix. Write the selected hard
        # name matrix with the winning soft move tables in its original format.
        names = np.eye(n)[np.argsort(candidate["q"])]
        values = [n, a, *data["sites"], *names.ravel(), *arrays["moves"].ravel()]
    soft.write_text(" ".join(map(str, values)) + "\n")
    ranks_path = directory / "mp1711_rank8.txt"
    timing = external((NATIVE, "--rank", soft, ranks_path), "mp1711_rank8",
                      min(25, end - awake()), directory)
    success(timing)
    ranks = load_ranks(ranks_path)
    assert all([entry["row"] for entry in row["top"]] == ranking[:len(row["top"])]
               for row, ranking in zip(ranks, candidate["rankings"], strict=True))
    output = directory / "mp1711_proposal.json"
    write(output, {field: candidate[field] for field in ("q", "T", "stats", "prefix_hits")}
          | dict(ranks=ranks, frequent=frequency(data)[0]))
    return dict(proposal=pin(output), prefix_hits=candidate["prefix_hits"], timing=timing)


def choose(packet, root, directory, end, retained_stock=None):
    directory.mkdir()
    multi = multistart(packet, root, directory, end - 25)
    winner = multi["selected"]
    supplied = sum(sum(x is not None for x in body) for body in read(packet)["crib"])
    # A perfect replay cannot lose to the stock proposal.
    if retained_stock is None and (winner is None or winner["hits"] < supplied):
        stock_dir = directory / "stock"
        stock_dir.mkdir()
        retained_stock = proposal(packet, stock_dir, end)
    before = retained_stock["prefix_hits"] if retained_stock else None
    if winner is not None and (before is None or winner["hits"] >= before):
        selected = adapt(packet, winner, directory, end)
        return dict(method="M", proposal=selected, multi=multi, stock=retained_stock)
    if winner is None:
        return dict(method=None, status="PROPOSAL_INCOMPLETE", multi=multi, stock=retained_stock)
    # The only fallback is a strictly better stock replay count.
    stock_path = at(retained_stock["proposal"])
    shutil.copy2(stock_path.parent / "soft.txt", directory / "soft.txt")
    return dict(method="stock", proposal=retained_stock, multi=multi, stock=retained_stock)
