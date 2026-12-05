"""Write opaque primary packets and a separate evaluator manifest."""

from collections import defaultdict
from time import perf_counter

from design350 import BULK, PACKETS, PROPOSALS, RANDOM_PAIRS, Rune, canonical
from design350 import english_runes, euler_twin, finnish_runes, pairing, proposal
from design350 import seeded, sha, store, ticket

NAMESPACE = "W350|primary"


def make_primary():
    begin = perf_counter()
    cases, packets = [], []
    for language, loader in (("EN", english_runes), ("FI", finnish_runes)):
        runes = [Rune(source) for source in loader()]
        occupied = defaultdict(list)
        for index in range(PACKETS):
            attempts = []
            case = {"language": language, "index": index, "attempts": attempts}
            cases.append(case)
            for attempt in range(1, PROPOSALS + 1):
                outcome, plant = proposal(NAMESPACE, language, index, attempt, runes, occupied)
                attempts.append(outcome)
                if plant is not None:
                    break
            if plant is None:
                case["status"] = "proposal_cap"
                continue

            for rune, start, end, _, _ in plant["windows"]:
                occupied[rune].append((start, end))
            panels = plant.pop("panels")
            case.update(plant)
            try:
                twin = euler_twin(panels, NAMESPACE, language, index)
            except RuntimeError as error:
                case["status"] = "euler_cap"
                case["euler_error"] = str(error)
                continue
            if twin == panels:
                case["status"] = "euler_identity"
                continue

            case["status"] = "complete"
            nulls = [canonical(pairing(seeded(NAMESPACE, language, index, "random-pair", n)))
                     for n in range(RANDOM_PAIRS)]
            arms = {arm: ticket(NAMESPACE, language, index, arm) for arm in ("plant", "euler")}
            case["tickets"] = arms
            for arm, body_set in (("plant", panels), ("euler", twin)):
                packets.append({
                    "id": arms[arm], "panels": body_set, "matchings": [plant["pairing"], *nulls],
                })

    seeded(NAMESPACE, "tickets").shuffle(packets)
    assert len({packet["id"] for packet in packets}) == len(packets)
    store(BULK / "primary_packets.json", packets)
    store(BULK / "primary_answers.json", {"namespace": NAMESPACE, "cases": cases})
    store(BULK / "primary_generation.json", {
        "public_sha256": sha(BULK / "primary_packets.json"),
        "answer_sha256": sha(BULK / "primary_answers.json"),
        "generation_seconds": perf_counter() - begin,
    })
    print(f"Wrote {len(packets)} opaque tickets in {perf_counter() - begin:.3f}s")


if __name__ == "__main__":
    make_primary()
