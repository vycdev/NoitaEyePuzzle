"""LEARNSTART's synthetic-only entry checks and CPU throughput pilot.

No Eye input is accessed. The pilot uses newly drawn artificial letter strings,
not a prose training corpus; its accuracy is not a language-recovery result.
The CPU-only MLX library is isolated under this step's ignored storage.
"""
import os
import sys

sys.dont_write_bytecode = True
for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
             "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import ast
import ctypes
import datetime as dt
import hashlib
import importlib.metadata
import json
from pathlib import Path
import random
import shutil
import subprocess
import time
import unicodedata
import re

ROOT = Path(__file__).resolve().parents[1]
G = ROOT / "generated/ls1339"
R = ROOT / "results/learnstart_1339_20261116"
START = dt.datetime.fromisoformat("2026-11-16T20:39:52+00:00")
PY = "/Users/vycdev/eyeloop/venv/bin/python"
L = [98, 102, 117, 101, 136, 123, 118, 119, 113]
ABC = "abcdefghijklmnopqrstuvwxyz "
for folder in (G / "tmp", G / "cache", R):
    folder.mkdir(parents=True, exist_ok=True)
os.environ.update(TMPDIR=str(G / "tmp"), XDG_CACHE_HOME=str(G / "cache"),
                  PYTHONDONTWRITEBYTECODE="1")


def write(path, value):
    path = Path(path)
    temp = G / "tmp" / (hashlib.sha256(str(path).encode()).hexdigest() + ".json")
    temp.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")
    os.replace(temp, path)


def clock(stage):
    now = dt.datetime.now(dt.timezone.utc)
    active_start = dt.datetime.fromisoformat(os.environ.get("LS1339_TASK_START_UTC", START.isoformat()))
    elapsed = (now - active_start).total_seconds()
    value = dict(utc=now.isoformat(), stage=stage, charged_awake_seconds=elapsed,
                 task_start_utc=active_start.isoformat(), free_bytes=shutil.disk_usage(ROOT).free)
    with (R / "CLOCK.jsonl").open("a") as stream:
        stream.write(json.dumps(value) + "\n")
    longjob = os.environ.get("LONGJOB_NAME") == "learnstart_1339"
    if not longjob:
        assert elapsed < 14400, "FOUR_HOUR_LIMIT"
    if stage.startswith("stage0") and not longjob:
        assert elapsed < 2100, "STAGE_ZERO_35_MINUTE_LIMIT"
    assert value["free_bytes"] >= 6 * 1024**3, "DISK_BELOW_6_GIB"
    return value


def pin(path):
    path = Path(path)
    display = path.relative_to(ROOT) if path.is_absolute() and path.is_relative_to(ROOT) else path
    return dict(path=str(display), bytes=path.stat().st_size,
                sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def priority():
    try:
        os.nice(10)
    except PermissionError:
        pass
    qos = getattr(ctypes.CDLL(None), "pthread_set_qos_class_self_np", None)
    if qos:
        qos(9, 0)


def model_api():
    # Extract only pure historical puzzle functions. Importing the old runner
    # would create files under its owned paths, which this task must not do.
    path = ROOT / "scripts/tq1283_common.py"
    names = {"readers", "inverse", "defect", "legal", "keygen", "encrypt", "decrypt", "certificate"}
    nodes = [n for n in ast.parse(path.read_text()).body
             if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in nodes} == names
    namespace = dict(random=random)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), namespace)
    return namespace


