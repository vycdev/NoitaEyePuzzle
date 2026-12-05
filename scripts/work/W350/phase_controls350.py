"""Matched controls preserving exactly the marginals consumed by W350."""

from collections import defaultdict
from time import perf_counter

from design350 import BULK, RESULTS, PHASES, PREFIX, EulerSampler
from design350 import non_double, read, seeded, sha, store, ticket

NAMESPACE = "W350|phase-controls"


def phase_shuffle(panel, stream):
    indices = defaultdict(list)
    for cell in range(PREFIX, len(panel) - 1):
        indices[(cell - 1) % PHASES].append(cell)
    for attempt in range(1, 257):
        twin = panel.copy()
        for positions in indices.values():
            glyphs = [panel[cell] for cell in positions]
            stream.shuffle(glyphs)
            for position, glyph in zip(positions, glyphs):
                twin[position] = glyph
        if non_double(twin):
            return twin, attempt
    return panel, None


def lifted_euler(panel, stream):
    lifted = [((cell - 1) % PHASES, panel[cell]) for cell in range(PREFIX - 1, len(panel))]
    sampler = EulerSampler(lifted)
    for attempt in range(1, 33):
        trail = sampler.draw(stream)
        assert [node[0] for node in trail] == [node[0] for node in lifted]
        if trail != lifted:
            return panel[:PREFIX - 1] + [glyph for _, glyph in trail], attempt
    return panel, 32


def generate():
    start = perf_counter()
    primary = BULK / "primary_packets.json"
    seal = read(RESULTS / "primary_seal.json")
    assert sha(primary) == seal["packets_sha256"]
    assert sha(RESULTS / "primary_scores.json") == seal["scores_sha256"]
    packets = {packet["id"]: packet for packet in read(primary)}
    answers = read(BULK / "primary_answers.json")
    output, cases = [], []
    for source in answers["cases"]:
        assert source["status"] == "complete"
        language, index = source["language"], source["index"]
        primary_id = source["tickets"]["plant"]
        original = packets[primary_id]
        for arm, method in (("phase", phase_shuffle), ("lifted", lifted_euler)):
            panels, attempts = [], []
            for body, panel in enumerate(original["panels"]):
                try:
                    twin, attempt = method(panel, seeded(NAMESPACE, language, index, arm, body))
                except RuntimeError:
                    twin, attempt = panel, None
                panels.append(twin)
                attempts.append(attempt)
            token = ticket(NAMESPACE, language, index, arm)
            output.append({"id": token, "panels": panels, "matchings": original["matchings"]})
            cases.append({"id": token, "primary_id": primary_id, "language": language,
                          "index": index, "arm": arm, "body_attempts": attempts})
    seeded(NAMESPACE, "tickets").shuffle(output)
    store(BULK / "phase_packets.json", output)
    store(BULK / "phase_answers.json", cases)
    store(BULK / "phase_generation.json", {
        "public_sha256": sha(BULK / "phase_packets.json"),
        "manifest_sha256": sha(BULK / "phase_answers.json"),
        "generation_seconds": perf_counter() - start,
    })
    print(f"Wrote {len(output)} phase-preserving tickets in {perf_counter() - start:.3f}s")


if __name__ == "__main__":
    generate()
