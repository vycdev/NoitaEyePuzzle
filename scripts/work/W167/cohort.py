"""Measure score abstention and tag ambiguity across development runes."""

import random
from time import perf_counter

import gate
import replay
import solver


SEED = 167050
PER_GROUP = 32
WALL_LIMIT = 1200


def run():
    began = perf_counter()
    rng = random.Random(SEED)
    artifact = gate.load(gate.SCORE)
    texts = gate.runes()
    groups = []
    for rune in range(20, 24):
        windows = gate.Windows(texts, rune, rune)
        for width in solver.WIDTHS:
            cases = []
            for index in range(PER_GROUP):
                if perf_counter() - began >= WALL_LIMIT:
                    break
                key_rng, source_rng = (random.Random(rng.getrandbits(256)) for _ in range(2))
                try:
                    plant, rows = gate.draw_plant(width, windows, [], key_rng, source_rng)
                except RuntimeError as error:
                    cases.append({"construction_failure": str(error)})
                    continue
                original = plant["plaintext"]
                truth_key = plant["key"]
                assert replay.decode_all(rows, truth_key) == original
                packet = {"id": f"development-rune-{rune + 1}-width-{width}-{index + 1}", "ciphertext": rows}
                selected, time = gate.solve(packet)
                report = gate.verify_packet(packet, selected, artifact)
                top_text = selected.get("plaintext")
                exact = top_text == original
                cases.append({
                    "status": selected["status"], "exact_top": exact,
                    "true_score": replay.score(original, artifact["table"]), "top_score": selected.get("score"),
                    "legal_plaintexts": report.get("legal_plaintexts"), "verified": report["pass"],
                    "exact_key": selected.get("key") == truth_key,
                    "rank_support": len({rank for row in rows for rank in row}),
                    "source_draws": [span["draws"] for span in plant["source_windows"]],
                    "timing": time,
                })
            qualified = sum(row.get("exact_top", False) and row.get("status") == "selected" for row in cases)
            wrong = sum(not row.get("exact_top", False) and row.get("status") == "selected" for row in cases)
            all_verified = len(cases) == PER_GROUP and all(
                row["verified"] for row in cases if row.get("status") in ("selected", "abstained")
            )
            groups.append({
                "rune": rune + 1, "width": width, "planned": PER_GROUP, "cases": cases,
                "exact_selected": qualified, "wrong_selected": wrong,
                "exact_abstention": sum(row.get("exact_top", False) and row.get("status") == "abstained"
                                        for row in cases),
                "ambiguous": sum((row.get("legal_plaintexts") or 0) > 1 for row in cases),
                "qualified": qualified >= 29 and wrong == 0 and all_verified,
            })
            print("Rune", rune + 1, "width", width, "exact selected", qualified,
                  "of", PER_GROUP, "ambiguous", groups[-1]["ambiguous"], flush=True)
    gate.seal(gate.RESULT / "sectional_stress.json", {
        "utc": gate.now(), "seed": SEED, "wall_limit": WALL_LIMIT, "wall_seconds": perf_counter() - began,
        "menu_per_case": solver.MENU, "groups": groups,
        "qualified": all(group["qualified"] for group in groups),
    })


if __name__ == "__main__":
    run()
