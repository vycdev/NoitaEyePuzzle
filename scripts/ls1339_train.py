"""Fixed-duration LEARNSTART training; deterministic sample-index checkpoints."""
from ls1339_network import *
from mlx.utils import tree_flatten, tree_unflatten
import argparse
import signal


def receipts():
    return Path(os.environ.get("LS1339_RECEIPTS", str(R)))


def save_state(model, optimizer, directory, state):
    directory.mkdir(parents=True, exist_ok=True)
    serial = state["samples"]
    weights = directory / f"weights_{serial}.npz"
    opt = directory / f"optimizer_{serial}.npz"
    model.save_weights(str(weights))
    flat = tree_flatten(optimizer.state)
    np.savez(opt, **{key: np.array(value) for key, value in flat})
    state = dict(state, weights=str(weights.relative_to(ROOT)), optimizer=str(opt.relative_to(ROOT)))
    write(directory / "STATE.json", state)
    if os.environ.get("LONGJOB_NAME") == "learnstart_1339":
        output = receipts()
        output.mkdir(parents=True, exist_ok=True)
        write(output / "PROGRESS.json", dict(phase="training", samples=state["samples"],
            training_seconds=state["train_seconds"], remaining_training_seconds=max(0, state["deadline_epoch"] - time.time()),
            latest=state["curve"][-1] if state["curve"] else None,
            checkpoint=str((directory / "STATE.json").relative_to(ROOT)), weights=state["weights"],
            workers_allowed=int(os.environ.get("LONGJOB_WORKERS", "1"))))
    return state


def restore(directory):
    state = json.loads((directory / "STATE.json").read_text())
    model = Net()
    model.load_weights(state["weights"])
    optimizer = optim.Adam(learning_rate=.001)
    archive = np.load(state["optimizer"])
    optimizer.state = tree_unflatten([(key, mx.array(archive[key])) for key in archive.files])
    mx.eval(model.parameters(), optimizer.state)
    assert all(np.array_equal(np.array(value), archive[key]) for key, value in tree_flatten(optimizer.state))
    saved = np.load(state["weights"])
    assert all(np.array_equal(np.array(value), saved[key]) for key, value in tree_flatten(model.parameters()))
    return model, optimizer, state


def evaluation(model):
    rows = []
    for language in ("en", "fi"):
        archive = np.load(G / ("validation_" + language + ".npz"))
        data = {key: archive[key] for key in archive.files}
        counts = {"network": 0, "wrong_key": 0}
        total = int(data["unknown"].sum())
        for start in range(0, 48, 4):
            truth = data["targets"][start:start + 4]
            mask = data["unknown"][start:start + 4].astype(bool)
            for arm, prefix in (("network", "feature"), ("wrong_key", "wrong")):
                features = [mx.array(data[f"{prefix}{i}"][start:start + 4]) for i in range(5)]
                guess = np.array(mx.argmax(model(features), axis=-1))
                counts[arm] += int(np.count_nonzero((guess == truth) & mask))
        rows.append(dict(language=language, unknown_letters=total,
            network_correct=counts["network"], network_accuracy=counts["network"] / total,
            wrong_key_correct=counts["wrong_key"], wrong_key_accuracy=counts["wrong_key"] / total))
    return rows


def lm_control():
    rows = []
    for language in ("en", "fi"):
        source = Path("/Users/vycdev/code/NoitaEyePuzzle/generated/tc1309") / f"lm_{language}.npz"
        if not (G / source.name).exists():
            shutil.copyfile(source, G / source.name)
        archive = np.load(G / source.name)
        table = {key: archive[key] for key in archive.files}
        archive = np.load(G / ("validation_" + language + ".npz"))
        data = {key: archive[key] for key in archive.files}
        correct = 0
        for index in range(48):
            offset = 0
            for n in L:
                row = []
                for t in range(n):
                    cell = offset + t
                    if data["unknown"][index, cell] == 0:
                        value = int(data["targets"][index, cell])
                    else:
                        order = min(4, len(row) + 1)
                        probs = table[f"lp{order}"][tuple(row[-order + 1:])] if order > 1 else table["lp1"]
                        value = int(np.argmax(probs))
                        correct += value == data["targets"][index, cell]
                    row.append(value)
                offset += n
        total = int(data["unknown"].sum())
        rows.append(dict(language=language, correct=int(correct), unknown_letters=total,
                         accuracy=correct / total, table=pin(G / source.name)))
    write(receipts() / "LM_CONTROL.json", dict(rule="greedy inherited A27 conditional 1--4gram continuation from each supplied prefix; no ciphertext", rows=rows))
    return rows


