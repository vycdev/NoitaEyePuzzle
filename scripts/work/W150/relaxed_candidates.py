"""Cross the source candidate test with the one-extra-alias allowance."""

import argparse

import prepare
import run
import source_candidates as menu

GENERATED = prepare.GENERATED
RESULTS = prepare.RESULTS


def relaxed(edition):
    book = prepare.read(GENERATED / f"menu_{edition}_input.json")
    book["capacity"] = [quota + 1 for quota in book["capacity"]]
    return book


def train(edition):
    book = relaxed(edition)
    prior_path = GENERATED / f"menu_{edition}_sealed.json"
    prior_hashes = prepare.read(RESULTS / "menu_seal.json")["sha256"]
    assert prepare.sha(prior_path.read_bytes()) == prior_hashes[prior_path.name]
    earlier = prepare.read(prior_path)
    before = {row["case"]: sum(fit["cpu"] for fit in row["models"].values())
              for row in earlier["records"] if row["arm"] == "units"}
    rows = []
    for packet in book["packets"]:
        if packet["arm"] == "units":
            used = before[packet["case"]]
            assert used + menu.MODEL_CPU < 29.8
            model = menu.fit_model("omission", book, packet)
            rows.append(dict(case=packet["case"], earlier_cpu=used, model=model))
            print(edition, packet["case"], model["grid"].count("S"),
                  model["grid"].count("?"), round(model["cpu"], 3), flush=True)
    prepare.write(GENERATED / f"relaxed_{edition}_sealed.json",
                  dict(time=prepare.utc(), records=rows))


def seal():
    artifacts = [GENERATED / f"relaxed_{edition}_sealed.json" for edition in prepare.ALPHABET]
    files = {path.name: prepare.sha(path.read_bytes()) for path in artifacts}
    prepare.write(RESULTS / "relaxed_seal.json", dict(time=prepare.utc(), sha256=files))


def adjudicate(edition):
    path = GENERATED / f"relaxed_{edition}_sealed.json"
    assert prepare.sha(path.read_bytes()) == prepare.read(RESULTS / "relaxed_seal.json")["sha256"][path.name]
    sealed = prepare.read(path)
    book = relaxed(edition)
    secret = prepare.read(GENERATED / f"menu_{edition}_answer.json")
    public_rows = [row for row in book["packets"] if row["arm"] == "units"]
    true_rows = [row for row in secret["packets"] if row["arm"] == "units"]
    earlier = prepare.read(RESULTS / f"menu_{edition}.json")
    before = {row["case"]: row["cpu"] for row in earlier["records"] if row["arm"] == "units"}
    outputs = []
    for packet, recorded, answer in zip(public_rows, sealed["records"], true_rows):
        began = run.cpu()
        assert packet["case"] == recorded["case"] == answer["case"]
        model = recorded["model"]
        positive = menu.adjudicate("omission", model, book, packet, answer, null=False)
        null = menu.adjudicate("omission", model, book, packet, answer, null=True)
        combined = before[packet["case"]] + model["cpu"] + run.cpu() - began
        assert combined < 30
        outputs.append(dict(case=packet["case"], positive=positive, wrong_only=null,
                            unknown_pairs=model["grid"].count("?"), solver_calls=model.get("solver_calls", {}),
                            cpu_added=model["cpu"], cpu_combined=combined))
    assert len(outputs) == prepare.CASES
    prepare.write(RESULTS / f"relaxed_{edition}.json", dict(time=prepare.utc(), records=outputs))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("train", "seal", "reveal"))
    parser.add_argument("edition", choices=prepare.ALPHABET, nargs="?")
    args = parser.parse_args()
    if args.stage == "seal":
        seal()
    else:
        {"train": train, "reveal": adjudicate}[args.stage](args.edition)


if __name__ == "__main__":
    main()
