"""Practice panels and known-deck checks for the Noita width comparison."""
from collections import Counter
from dataclasses import asdict
from hashlib import sha256
from random import Random
from shutil import copyfile
from time import process_time
from unittest.mock import patch

from el1774_model import proposal
from fm1577_common import encrypt
from ft1578_runtime import ROOT, awake, read, utc, verify, write
from nj1775_model import bank
from pe1952_detector import detect
import pe1952_practice as prior
from rh1951_run import seeds as legacy_seeds

OUT = ROOT / "results/relabelwidth_1953_20261127"
WORK = OUT / "generated"
LAWS = ("L1249", "W4", "Separator16", "Separator32", "Shared2-75", "Shared2-875",
        "W8", "W16", "Free")
CARDS = 83
G = prior.G


def seed(label):
    return int.from_bytes(sha256(f"pw1953-v1/{label}".encode()).digest()[:8], "big")


def elapsed():
    return awake() - read(OUT / "START.json")["start_awake"]


def tick():
    if elapsed() >= 9000:
        raise TimeoutError("Step 1953 reached its 9,000-second awake cap")


def checkpoint(name, **fields):
    row = dict(utc=utc(), awake_seconds=round(elapsed(), 3),
               cpu_seconds=round(process_time(), 6), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_seconds"], flush=True)


def prepare_sources():
    """Reuse exact public editions, writing fallback copies only in this task."""
    for book in prior.old_books()[prior.RECIPE]:
        spec = book["raw"]
        owned = WORK / f"rt1948_pg{book['id']}.txt"
        lane_roots = [ROOT.with_name("NoitaEyePuzzle")]
        lane_roots.extend(ROOT.with_name(f"NoitaEyePuzzle-lane{k}") for k in range(2, 16))
        candidates = [ROOT / spec["path"], owned, prior.WORK / owned.name]
        candidates.extend(lane / spec["path"] for lane in lane_roots)
        for path in candidates:
            if path.is_file():
                verify(spec, path)
                if path not in (ROOT / spec["path"], owned):
                    copyfile(path, owned)
                break


def key(law, bank_seed, move_seed):
    if law in prior.old.LAWS:
        return prior.old.practice_key(law, bank_seed, move_seed)
    readers = bank("no-adjacent", bank_seed)
    rng = Random(move_seed)
    reset = rng.sample(range(CARDS), CARDS)
    construction = "C0nd" if law == "Free" else law
    rows = [proposal(construction, letter, rng) for letter in range(27)]
    if law != "Free":
        assert [sum(i != j for i, j in enumerate(row)) for row in rows] == (
            [0] + [int(law[1:])] * 26)
    return reset, rows, readers


def legacy_seed_sets():
    result = {}
    a = read(prior.PRIOR / "rt1948_SEEDS.json")
    for name, rows in a.items():
        result[f"1948/{name}"] = legacy_seeds(rows)
    result["1948/intake"] = legacy_seeds(read(prior.PRIOR / "rt1948_INTAKE_SEEDS.json")["specs"])
    b = read(prior.HISTORY / "rh1951_SEEDS.json")
    result["1951/holdout"] = [*legacy_seeds(b["holdout"]), b["bootstrap"], b["shuffle"]]
    for name in ("SEEDS", "PLANTED_SEEDS", "DISJOINT_SEEDS"):
        c = read(prior.OUT / f"{name}.json")
        result[f"1952/{name}"] = [*legacy_seeds(c["validation"] + c["pilot"]),
                                  c["predictive"], c["eye_null"]]
        result[f"1952/{name}/derived"] = [
            value for row in c["validation"] + c["pilot"]
            for value in [prior.seed(f'{row["source_seed"]}/gap-planting'),
                          *(prior.seed(f'{row["replacement_seed"]}/{j}') for j in range(1, 9))]]
    return result


def seed_plan(cohorts):
    books = prior.old_books()[prior.RECIPE]
    plan = {}
    generated = []

    def next_seed(label):
        value = seed(label)
        generated.append(value)
        return value

    for name, (decks, panels) in cohorts.items():
        plan[name] = []
        for i in range(decks):
            label = f"{name}/{i:02d}"
            item = dict(label=label, bank_seed=next_seed(f"{label}/bank"),
                        moves={law: next_seed(f"{label}/move/{law}") for law in LAWS},
                        subsets={law: next_seed(f"{label}/subset/{law}") for law in LAWS},
                        panels=[])
            plan[name].append(item)
            for j in range(panels):
                scope = f"{label}/{j:02d}"
                idx = i + j
                slot = idx % len(books)
                source = next_seed(f"{scope}/text")
                replacement = next_seed(f"{scope}/replacement")
                generated.append(prior.seed(f"{source}/gap-planting"))
                if name == "pilot" and j == 0:
                    generated.extend(prior.seed(f"{replacement}/{m}") for m in range(1, 9))
                item["panels"].append(dict(
                    label=scope, recipe=prior.RECIPE, book=str(books[slot]["id"]),
                    q_eighths=prior.old.QS[(idx // len(books) + slot) % len(prior.old.QS)],
                    source_seed=source, replacement_seed=replacement))
    plan["eye_nulls"] = next_seed("eye/kept-windows")
    past = legacy_seed_sets()
    fresh = set(generated)
    assert len(fresh) == len(generated)
    assert all(fresh.isdisjoint(values) for values in past.values())
    return dict(cohorts=plan, fresh_seeds_including_derived=len(fresh),
                checked_past_seed_counts={name: len(values) for name, values in past.items()})


def replay():
    specs = read(prior.OUT / "DISJOINT_SEEDS.json")["pilot"]
    laws = ("L1249", "W4")
    archive = {(row["label"], row["law"]): row for row in read(prior.OUT / "PILOT_LINKS.json")
               if row["law"] in laws}
    found = Counter()
    short = Counter()
    for spec in specs:
        tick()
        text, _, _ = prior.plant_resumes(prior.sources().draw(spec), spec)
        for law in laws:
            k = key(law, spec["bank_seed"], spec["move_seeds"][law])
            cipher = prior.old.roundtrip(text, k)
            windows, links = detect(cipher)
            assert len(windows) == archive[spec["label"], law]["windows"]
            assert prior.old.digest(cipher) == archive[spec["label"], law]["cipher_sha256"]
            expected = archive[spec["label"], law]["links"]
            actual = [dict(asdict(link), gap=link.gap) for link in links]
            assert len(actual) == len(expected)
            for a, e in zip(actual, expected, strict=True):
                assert all((list(v) if isinstance(v, tuple) else v) == e[k]
                           for k, v in a.items())
            found[law] += len(links)
            short[law] += sum(link.gap <= G for link in links)
    assert found == {"L1249": 41, "W4": 41}
    return dict(all_links=dict(found), short_links=dict(short), decks_per_law=len(specs))


def exact_gaps(text, cipher, geometry, states, pushes):
    result = []
    for i, j, offset, start, gap in geometry:
        a, b = states[i], states[j]
        stop = start + gap
        old = dict(zip(a[start], b[start + offset], strict=True))
        new = dict(zip(a[stop], b[stop + offset], strict=True))
        fixed = {x for x in old if old[x] == new[x]}
        p = prior.gap_product(text[i][start:stop], pushes)
        q = prior.gap_product(text[j][start + offset:stop + offset], pushes)
        assert fixed == {x for x, u, v in zip(a[start], p, q, strict=True) if u == v}
        # Use the exact planted flanks with the same nominal end trim.
        trim = prior.TRIM
        left = cipher[i]
        shared = set(left[start - prior.FLANK + trim:start - trim]) & set(
            left[stop + trim:stop + prior.FLANK - trim])
        result.append([i, j, offset, start, gap, len(fixed), len(shared), len(fixed & shared)])
    return result


def draw(item, controls=False, diagnostic=False):
    results = {law: dict(links=[], null_links=[], windows=0) for law in LAWS}
    keys = {law: key(law, item["bank_seed"], item["moves"][law]) for law in LAWS}
    for index, spec in enumerate(item["panels"]):
        tick()
        text, geometry, flanks = prior.plant_resumes(prior.sources().draw(spec), spec)
        replacements = [(j, prior.replacement(spec, text, j)) for j in range(1, len(text))
                        ] if controls and index == 0 else []
        for law, k in keys.items():
            row = results[law]
            cipher = prior.old.roundtrip(text, k) if index == 0 else encrypt(text, *k)
            windows, links = detect(cipher)
            row["windows"] += len(windows)
            row["links"].extend([index, len(link.survivors), len(link.shared)]
                                for link in links if link.gap <= G)
            if index == 0:
                assert prior.old.prefix_lengths(cipher) == prior.sources().pairs
                assert not prior.old.physical_windows(
                    dict(n=CARDS, ciphertext=cipher),
                    dict(q=k[0], T=k[1], plaintext=text), flanks)
            if diagnostic:
                states, pushes = prior.deck_trace(text, k, cipher)
                eligible = [link for link in links if link.gap <= G]
                audits = [prior.audit_link(link, text, cipher, states, pushes)
                          for link in eligible]
                row["exact"] = exact_gaps(text, cipher, geometry, states, pushes)
                row["detected_agreement"] = sum(a["survivor_set_exact"] for a in audits)
            for j, null_text in replacements:
                null_cipher = cipher.copy()
                null_cipher[j] = encrypt([null_text[j]], *k)[0]
                assert prior.old.prefix_lengths(null_cipher) == prior.sources().pairs
                _, null_links = detect(null_cipher, {(i, j) for i in range(j)})
                row["null_links"].extend(dict(asdict(link), gap=link.gap)
                                         for link in null_links)
    return results


def local_sources():
    return patch.object(prior, "WORK", WORK)