def independent_encrypt(text, key):
    # Push individual cards to their new sites; inherited encryption pulls
    # entire decks. Every message independently resets to the same named deck.
    out = []
    for row in text:
        positions = [0] * 29
        for site, glyph in enumerate(key["q"]):
            positions[glyph] = site
        encoded = []
        for letter in row:
            encoded.append(positions.index(29 * letter // 27))
            pull = [(x + 1) % 29 for x in key["T"][letter]]
            push = [pull.index(x) for x in range(29)]
            positions = [push[x] for x in positions]
        out.append(encoded)
    return out


def generator_check():
    clock("stage0_generator_before")
    api = model_api()
    base = Path("/Users/vycdev/code/NoitaEyePuzzle/generated/tc1309")
    rows = []
    for language in ("en", "fi"):
        packet_path = base / "inputs" / ("p29_" + language + ".json")
        answer_path = base / "answers" / ("p29_" + language + ".json")
        packet = json.loads(packet_path.read_text())
        answer = json.loads(answer_path.read_text())
        text, key = answer["plaintext"], answer["key"]
        assert api["encrypt"](text, key, 29) == packet["ciphertext"]
        assert independent_encrypt(text, key) == packet["ciphertext"]
        assert api["decrypt"](packet["ciphertext"], key, 29) == text
        assert api["certificate"](packet, key, text)
        rows.append(dict(language=language, characters=sum(map(len, text)),
                         packet=pin(packet_path), answer=pin(answer_path),
                         exact_ciphertext=True, independent_push_replay=True,
                         known_key_certificate=True))
    # Hand calculation: letter zero has identity endpoint, reader zero.
    # Reset identity names; repeated zero emits sites 0, 1, 2, 3, ... .
    key, _ = api["keygen"](133900000, 29)
    key["q"] = list(range(29))
    text = [[0] * n for n in L]
    expected = [[t % 29 for t in range(n)] for n in L]
    assert api["legal"](key, 29)
    assert api["encrypt"](text, key, 29) == expected
    assert independent_encrypt(text, key) == expected
    assert api["decrypt"](expected, key, 29) == text
    write(R / "GENERATOR.json", dict(status="PASS", saved_development=rows,
          hand=dict(rule="all letters a; identity names; reader 0; identity endpoint",
                    expected_glyph="position modulo 29 in each reset message",
                    characters=1027), historical_code=pin(ROOT / "scripts/tq1283_common.py")))
    clock("stage0_generator_checkpoint")


def backend_shadow():
    # Same 0.32.4 frontend, linked to this task's CPU-only source build.
    package = Path(importlib.metadata.distribution("mlx").locate_file("mlx"))
    shadow = G / "cpu_python" / "mlx"
    if not shadow.exists():
        shutil.copytree(package, shadow, ignore=shutil.ignore_patterns("__pycache__", "include", "share", "lib"))
        (shadow / "lib").mkdir()
    library = G / "mlx_cpu_build/libmlx.dylib"
    assert library.exists(), "BUILD_CPU_BACKEND_FIRST"
    target = shadow / "lib/libmlx.dylib"
    if not target.exists() or hashlib.sha256(target.read_bytes()).digest() != hashlib.sha256(library.read_bytes()).digest():
        temp = shadow / "lib/libmlx.dylib.tmp"
        shutil.copyfile(library, temp)
        os.replace(temp, target)
    sys.path.insert(0, str(shadow.parent))
    return shadow


def feature_sample(api, seed, hand=False):
    import numpy as np
    rng = random.Random(seed)
    key, _ = api["keygen"](seed + 10**13, 29)
    # Compute-only pilot: independent artificial strings. No work is taken
    # from either the practice plants or any prospective training corpus.
    text = [[rng.randrange(27) for _ in range(n)] for n in L]
    # Include the shared opening/reset relationship in every pilot set.
    for b in range(1, 9):
        text[b][:2] = text[0][:2]
    if hand:
        key["q"] = list(range(29))
        text = [[0] * n for n in L]
    ct = api["encrypt"](text, key, 29)
    fraction = rng.uniform(.15, .40)
    glyphs, known, body, position, targets, mask, gaps = [], [], [], [], [], [], []
    canonical = {}
    for b, (row, chars) in enumerate(zip(ct, text)):
        previous = {}
        for t, (glyph, letter) in enumerate(zip(row, chars)):
            canonical.setdefault(glyph, len(canonical))
            supplied = t < int(len(row) * fraction)
            glyphs.append(canonical[glyph])
            known.append(letter if supplied else 27)
            body.append(b)
            position.append(t)
            targets.append(letter)
            mask.append(not supplied)
            gaps.append(min(63, t - previous[glyph]) if glyph in previous else 64)
            previous[glyph] = t
    features = [np.array(v, np.int32) for v in (glyphs, known, body, position, gaps)]
    assert len(targets) == 1027
    # Canonical first-occurrence labels and equality/gap features are exactly
    # invariant to renaming glyphs, without relying on learned augmentation.
    permutation = list(range(29))
    rng.shuffle(permutation)
    renamed, seen = [], {}
    for glyph in sum(ct, []):
        y = permutation[glyph]
        seen.setdefault(y, len(seen))
        renamed.append(seen[y])
    assert renamed == glyphs
    return features, np.array(targets, np.int32), np.array(mask, np.float32)


def pilot():
    priority()
    clock("stage0_cpu_pilot_before")
    shadow = backend_shadow()
    import numpy as np
    import mlx.core as mx
    import mlx.nn as nn
    import mlx.optimizers as optim
    from mlx.utils import tree_flatten

    mx.set_default_device(mx.cpu)
    assert mx.__version__ == "0.32.4"
    assert not mx.metal.is_available()
    a = mx.ones((8, 8))
    product = a @ a
    mx.eval(product)
    assert np.array_equal(np.array(product), np.full((8, 8), 8))
    api = model_api()

    class Net(nn.Module):
        def __init__(self, width, heads):
            super().__init__()
            self.embeddings = [nn.Embedding(n, width) for n in (29, 28, 9, 136, 65)]
            self.encoder = nn.TransformerEncoder(1, width, heads, 2 * width)
            self.output = nn.Linear(width, 27)

        def __call__(self, features):
            x = sum(emb(values) for emb, values in zip(self.embeddings, features))
            return self.output(self.encoder(x, mask=None))

    # Freeze both sizes and timing rule before measuring either one. Even the
    # smaller full-set model is tested, avoiding a stop based on one large net.
    protocol = dict(kind="CPU throughput entry check, not language training",
        samples=64, seed=133900100, batch_sizes=[1, 4], models=[dict(width=32, heads=2), dict(width=16, heads=1)],
        architecture="one bidirectional full-set transformer; MLP=2*width; five embeddings; 27-letter head",
        sequence_length=1027, layers=1, optimizer="SGD .001", known_fraction=[.15, .40],
        loss="cross entropy averaged only over unknown positions", measured_epochs=2,
        compute_only="feature generation and evaluation excluded: optimistic upper bound on end-to-end throughput",
        minimum_projected_sets_in_7200_seconds=200000,
        corpus="new artificial uniform letters, shared 2-letter reset opening; not prose and no inference-quality claim",
        invariance="canonical first-occurrence glyphs and earlier-occurrence gap, checked under random renaming")
    write(R / "CPU_PILOT_PROTOCOL.json", protocol)
    begin = time.monotonic()
    data = [feature_sample(api, protocol["seed"] + i) for i in range(64)]
    generation_seconds = time.monotonic() - begin
    hand = feature_sample(api, 133900000, True)
    results = []
    for width, heads in ((32, 2), (16, 1)):
        for batch_size in (1, 4):
            clock(f"stage0_cpu_w{width}_b{batch_size}_before")
            mx.random.seed(1339)
            model = Net(width, heads)
            mx.eval(model.parameters())
            parameters = sum(v.size for _, v in tree_flatten(model.parameters()))
            optimizer = optim.SGD(learning_rate=.001)

            def loss_fn(model, features, targets, unknown):
                losses = nn.losses.cross_entropy(model(features), targets, reduction="none")
                return mx.sum(losses * unknown) / mx.sum(unknown)

            vg = nn.value_and_grad(model, loss_fn)

            def arrays(batch):
                features = [mx.array(np.stack([sample[0][i] for sample in batch])) for i in range(5)]
                targets = mx.array(np.stack([sample[1] for sample in batch]))
                unknown = mx.array(np.stack([sample[2] for sample in batch]))
                mx.eval(*features, targets, unknown)
                return features, targets, unknown

            batches = [arrays(data[i:i + batch_size]) for i in range(0, len(data), batch_size)]
            # One complete update to verify forward, reverse and optimizer.
            features, targets, unknown = batches[0]
            loss, grads = vg(model, features, targets, unknown)
            optimizer.update(model, grads)
            mx.eval(model.parameters(), optimizer.state, loss)
            initial_loss = float(loss.item())
            assert np.isfinite(initial_loss)
            epochs = []
            for epoch in range(2):
                started = time.monotonic()
                for features, targets, unknown in batches:
                    loss, grads = vg(model, features, targets, unknown)
                    optimizer.update(model, grads)
                    mx.eval(model.parameters(), optimizer.state, loss)
                seconds = time.monotonic() - started
                epochs.append(dict(epoch=epoch, seconds=seconds, sets=64,
                    sets_per_second=64 / seconds, projected_sets_in_7200_seconds=64 * 7200 / seconds,
                    final_loss=float(loss.item())))
                write(R / "CPU_PILOT_PARTIAL.json", dict(rows=results, current=dict(width=width, batch_size=batch_size, epochs=epochs)))
                clock(f"stage0_cpu_w{width}_b{batch_size}_epoch{epoch}_checkpoint")
            features, targets, unknown = arrays([hand])
            prediction = np.array(mx.argmax(model(features), axis=-1))[0]
            hand_mask = hand[2].astype(bool)
            direct = int(np.count_nonzero(prediction[hand_mask] == 0))
            automated = int(mx.sum((mx.array(prediction) == targets[0]) * unknown[0]).item())
            assert direct == automated
            best_rate = max(row["sets_per_second"] for row in epochs)
            result = dict(width=width, heads=heads, batch_size=batch_size, parameters=parameters,
                          training_step=True, initial_loss=initial_loss, epochs=epochs,
                          best_sets_per_second=best_rate, projected_sets_in_7200_seconds=best_rate * 7200,
                          hand_unknown_correct=direct, hand_unknown_total=int(hand_mask.sum()),
                          hand_accuracy_counter_checked=True)
            results.append(result)
            write(R / "CPU_PILOT_PARTIAL.json", dict(rows=results))
            print(json.dumps(result), flush=True)
    best = max(row["projected_sets_in_7200_seconds"] for row in results)
    write(R / "CPU_PILOT.json", dict(status="COMPUTE_CEILING_ABOVE_THRESHOLD" if best >= 200000 else "FAIL_STOP_THROUGHPUT",
        mlx_version=mx.__version__, backend="CPU-only source build; same installed Python frontend",
        cpu_library=pin(shadow / "lib/libmlx.dylib"), package_version=importlib.metadata.version("mlx"),
        tiny_cpu_matmul=True, training_step=True, generation_seconds=generation_seconds,
        best_projected_sets_in_7200_seconds=best, required=200000, rows=results,
        interpretation="Optimistic compute ceiling; source generation, source checks and held-out evaluation would lower throughput. This is not a learning-curve result."))
    clock("stage0_cpu_pilot_checkpoint")


if __name__ == "__main__":
    if sys.argv[1] == "generator":
        generator_check()
    elif sys.argv[1] == "pilot":
        pilot()
    elif sys.argv[1] == "timed-pilot":
        before = clock("stage0_pilot_child_launch")
        child = subprocess.Popen([PY, "-B", __file__, "pilot"], cwd=ROOT)
        started = time.monotonic()
        try:
            status = child.wait(timeout=max(1, 2100 - before["charged_awake_seconds"] - 20))
        finally:
            if child.poll() is None:
                child.kill()
                child.wait()
            write(R / "PILOT_CHILD.json", dict(pid=child.pid, reaped=True,
                  returncode=child.returncode, seconds=time.monotonic() - started))
        assert status == 0, ("CPU_PILOT_CHILD_FAILED", status)
    else:
        raise SystemExit("choose generator or pilot")
