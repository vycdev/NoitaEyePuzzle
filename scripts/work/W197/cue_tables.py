"""Seal W197 follow-up predictions on all public cue pairs in the error support."""

import argparse
from itertools import product
from time import perf_counter

import endpoint_screen as model

w177 = model.w177
COHORTS = {
    "fresh_a": (202612032210000, 202612032211999),
    "fresh_b": (202612032212000, 202612032213999),
}
CUES = tuple(range(10, 21))
PAIR_CUES = tuple(product(CUES, repeat=2))
MODES = ("narrow0", "narrow1", "narrow2", "nearest2", "joint2", "joint0")


def cue_index(cues):
    a, b = cues
    assert a in CUES and b in CUES
    return (a - CUES[0]) * len(CUES) + b - CUES[0]


def table_path(stem):
    return model.WORK / f"{stem}_cue_table.json"


def section_pin(ordinal):
    title = f"### Follow-up {ordinal} "
    section = model.NOTE.read_text().split(title, 1)[1]
    section = section.split("\n### Follow-up ", 1)[0].split("\n## Results\n", 1)[0]
    return w177.hashlib.sha256(section.strip().encode()).hexdigest()


def narrow_options(menu, options, mode):
    tolerance = 2 if mode == "nearest2" else int(mode[-1])
    choices = []
    for cue in CUES:
        permitted = [item for item in options if abs(item[2][2] - cue) <= tolerance]
        if mode == "nearest2" and permitted:
            distance = min(abs(item[2][2] - cue) for item in permitted)
            permitted = [item for item in permitted if abs(item[2][2] - cue) == distance]
        choice = w177.aliases.propose(permitted, "narrow")
        choices.append(menu.index(choice[2]) if choice else -1)
    return choices


def joint_choice(feasible, menus, cues, tolerance):
    best, winners = 0, []
    for setting, i, j in feasible:
        left, right = (abs(menus[0][i][2] - cues[0]), abs(menus[1][j][2] - cues[1]))
        if max(left, right) > tolerance:
            continue
        weight = 4 ** (int(left == 0) + int(right == 0))
        if weight > best:
            best, winners = weight, []
        if weight == best:
            winners.append((i, j, 1 << setting))
    return winners[0] if len(winners) == 1 else (-1, -1, 0)


def make_predictions(rows, old):
    menus, options = old["menus"], old["options"]
    feasible = [(p, i, j) for p, pairs in enumerate(old["table"]) for i, j in pairs]
    closure = {}
    predictions = {}
    for mode in MODES[:4]:
        chosen = [narrow_options(menu, leg, mode) for menu, leg in zip(menus, options)]
        predictions[mode] = []
        for i, j in product(*chosen):
            if (i, j) not in closure:
                spans = [menu[n] if n >= 0 else None for menu, n in zip(menus, (i, j))]
                checked = w177.prior.score_windows(rows, spans, w177.PERIODS)
                closure[i, j] = sum(1 << p for p, stages in enumerate(checked) if not stages[2]["rejected"])
            predictions[mode].append((i, j, closure[i, j]))
    for mode, radius in (("joint2", 2), ("joint0", 0)):
        predictions[mode] = [joint_choice(feasible, menus, cues, radius) for cues in PAIR_CUES]
    return {"id": old["id"], "predictions": predictions, "narrow_closure_pairs": len(closure)}


def seal_grid(stem):
    files = model.paths(stem)
    public = w177.read(files["public"])
    old = w177.read(files["seal"])
    assert old["public"] == w177.digest(files["public"])
    assert old["protocol"] == model.protocol_pin()
    assert len(public) == len(old["packets"])
    packets = []
    for packet, predicted in zip(public, old["packets"]):
        assert packet["id"] == predicted["id"]
        packets.append(make_predictions(packet["rows"], predicted))
    target = table_path(stem)
    w177.write(target, {"protocol": section_pin(1), "public": old["public"],
                        "base_seal": w177.digest(files["seal"]), "cues": PAIR_CUES,
                        "modes": MODES, "packets": packets})
    return {"packets": len(packets), "decisions": len(packets) * len(PAIR_CUES) * len(MODES),
            "narrow_pairs": sum(p["narrow_closure_pairs"] for p in packets), "sha256": w177.digest(target)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "seal", "grid"))
    parser.add_argument("cohort", choices=COHORTS)
    args = parser.parse_args()
    task = {"generate": model.generate, "seal": model.seal, "grid": seal_grid}[args.stage]
    started = perf_counter()
    if args.stage == "generate":
        result = task(args.cohort, *COHORTS[args.cohort])
    else:
        result = task(args.cohort)
    print(w177.json.dumps({**result, "wall_seconds": perf_counter() - started}, indent=2))
