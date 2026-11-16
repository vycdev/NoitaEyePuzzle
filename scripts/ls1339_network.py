"""LEARNSTART small glyph-invariant proposal network and generated examples."""
from ls1339_data import *

backend_shadow()
import mlx.core as mx
import mlx.nn as nn
import mlx.optimizers as optim

mx.set_default_device(mx.cpu)


class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.embeddings = [nn.Embedding(n, 16) for n in (29, 28, 9, 136, 65)]
        self.encoder = nn.TransformerEncoder(1, 16, 1, 32)
        self.output = nn.Linear(16, 27)

    def __call__(self, features):
        x = sum(emb(values) for emb, values in zip(self.embeddings, features))
        return self.output(self.encoder(x, mask=None))


def encode(ciphertext, crib):
    features = [[] for _ in range(5)]
    seen = {}
    for b, (row, supplied) in enumerate(zip(ciphertext, crib)):
        previous = {}
        for t, (glyph, letter) in enumerate(zip(row, supplied)):
            seen.setdefault(glyph, len(seen))
            gap = min(63, t - previous[glyph]) if glyph in previous else 64
            for field, value in zip(features, (seen[glyph], letter if letter is not None else 27, b, t, gap)):
                field.append(value)
            previous[glyph] = t
    assert len(features[0]) == 1027
    return [np.array(values, np.int32) for values in features]


NODES = [(2, [(0, 1, 2), (3, 4, 5, 6, 7, 8)]),
         (5, [(3,), (4, 6, 7, 8), (5,)]), (9, [(4,), (6, 7, 8)]),
         (20, [(6,), (7,), (8,)]), (24, [(0,), (1,), (2,)])]


class Practice:
    def __init__(self):
        self.api = model_api()
        self.keys = FastKeys()
        books = json.loads((R / "SOURCES.json").read_text())["books"]
        self.books = books
        self.texts = {}
        for book in books:
            path = G / "books" / Path(book["body"]["path"]).name
            assert hashlib.sha256(path.read_bytes()).hexdigest() == book["body"]["sha256"]
            self.texts[book["id"]] = [ABC.index(x) for x in path.read_text()]
        geo = json.loads((ROOT / "results/eyegeom_1279_20261110/EYE_GEOMETRY.json").read_text())["S3"]
        self.edits = geo["edit_cells"]
        edges = list(geo["fixed_background"])
        for w in geo["windows"]:
            edges.extend([[[w["i"], w["s"] + k], [w["j"], w["t"] + k]] for k in range(w["n"])])
        parents = list(range(1027))
        def find(x):
            while parents[x] != x:
                parents[x] = parents[parents[x]]
                x = parents[x]
            return x
        offsets = np.cumsum([0] + L).tolist()
        for (b, t), (c, v) in edges:
            parents[find(offsets[c] + v)] = find(offsets[b] + t)
        groups = collections.defaultdict(list)
        for b, n in enumerate(L):
            for t in range(n):
                groups[find(offsets[b] + t)].append((b, t))
        self.groups = list(groups.values())

    def text(self, book, seed):
        rng = random.Random(seed)
        seq = self.texts[book["id"]]
        def fresh():
            start = rng.randrange(len(seq) - max(L))
            return seq[start:start + max(L)]
        rows = [fresh()] * 9
        for depth, children in NODES:
            parent = rows[children[0][0]][:]
            used = set()
            for child in children:
                row = parent[:depth] + fresh()[depth:]
                if row[depth] in used:
                    row[depth] = rng.choice([a for a in range(27) if a not in used])
                used.add(row[depth])
                for b in child:
                    rows[b] = row
        text = [row[:n] for row, n in zip(rows, L)]
        projected = [row[:] for row in text]
        for group in self.groups:
            b, t = min(group)
            value = text[b][t]
            for b, t in group:
                projected[b][t] = value
        rng = random.Random(seed + 3 * 10**12)
        for b, t in self.edits:
            old = projected[b][t]
            value = rng.randrange(26)
            projected[b][t] = value + (value >= old)
        return projected

    def sample(self, language, role, seed, fraction=None):
        rng = random.Random(seed)
        book = rng.choice([b for b in self.books if b["language"] == language and b["role"] == role])
        text = self.text(book, seed)
        key = self.keys.draw(rng)
        ct = self.api["encrypt"](text, key, 29)
        fraction = rng.uniform(.15, .40) if fraction is None else fraction
        crib = [[x if t < int(len(row) * fraction) else None for t, x in enumerate(row)] for row in text]
        features = encode(ct, crib)
        target = np.array(sum(text, []), np.int32)
        unknown = np.array([x is None for row in crib for x in row], np.float32)
        return features, target, unknown, dict(ciphertext=ct, crib=crib, plaintext=text, key=key, book=book["id"])


