"""Pin the opened W6 practice inputs and check overlap with earlier work."""


from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, verify, write

WORK = ROOT / "generated/prefix6_1855"
OUT = ROOT / "results/prefix6_1855_20261126"
PREVIOUS = ROOT / "results/peel6_1851_20261126"
TAGS = ("w6-en", "w6-fi", "dev-en", "dev-fi")
SHUFFLES = ("w6-en-shuffle", "w6-fi-shuffle")
LIMIT = 5 * (1 << 30)


def clock():
    start = read(OUT / "pf1855_start.json")
    elapsed = awake() - start["start_awake"]
    return dict(utc=utc(), awake_seconds=round(elapsed, 3),
                remaining_awake_seconds=round(start["hard_awake_seconds"] - elapsed, 3))


def checkpoint(name, **data):
    write(OUT / f"pf1855_{name}.json", clock() | data)


def begin(name):
    now = clock()
    if now["remaining_awake_seconds"] <= 180:
        raise TimeoutError("Reached the 180-second closeout reserve.")
    checkpoint(f"{name}_start", free_bytes=free_disk())


def pinned_json(spec):
    verify(spec)
    return read(ROOT / spec["path"])


def preflight():
    from p61851_solver import order_of
    from wd1806_data import replay

    begin("stage0")
    old = read(PREVIOUS / "STAGE0.json")
    stage2 = read(PREVIOUS / "STAGE2.json")
    protocol = read(PREVIOUS / "PROTOCOL.json")
    frozen_requests = {x["path"]: x for x in protocol["input_requests"]}
    cases = {}
    for tag, stall in zip(TAGS, (4, 20, 4, 8), strict=True):
        case = old["cases"][tag]
        packet, key = (pinned_json(case[field]) for field in ("packet", "key"))
        result = replay(packet, key)
        assert result == case["replay"]
        for spec in case["archive_requests"].values():
            assert frozen_requests[spec["path"]] == spec
            archive = pinned_json(spec)
            held = set(archive["unknown"])
            assert archive["q"] == key["q"]
            if "ladder-all-" in spec["path"]:
                assert held == {x for body in packet["crib"] for x in body[:-1] if x}
                rows = [list(range(packet["n"]))] * packet["a"]
            else:
                rows = key["T"]
            assert archive["packet"] == dict(packet, moves=[[x, row] for x, row in enumerate(rows)
                                                             if x not in held])
        eight = pinned_json(case["archive_requests"]["8"])
        before = next(trial for trial in stage2["trials"] if trial["tag"] == tag)
        order = order_of(eight["packet"]["crib"], eight["unknown"])
        assert order == before["order"] and stall == order[0] == before["stall_row"]
        assert before["max_settled"] == before["branches"][str(stall)]["candidates"] == 0
        cases[tag] = {field: case[field] for field in ("packet", "key", "archive_requests")} | {
            "replay": result, "1851_stall_row": stall}
    shuffles = {}
    for tag in SHUFFLES:
        case = old["shuffles"][tag]
        packet = pinned_json(case["packet"])
        assert pinned_json(case["rebuilt"]) == packet
        spec = case["archive_request"]
        assert frozen_requests[spec["path"]] == spec
        archive = pinned_json(spec)
        assert archive["packet"] == dict(packet, moves=archive["packet"]["moves"])
        source = cases[tag.removesuffix("-shuffle")]
        assert archive["q"] == pinned_json(source["key"])["q"]
        assert set(archive["unknown"]) == {x for body in packet["crib"] for x in body[:-1] if x}
        shuffles[tag] = {"packet": case["packet"], "all": spec}
    eight_trial = next(trial for trial in stage2["trials"] if trial["tag"] == SHUFFLES[0])
    spec = eight_trial["request"]
    archive = pinned_json(spec)
    matched = pinned_json(cases["w6-en"]["archive_requests"]["8"])
    assert archive["unknown"] == matched["unknown"] and archive["q"] == matched["q"]
    assert archive["packet"] == dict(pinned_json(shuffles[SHUFFLES[0]]["packet"]),
                                     moves=matched["packet"]["moves"])
    shuffles[SHUFFLES[0]]["8"] = spec

    overlap = {
        "1806": ("WIDE6_20261126.md", "Whole-message single-row projection and chronological all-row SAT."),
        "1809": ("SUPPORT6_20261126.md", "Support and return constraints with rows coupled."),
        "1818": ("RESETANCHOR_20261126.md", "Reset-anchored global and local support projections."),
        "1828": ("LADDER6_20261126.md", "Whole-message path constraints and smallest-menu order."),
        "1841": ("PREFIXGROW_20261126.md", "Duplicate of step 1345 name-and-domain carry for a narrower law."),
        "1851": ("PEEL6_20261126.md", "First-use order with global path constraints before candidate choice."),
    }
    checkpoint("stage0", status="PASS", cases=cases, shuffles=shuffles, planted_messages=36,
               duplicate=False, overlap={step: dict(note=pin(ROOT / "notes" / name), distinction=description)
                                         for step, (name, description) in overlap.items()},
               frozen_w4=dict(commit="5abe84da8", distinction="Width-four reader grows replay-checked message prefixes."),
               references=[pin(path) for path in (PREVIOUS / "PROTOCOL.json", PREVIOUS / "STAGE2.json",
                                                  ROOT / "notes/IDEAS.md", ROOT / "data/research-map.json")])


if __name__ == "__main__":
    preflight()
