"""Explain the sealed panel's C1 decision margins without rescoring any search."""
from collections import Counter
from hashlib import sha256
from pathlib import Path

from lb1394_common import parse_packet
from st1465_packets import replay
from st1465_run import sealed_plan
from st1465_runtime import OUT, checkpoint, lines, load, native_path, verify


def panel_packet(item):
    raw = parse_packet(Path(verify(item["input"])["path"]))
    return dict(n=29, a=27, readers=[29 * x // 27 for x in range(27)],
                language=raw["language"], ciphertext=list(map(list, raw["ciphertext"])),
                crib=[[None if value == -1 else value for value in row] for row in raw["crib"]])


def diagnose():
    seal, plan, rule = sealed_plan()
    panel = load(OUT / "STAGE3.json")
    picked_before_reveal = load(OUT / "PANEL_C1_SEAL.json")
    raw_seal = load(OUT / "PANEL_SEAL.json")
    rows = {}
    for name, row in panel["rows"].items():
        if "planted_score" not in row:
            continue
        tag = row["tag"]
        for pin in raw_seal["cases"][name]["outputs"]:
            verify(pin)
        packet = panel_packet(seal["cases"][name])
        metadata = [item for item in lines(native_path(tag, ".certificates.jsonl"))
                    if item["seconds"] <= plan["panel_seconds"]]
        ranked = sorted(metadata, key=lambda item: (-item["S"], item["rank"]))
        witness = {item["rank"]: item["witness"] for item in lines(native_path(tag, ".texts.jsonl"))}
        top20 = [replay(packet, witness[item["rank"]]) for item in ranked[:20]]
        assert [sha256(t).hexdigest() for t in top20] == [item["text_sha256"] for item in ranked[:20]]
        consensus = bytes(Counter(column).most_common(1)[0][0] for column in zip(*top20, strict=True))

        def distance(left, right):
            return sum(a != b for a, b in zip(left, right, strict=True))

        medoid = min(range(len(top20)), key=lambda i: distance(top20[i], consensus))
        spread = max(distance(top20[medoid], other) for other in top20)
        admitted = spread <= .02 * len(consensus) and ranked[medoid]["old4"] >= rule["floor"]
        assert admitted == (row["selection"]["R2"] is not None)
        first_different = next((other for other in ranked
                                if other["text_sha256"] != row["planted_score"]["text_sha256"]), None)
        lead = ranked[0]["S"] - ranked[1]["S"] if len(ranked) > 1 else None
        rows[name] = dict(R2_medoid_rank=ranked[medoid]["rank"], R2_medoid_order4=ranked[medoid]["old4"],
                          R2_spread=spread,
                          R2_spread_limit=int(.02 * len(consensus)), R0_lead_S=lead,
                          R0_margin=rule["r0_margin"], order4_floor=rule["floor"],
                          planted_order4=row["planted_score"]["old4"],
                          planted_worst_message=row["planted_score"]["worst_message"],
                          worst_message_floor=rule["worst_message"][packet["language"]],
                          planted_minus_best_wrong_S=None if not first_different
                          else row["planted_score"]["S"] - first_different["S"],
                          C1_source=picked_before_reveal["rows"][name]["selection"]["C1_source"])
    return checkpoint("SELECTION_DIAGNOSIS", status="COMPLETE", rows=rows)


if __name__ == "__main__":
    diagnose()