def train(seconds=7200, directory=None, resume=False):
    priority()
    directory = G / "training" if directory is None else Path(directory)
    assert int(os.environ.get("LONGJOB_WORKERS", "2")) in (1, 2)
    clock("training_before")
    if resume and (directory / "STATE.json").exists():
        model, optimizer, state = restore(directory)
    else:
        mx.random.seed(13391339)
        model = Net()
        optimizer = optim.Adam(learning_rate=.001)
        # Initialization and control calculation are charged to the first
        # launch even if a startup problem requires a restart.
        launches = [json.loads(line) for line in (R / "CLOCK.jsonl").read_text().splitlines()
                    if json.loads(line)["stage"] == "training_before"]
        origin = dt.datetime.fromisoformat(launches[0]["utc"]).timestamp()
        state = dict(samples=0, train_seconds=0., curve=[], seed_base=1339000000000,
                     deadline_epoch=origin + seconds)
    data = Practice()
    vg = nn.value_and_grad(model, loss_fn)
    started = time.monotonic()
    prior_seconds = state["train_seconds"]
    elapsed_at_start = seconds - (state["deadline_epoch"] - time.time())
    next_evaluation = (int(elapsed_at_start // 600) + 1) * 600
    restored_samples = state["samples"]
    resume_recorded = False
    stop = False
    def interrupted(*_):
        nonlocal stop
        stop = True
    signal.signal(signal.SIGTERM, interrupted)
    signal.signal(signal.SIGINT, interrupted)
    controls = lm_control()
    if not state["curve"]:
        state["curve"].append(dict(seconds=0., samples=state["samples"], rows=evaluation(model)))
        state = save_state(model, optimizer, directory, state)
    while not stop:
        elapsed = seconds - (state["deadline_epoch"] - time.time())
        if time.time() >= state["deadline_epoch"]:
            break
        samples = [data.sample("en" if k % 2 == 0 else "fi", "train",
                   state["seed_base"] + state["samples"] + k) for k in range(4)]
        features, targets, unknown = arrays(samples)
        loss, grads = vg(model, features, targets, unknown)
        optimizer.update(model, grads)
        mx.eval(model.parameters(), optimizer.state, loss)
        state["samples"] += 4
        if resume and not resume_recorded:
            write(receipts() / "RESUME_CHECK.json", dict(status="PASS", restored_samples=restored_samples,
                samples_after_first_update=state["samples"], first_resumed_seed=state["seed_base"] + restored_samples,
                exact_weight_and_optimizer_restore=True, deadline_epoch_unchanged=state["deadline_epoch"]))
            resume_recorded = True
        elapsed = seconds - (state["deadline_epoch"] - time.time())
        if elapsed >= next_evaluation:
            state["train_seconds"] = elapsed
            point = dict(seconds=elapsed, samples=state["samples"], loss=float(loss.item()), rows=evaluation(model))
            state["curve"].append(point)
            state = save_state(model, optimizer, directory, state)
            write(receipts() / "LEARNING_CURVE.json", dict(curve=state["curve"], lm_control=controls))
            print(json.dumps(point), flush=True)
            next_evaluation += 600
            clock("training_checkpoint")
    state["train_seconds"] = seconds - (state["deadline_epoch"] - time.time())
    point = dict(seconds=state["train_seconds"], samples=state["samples"], rows=evaluation(model))
    state["curve"].append(point)
    state = save_state(model, optimizer, directory, state)
    write(receipts() / "LEARNING_CURVE.json", dict(curve=state["curve"], lm_control=controls))
    if not stop:
        write(receipts() / "TRAINING_DONE.json", dict(status="COMPLETE", seconds=state["train_seconds"], samples=state["samples"], weights=pin(state["weights"]), optimizer=pin(state["optimizer"]), final=point))
    print(json.dumps(dict(stopped=stop, state=state)), flush=True)
    clock("training_checkpoint_final")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=7200)
    parser.add_argument("--directory")
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    train(args.seconds, args.directory, args.resume)
