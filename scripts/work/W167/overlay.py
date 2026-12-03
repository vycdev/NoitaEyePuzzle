"""Rebuild full-support width-5 controls with a larger fixed pangram menu."""

import itertools
import random

import gate
import replay
import solver
import support
import unavoidable


PHRASES = support.PANGRAMS + (
    "THE FIVE BOXING WIZARDS JUMP QUICKLY",
    "HOW VEXINGLY QUICK DAFT ZEBRAS JUMP",
    "BRIGHT VIXENS JUMP DOZY FOWL QUACK",
    "JACKDAWS LOVE MY BIG SPHINX OF QUARTZ",
    "QUICK ZEPHYRS BLOW VEXING DAFT JIM",
    "WALTZ BAD NYMPH FOR QUICK JIGS VEX",
)
SEED = 167041


def contact_counts():
    counts = []
    for order in itertools.permutations(support.PANGRAMS):
        overlay = " " + " ".join(order) + " "
        tape = unavoidable.tag_stream(overlay)
        counts.append(sum(a == b for a, b in zip(tape, tape[25:])))
    return counts


def overlay_menu():
    admitted = [i for i, phrase in enumerate(PHRASES) if set(phrase) == set(solver.ALPHABET)]
    inserts = {}
    for order in itertools.permutations(admitted, 3):
        inserted = " " + " ".join(PHRASES[i] for i in order) + " "
        if len(inserted) <= support.TARGET:
            inserts[order] = inserted
    proposals = [(order, offset) for order, inserted in inserts.items()
                 for offset in range(support.TARGET - len(inserted) + 1)]
    return proposals, inserts, admitted


def first_legal(text, key, proposals, inserts, rng):
    indices = proposals.copy()
    rng.shuffle(indices)
    for attempt, (order, offset) in enumerate(indices, 1):
        inserted = inserts[order]
        modified = text[:offset] + inserted + text[offset + len(inserted):]
        ranks = gate.source_encode(modified, key)
        literal = replay.encode(modified, key)
        assert ranks == literal
        if gate.no_doubles(ranks):
            assert set(ranks) == set(range(83))
            return modified, ranks, {"phrase_indices": order, "offset": offset, "draws": attempt}
    return None, None, {"exhausted": True}


def run():
    source = gate.load(gate.RESULT / "full_support_stress.json")["cases"][:4]
    prior = {row["id"]: row for row in gate.load(gate.BULK / "full_support_selections.json")}
    proposals, inserts, admitted = overlay_menu()
    window = solver.LENGTHS.index(support.TARGET)
    rng = random.Random(SEED)
    artifact = gate.load(gate.SCORE)
    cases, selections = [], []
    for case in source:
        i, key = case["case"], case["key"]
        original = prior[f"natural-support-{i}"]["plaintext"]
        assert case["width"] == 5 and case["natural"]["exact_top_legal"]
        modified, ranks, overlay = first_legal(original[window], key, proposals, inserts, rng)
        report = {"case": i, "overlay": overlay}
        if modified is not None:
            texts = original.copy()
            texts[window] = modified
            bodies = [replay.encode(text, key) for text in texts]
            assert bodies[window] == ranks
            experiment, selection = support.summarize(texts, bodies, f"expanded-overlay-{i}", artifact)
            report.update(experiment)
            selections.append(selection)
            print(i, experiment["status"], experiment["score"], overlay["draws"], flush=True)
        cases.append(report)
    good = sum(row.get("selected_exact", False) for row in cases)
    output_pin = gate.seal(gate.BULK / "expanded_overlay_selections.json", selections)
    gate.seal(gate.RESULT / "expanded_overlay.json", {
        "utc": gate.now(), "seed": SEED, "fixed_bank": PHRASES, "admitted": admitted,
        "overlay_triplets": len(inserts), "overlay_menu_size": len(proposals),
        "initial_lag25_contacts_in_order": contact_counts(), "selected_exact": good,
        "qualified": good >= 3, "cases": cases, "selections": output_pin,
    })


if __name__ == "__main__":
    run()
