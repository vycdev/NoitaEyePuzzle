"""Verify the step 1772 W4 panel without parsing its locked answers."""
from random import Random
from time import sleep

from ft1578_runtime import DISK_FLOOR, GIB, ROOT, awake, environment, free_disk, interruptible
from ft1578_runtime import pin, read, utc, verify, write
from se1731_panel import answer_hash, checked, confirm_pushed, git
import hw1772_runtime as inherited

OUT = ROOT / "results/sealw4840_1777_20261125"
WORK = ROOT / "generated/sealw4840_1777"
ARCHIVE = ROOT / "results/hiddenw4_1772_20261125"
PROTOCOL = ARCHIVE / "SEALED_PROTOCOL.json"
INPUTS = ARCHIVE / "SEALED_INPUTS.json"
FREEZE = "c7f132184cb14e7bf8457b57d03aef54d8dcb999"
DRAW = "89f484f9822d7b147b87af3da578ebe32ffcf6f6"
RESERVE = 300


def remaining():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def checkpoint(name, **fields):
    left = remaining()
    row = dict(utc=utc(), awake_seconds=round(14400 - left, 3),
               remaining_awake_seconds=round(left, 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["awake_seconds"], flush=True)
    return row


def begin(name):
    if remaining() <= 0:
        raise TimeoutError("The four-hour awake limit has elapsed")
    return checkpoint(name + "_START", status="RUNNING", free_bytes=free_disk())


def setup():
    inherited.configure()
    environment(WORK / "tmp")
    interruptible()
    inherited.frozen.SOLVER = WORK / "logs"
    inherited.remaining = remaining


def same_as_commit(path, commit):
    relative = path.relative_to(ROOT)
    assert git("show", f"{commit}:{relative}").stdout == path.read_bytes(), relative
    return pin(path)


def packet_paths(entry):
    return tuple(checked(entry[name]) for name in ("packet", "proposal_packet", "root"))


def good_worker(timing):
    if not timing["footprint_confirmed"] or timing["status"] == "ERROR":
        raise RuntimeError(f"Worker error: {timing['log']['path']}")
    assert timing["reaped"] and timing["free_bytes_before"] >= DISK_FLOOR
    assert timing["peak_sampled_threads"] <= 1, timing


def round_trip(cuts):
    from ch1704_inputs import audit_domains
    from ds1484_packets import encrypt
    from nj1606_common import LENGTHS, mask
    from w83_1758_common import A, N, READERS, generator, replay
    from wt1694_solver import stock

    seeds = dict(key=1777000083, text=1777000840)
    key = generator(READERS)(seeds["key"], 4)
    rng = Random(seeds["text"])
    text = [[rng.randrange(A) for _ in range(size)] for size in LENGTHS]
    key["plaintext"] = text
    packet = mask(dict(n=N, a=A, sites=READERS, names=[], moves=[[0, key["T"][0]]], lm="-", source_model="-",
                       ciphertext=encrypt(text, key["q"], key["T"], READERS), crib=text), cuts)
    physical = replay(packet, key, 4)
    path, domains = (WORK / f"known-w4.{suffix}.json" for suffix in ("packet", "root"))
    write(path, packet)
    child = inherited.Worker("known-w4-root", "root", 100, ("B", path, domains))
    try:
        while (timing := child.poll()) is None:
            sleep(.5)
    finally:
        if child.child.returncode is None:
            child.poll(True)
    good_worker(timing)
    assert timing["status"] == "FINISHED", timing
    root = read(domains)
    assert root["root_complete"] and root["root_consistent"], root["status"]
    return dict(seeds=seeds, replay=physical, root_audit=audit_domains(stock.load_case(path), root, key),
                packet=pin(path), root=pin(domains), timing=timing)


def integrity():
    from nj1606_common import check_packet
    from s83_1739_work import proposal_signature

    begin("STAGE0")
    git("fetch", "origin", "main")
    assert confirm_pushed(PROTOCOL) == FREEZE and confirm_pushed(INPUTS) == DRAW
    protocol = read(PROTOCOL)
    intake = read(INPUTS)
    assert intake["protocol_commit"] == FREEZE
    assert intake["status"] == "LOCKED" and protocol["status"] == "FROZEN_BEFORE_DRAW"
    assert intake["solver_runs"] == intake["evaluator_answer_reopens"] == 0
    assert protocol["cards"] == 83 and protocol["width"] == 4 and protocol["workers"] == 2
    assert sum(protocol["cuts"]) == 840 and tuple(protocol["cuts"]) == inherited.CUTS
    assert tuple(protocol["start_order"]) == inherited.STARTS
    assert tuple(map(tuple, protocol["phases"])) == inherited.frozen.PHASE_CAPS
    assert protocol["reader_cpu"] == inherited.frozen.READ_CPU and protocol["no_pre_read_stop"]
    assert intake["order"] == protocol["order"] and set(intake["inputs"]) == set(protocol["order"])
    assert set(intake["evaluator_commitments"]) == set(protocol["order"]) - set(intake["shuffle_construction"])
    parent = read(checked(protocol["inherited"]))
    assert parent["footprint_bytes"] == 5 * GIB and parent["ranked_footprint_bytes"] == 9 * GIB // 2
    assert parent["min_free_bytes"] == DISK_FLOOR
    prior_pins = ARCHIVE / "PINS.json"
    same_as_commit(prior_pins, FREEZE)
    specs = protocol["code"] + read(prior_pins)["code"] + [parent["v4w"], parent["w4"]]
    code = {spec["path"]: verify(spec) for spec in specs}
    assets = {name: verify(spec) for name, spec in protocol["assets"].items()}

    for tag, entry in intake["inputs"].items():
        raw, prefix, root = packet_paths(entry)
        packet = read(raw)
        check_packet(packet, protocol["cards"])
        assert [sum(x is not None for x in line) for line in packet["crib"]] == protocol["cuts"], tag
        assert read(root)["root_complete"] and read(root)["root_consistent"], tag
        expected = packet | {"ciphertext": [
            [glyph if letter is not None else 0 for glyph, letter in zip(cipher, crib, strict=True)]
            for cipher, crib in zip(packet["ciphertext"], packet["crib"], strict=True)]}
        assert read(prefix) == expected, tag
        assert proposal_signature((prefix, root)) == entry["proposal_signature"], tag
    pairs = {tag: tag.removesuffix("-shuffle") for tag in intake["shuffle_construction"]}
    for tag, plant in pairs.items():
        assert intake["inputs"][tag]["proposal_signature"] == intake["inputs"][plant]["proposal_signature"]
        assert intake["inputs"][tag]["packet"]["sha256"] != intake["inputs"][plant]["packet"]["sha256"]

    locks = {tag: answer_hash(spec) for tag, spec in
             (intake["evaluator_commitments"] | {"draw_seeds": intake["private_seed_commitment"]}).items()}
    fresh = round_trip(protocol["cuts"])
    checkpoint("STAGE0", status="PASS", protocol=same_as_commit(PROTOCOL, FREEZE), protocol_commit=FREEZE,
               intake=same_as_commit(INPUTS, DRAW), intake_commit=DRAW, fresh=fresh,
               verified_code_and_settings=code, assets=assets, checked_packet_triples=6,
               hash_only_locked_files=locks, answers_parsed=0, proposal_reuse=pairs)


if __name__ == "__main__":
    setup()
    try:
        integrity()
    except Exception as error:
        checkpoint("STAGE0", status="FAIL", reason=repr(error))
        raise