def arrays(samples):
    features = [mx.array(np.stack([sample[0][i] for sample in samples])) for i in range(5)]
    targets = mx.array(np.stack([sample[1] for sample in samples]))
    unknown = mx.array(np.stack([sample[2] for sample in samples]))
    return features, targets, unknown


def loss_fn(model, features, targets, unknown):
    losses = nn.losses.cross_entropy(model(features), targets, reduction="none")
    return mx.sum(losses * unknown) / mx.sum(unknown)


def throughput():
    priority()
    clock("stage0_end_to_end_before")
    data = Practice()
    # Independent implementation must reproduce the historical source law.
    namespace = dict(globals(), read=lambda p: json.loads(Path(p).read_text()))
    defs(ROOT / "scripts/tq1283_model.py", {"source", "Union"}, namespace)
    source_checks = []
    for language in ("en", "fi"):
        book = next(b for b in data.books if b["language"] == language and b["role"] == "train")
        seed = 133910000 + (language == "fi")
        old, _ = namespace["source"](Path(book["body"]["path"]).read_text(), seed)
        assert data.text(book, seed) == old
        source_checks.append(dict(language=language, characters=1027, historical_source_exact=True))
    model = Net()
    optimizer = optim.SGD(learning_rate=.001)
    vg = nn.value_and_grad(model, loss_fn)
    durations = []
    for epoch in range(2):
        begin = time.monotonic()
        for batch in range(32):
            samples = [data.sample("en" if k % 2 == 0 else "fi", "train", 133911000 + epoch * 1000 + batch * 4 + k) for k in range(4)]
            features, targets, unknown = arrays(samples)
            loss, grads = vg(model, features, targets, unknown)
            optimizer.update(model, grads)
            mx.eval(model.parameters(), optimizer.state, loss)
        durations.append(time.monotonic() - begin)
    rate = 128 / max(durations)
    write(R / "END_TO_END.json", dict(status="PASS" if rate * 7200 >= 200000 else "FAIL_STOP_THROUGHPUT",
        includes="new text, fresh legal key, encryption, invariant features, host arrays, forward/backward/update",
        model="16-wide one-layer one-head full-set transformer; batch 4", epoch_sets=128,
        epoch_seconds=durations, conservative_sets_per_second=rate, projected_sets_7200=rate * 7200,
        required=200000, source_checks=source_checks))
    clock("stage0_end_to_end_checkpoint")


def validation():
    clock("stage0_validation_before")
    data = Practice()
    manifest = []
    for language in ("en", "fi"):
        samples, wrong = [], []
        for index in range(48):
            seed = 133930000 + (language == "fi") * 10000 + index
            sample = data.sample(language, "validation", seed, .25)
            other = data.sample(language, "validation", seed + 1000000, .25)
            samples.append(sample)
            wrong.append(encode(other[3]["ciphertext"], sample[3]["crib"]))
            if index < 4:
                rng = random.Random(seed)
                permutation = list(range(29))
                rng.shuffle(permutation)
                renamed = [[permutation[y] for y in row] for row in sample[3]["ciphertext"]]
                assert all(np.array_equal(a, b) for a, b in zip(sample[0], encode(renamed, sample[3]["crib"])))
        payload = {f"feature{i}": np.stack([sample[0][i] for sample in samples]) for i in range(5)}
        payload.update({f"wrong{i}": np.stack([sample[i] for sample in wrong]) for i in range(5)})
        payload.update(targets=np.stack([sample[1] for sample in samples]), unknown=np.stack([sample[2] for sample in samples]))
        path = G / ("validation_" + language + ".npz")
        np.savez_compressed(path, **payload)
        manifest.append(dict(language=language, samples=48, unknown_letters=int(payload["unknown"].sum()),
            first_seed=133930000 + (language == "fi") * 10000, file=pin(path),
            works=sorted({sample[3]["book"] for sample in samples}),
            wrong_key="ciphertext of independent text and independent key; original prefixes and scoring targets retained"))
    write(R / "VALIDATION.json", dict(status="PASS", rows=manifest, known_fraction=.25,
        invariant_relabelling_checks=8, source_roles_disjoint=True, procedural_holdout=True))
    clock("stage0_validation_checkpoint")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "validation":
        validation()
    else:
        throughput()
