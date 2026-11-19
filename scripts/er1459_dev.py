"""Read only the named, previously graded PORTFOLIO38 development pools."""
from pathlib import Path

from sl1450_audit import PRACTICE, LANE1, SHORT_PREFIXES, check, inventory, load, verified, unpack


def practice_pools(tags):
    protocol = load(PRACTICE / "PROTOCOL.json")
    for stage, attempts in (("STAGE1", "S1"), ("STAGE2", "S2")):
        for tag, grade in load(PRACTICE / f"{stage}.json")["results"].items():
            if tag not in tags:
                continue
            case = protocol["cases"][tag]
            wanted = ("native.json", "native.json.texts.jsonl", "native.json.certificates.jsonl")
            files = {}
            for spec in grade["files"]:
                path = Path(spec["path"])
                candidate = path.name.replace(f"{attempts}_{tag}.json", "native.json", 1)
                if candidate in wanted:
                    files[candidate] = verified(spec, LANE1)
            original_packet = verified(case["input"], LANE1)
            packet = original_packet if stage == "STAGE1" else LANE1 / f"generated/pt1436/inputs/S2_{tag}.txt"
            check(load(files["native.json"])["status"] == grade["status"],
                  f"{stage} {tag} endpoint drift")
            answer = verified(case["witness"], LANE1) if case["witness"] else None
            pool = inventory(tag, case["language"], SHORT_PREFIXES, packet, files,
                             grade["certificates"], grade["budget"], answer)
            if stage == "STAGE2":
                original = unpack(original_packet)
                check(all(pool.packet[key] == original[key] for key in ("ciphertext", "crib", "graph")),
                      f"{stage} {tag} changed framing from its pinned practice input")
            yield f"{attempts}_{tag}", pool, grade
