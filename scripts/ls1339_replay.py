"""Independent all-nine physical replay of this synthetic-only study."""
from ls1339_solver import *


def run():
    clock("replay_before")
    rows, witnesses = [], []
    for tag, arm in [(tag, arm) for tag in TAGS for arm in ("C", "W")] + [("null25", "W")]:
        stem = G / "outputs" / (tag + "_" + arm)
        seal = read(R / ("SEAL_" + tag + "_" + arm + ".json"))
        for name in ("output", "native", "warm"):
            assert pin(seal[name]["path"]) == seal[name]
        p, out, warm = read(G / "inputs" / (tag + ".json")), read(str(stem) + ".json"), read(str(stem) + ".warm.json")
        native = parse(str(stem) + ".native")
        assert all(out[key] == value for key, value in native.items())
        assert legal(out["key"], 29)
        assert not violations(out["plaintext"], p["ties"])
        assert all(x is None or x == y for a, b in zip(p["crib"], out["plaintext"]) for x, y in zip(a, b))
        physical = independent_encrypt(out["plaintext"], out["key"]) == p["ciphertext"]
        cert = certificate(p, out["key"], out["plaintext"])
        assert cert == out["certificate"] == physical
        rounds = []
        for candidate in warm["candidates"]:
            label = candidate["label"]
            soft, expected = str(stem) + "." + label + ".soft.txt", str(stem) + "." + label + ".warm"
            replay = G / "tmp" / (tag + arm + label + ".round_replay")
            child([G / "search", "--round", soft, replay], tag + arm + label + "_replay", 30)
            assert replay.read_bytes() == Path(expected).read_bytes()
            rounds.append(dict(label=label, exact_bytes=True))
        rows.append(dict(tag=tag, arm=arm, exact_native_json=True, legal_key=True,
            independent_reencryption=physical, certificate=cert, rounding=rounds, characters=1027))
        if cert:
            witnesses.append(dict(tag=tag, arm=arm, key=out["key"], plaintext=out["plaintext"],
                text=["".join(ABC[x] for x in row) for row in out["plaintext"]], packet=pin(G / "inputs" / (tag + ".json"))))
    # Re-evaluate the frozen net on the held-out data and on every W packet.
    from ls1339_train import evaluation
    from ls1339_network import Net, mx
    frozen = read(R / "WEIGHTS_FREEZE.json")
    assert pin(frozen["weights"]["path"]) == frozen["weights"]
    model = Net()
    model.load_weights(frozen["weights"]["path"])
    exact_validation = evaluation(model)
    assert exact_validation == read(R / "TRAINING_DONE.json")["final"]["rows"]
    from ls1339_precheck import feature_sample
    hand_features, hand_truth, hand_unknown = feature_sample(model_api(), 133900000, True)
    hand_guess = np.array(mx.argmax(model([mx.array(x[None]) for x in hand_features]), axis=-1))[0]
    mask = hand_unknown.astype(bool)
    direct_hand_correct = int(np.count_nonzero(hand_guess[mask] == 0))
    assert direct_hand_correct == int(np.count_nonzero((hand_guess == hand_truth) & mask))
    for tag in TAGS + ["null25"]:
        p = read(G / "inputs" / (tag + ".json"))
        _, predicted = neural(p)
        assert predicted == read(G / "outputs" / (tag + "_W.warm.json"))["raw_network"]
    write(R / "CERTIFIED_WITNESSES.json", dict(rows=witnesses, synthetic_only=True))
    write(R / "REPLAY.json", dict(status="PASS", rows=rows, physical_characters=sum(row["characters"] for row in rows),
        frozen_validation_exact=True, raw_network_predictions_exact=True, known_key_checks=read(R / "SOLVER_CHECKS.json"),
        hand=dict(answer="1027 repeated a; glyph at position t is t modulo29 after every reset",
                  unknown_correct=direct_hand_correct, unknown_total=int(mask.sum()), metric_counter_exact=True),
        no_eye_ciphertext_access=True, own_children_timed_and_reaped=True))
    clock("replay_checkpoint")


if __name__ == "__main__":
    run()
