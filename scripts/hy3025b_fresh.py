"""Generate and seal fresh puzzle packets using the frozen step 1509 sampler."""
from pathlib import Path
import secrets

from ds1484_packets import replay
from hy1497_io import pin, read, verify, write
from hy1497_run import published
import hy3025_fresh as sampler
import hy3025_run as launcher

from hy3025b_panel import grade_panel, publish_files, solve_panel
from hy3025b_run import OUT, PRIOR, WORK, inputs, original_freeze, setup


def flat_witness(record):
    return dict(record["key"], plaintext=record["plaintext"])


def configure():
    sampler.WORK, sampler.OUT = WORK, OUT
    sampler.PLAN = OUT / "FRESH_PLAN.json"
    sampler.PACKETS = OUT / "FRESH_PACKETS.json"
    sampler.SEEDS = WORK / "answers" / "fresh_seeds.json"
    sampler.SOLVER = (WORK / "fresh_solver").resolve()
    # The frozen sampler commits nested keys. The physical checker accepts flat keys.
    sampler.replay = lambda packet, record: replay(packet, flat_witness(record))


def run():
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    published(OUT / "DEV_DECISIONS.json")
    configure()
    spec = original_freeze()
    data = inputs()
    arms = read(OUT / "STAGE0.json")["admitted_arms"]
    entry = launcher.remaining()
    if not sampler.PLAN.exists():
        launcher.at_stage("FRESH", arms=arms, entry_remaining_seconds=entry, rule=spec["rule"],
                          frozen_protocol=pin(PRIOR / "FREEZE.json"), stage1=pin(OUT / "STAGE1.json"))
        model = read(sampler.SOURCE)
        for source in model["source_model_pins"]:
            verify(source)
        books, audit = sampler.reserve(data["assets"])
        seeds = {tag: dict(source=secrets.randbits(80), key=secrets.randbits(80)) for tag in sampler.PLANTS}
        seeds[sampler.SHUFFLE] = secrets.randbits(80)
        assert not sampler.SEEDS.exists()
        write(sampler.SEEDS, seeds)
        sampler.SEEDS.chmod(0o600)
        framing = dict(model["framing"], cards=spec["cards"], readers=spec["readers"], known_fraction="2/5",
                       known_prefixes=spec["prefixes"], known_characters=spec["known"])
        launcher.checkpoint("FRESH_PLAN", status="FROZEN_BEFORE_GENERATION", books=books, source_audit=audit,
                            seed_sha256=sampler.commitment(seeds), generator=pin(sampler.SOURCE), framing=framing,
                            order=sampler.ORDER)
        publish_files([Path("scripts/hy3025b_fresh.py"), OUT / "STAGE1.json", OUT / "FRESH_START.json"],
                      "Freeze fresh 30-card Noita puzzle sources and seeds", "FRESH_PLAN.json")
        del seeds
    else:
        published(sampler.PLAN)
    plan = read(sampler.PLAN)
    if not sampler.PACKETS.exists():
        packets, keys, _, attempts = sampler.generate(plan)
        launcher.checkpoint("FRESH_PACKETS", status="SEALED",
                            packets=packets, plan=pin(sampler.PLAN),
                            packet_sha256={tag: sampler.commitment(packet) for tag, packet in packets.items()},
                            answer_sha256={tag: sampler.commitment(key) for tag, key in keys.items()},
                            shuffle_attempts=attempts)
        del packets, keys
        publish_files([], "Seal fresh 30-card Noita puzzle packets", "FRESH_PACKETS.json")
    else:
        published(sampler.PACKETS)
    sealed = read(sampler.PACKETS)
    if launcher.remaining() < spec["fresh_entry_seconds"] or tuple(arms) != tuple(spec["primary"]):
        reason = ("Fewer than 120 awake minutes remain" if launcher.remaining() < spec["fresh_entry_seconds"]
                  else "Only one arm cleared the measured memory pilot")
        (OUT / "FRESH_HANDOFF.md").write_text(
            "# Fresh 30-card puzzle handoff\n\n"
            f"{reason} after sealing the four plants and one matched shuffle. "
            "Use the frozen H59 and H14 pair at 1,200 awake seconds and 400 texts apiece. "
            "Keep evaluator seeds in the ignored answer folder and publish output and C1 decision hashes "
            "before evaluator reveal. A single-arm development run does not validate the pair's memory use.\n")
        return launcher.checkpoint("STAGE2", status="SEALED_HANDOFF", reason=reason,
                                   solver_children=0, entry_remaining_seconds=entry)

    # The exporter copies the original frozen engine and tables into an answer-free folder.
    sampler.read = lambda path: read(PRIOR / "FREEZE.json") if path == OUT / "FREEZE.json" else read(path)
    entries = sampler.export(sealed, data)
    seals = solve_panel("fresh", entries, sampler.ORDER, arms, spec["search_seconds"], sampler.SOLVER)

    def reveal():
        packets, keys, offsets, attempts = sampler.generate(plan)
        assert packets == sealed["packets"] and attempts == sealed["shuffle_attempts"]
        assert {tag: sampler.commitment(key) for tag, key in keys.items()} == sealed["answer_sha256"]
        launcher.checkpoint("FRESH_REVEAL", status="PASS", offsets=offsets, seeds=read(sampler.SEEDS))
        return {tag: flat_witness(record) for tag, record in keys.items()}

    return launcher.checkpoint("STAGE2", **grade_panel("fresh", entries, seals, sampler.PLANTS, sampler.SHUFFLE,
                                                       reveal=reveal))


if __name__ == "__main__":
    setup()
    run()
