"""Fixed-sample recipe for the retained wall-budget neural checkpoint.

This is archival replay, not another recovery arm. The original checkpoint is
the primary artifact. A later authorized run may reproduce its tensor hash
using the recorded265368 samples, rather than a hardware-dependent wall stop.
"""
from ls1339_train import *


def tensor_hash(path):
    archive = np.load(path)
    digest = hashlib.sha256()
    for name in sorted(archive.files):
        value = np.ascontiguousarray(archive[name])
        digest.update(name.encode() + b"\0" + value.dtype.str.encode() + b"\0")
        digest.update(json.dumps(value.shape).encode() + b"\0" + value.tobytes())
    return digest.hexdigest()


def recipe():
    done = json.loads((R / "TRAINING_DONE.json").read_text())
    write(R / "REGENERATION_PROTOCOL.json", dict(samples=done["samples"], batch_size=4,
        sample_seed_base=1339000000000, initial_mlx_seed=13391339,
        optimizer="Adam .001", tensor_sha256=tensor_hash(done["weights"]["path"]),
        original_archive=done["weights"], source_manifest=pin(R / "SOURCES.json"),
        command="python -B scripts/ls1339_regenerate.py run",
        note="Tensor hash excludes ZIP timestamps. Full retraining replay is not repeated inside the4h research cap; exact checkpoint/optimizer restore was tested."))


def regenerate():
    priority()
    clock("fixed_sample_regeneration_before")
    protocol = json.loads((R / "REGENERATION_PROTOCOL.json").read_text())
    data = Practice()
    mx.random.seed(protocol["initial_mlx_seed"])
    model = Net()
    optimizer = optim.Adam(learning_rate=.001)
    folder = G / "regenerated"
    folder.mkdir(exist_ok=True)
    if (folder / "STATE.json").exists():
        model, optimizer, state = restore(folder)
    else:
        state = dict(samples=0, curve=[], train_seconds=0., seed_base=protocol["sample_seed_base"])
    gradient = nn.value_and_grad(model, loss_fn)
    started, saved = time.monotonic(), time.monotonic()
    while state["samples"] < protocol["samples"]:
        offset = state["samples"]
        batch = [data.sample("en" if k % 2 == 0 else "fi", "train", state["seed_base"] + offset + k) for k in range(4)]
        features, targets, unknown = arrays(batch)
        loss, gradients = gradient(model, features, targets, unknown)
        optimizer.update(model, gradients)
        mx.eval(model.parameters(), optimizer.state, loss)
        state["samples"] += 4
        if time.monotonic() - saved >= 600:
            state["train_seconds"] = time.monotonic() - started
            state = save_state(model, optimizer, folder, state)
            clock("fixed_sample_regeneration_checkpoint")
            saved = time.monotonic()
    state["train_seconds"] = time.monotonic() - started
    state = save_state(model, optimizer, folder, state)
    actual = tensor_hash(state["weights"])
    write(folder / "RESULT.json", dict(samples=state["samples"], tensor_sha256=actual,
        expected=protocol["tensor_sha256"], exact=actual == protocol["tensor_sha256"], archive=pin(state["weights"])))
    assert actual == protocol["tensor_sha256"], "REGENERATED_TENSOR_HASH_DIFFERS"
    original = ROOT / protocol["original_archive"]["path"]
    if not original.exists() and pin(state["weights"])["sha256"] == protocol["original_archive"]["sha256"]:
        original.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(state["weights"], original)


if __name__ == "__main__":
    {"recipe": recipe, "run": regenerate}[sys.argv[1]]()
