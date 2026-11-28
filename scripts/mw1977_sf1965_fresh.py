"""Generate and read the four opened holdouts after the crib controls pass."""

import argparse
from hashlib import sha256
from secrets import randbits

from sf1965_run import (
    CASE_CPU, CONTROL_CPU, DEV, OUT, PRACTICE, ROOT, SITEHIT, WORK, begin, check_freeze,
    checkpoint, clock, crib_case, environment, postfork_shuffle, pushed_commit, read,
    run_batch, verify, write, pin,
)
from ra1941_practice import (
    A, FRAME, N, WIDTH, adjacent_count, encode, key, packet, parse_body,
    practice_recipe, prefix_lengths, tokens, witness,
)


SEEDS = OUT / "FRESH_SEEDS.json"
LABELS = ("EN1", "EN2", "FI1", "FI2")
PURPOSES = ("source", "bank", "move", "shuffle")


def draw():
    assert read(OUT / "STAGE3.json")["status"] == "PASS"
    assert not SEEDS.exists()
    freeze_commit = check_freeze()
    begin("STAGE4")
    write(SEEDS, dict(
        seeds={tag: {purpose: randbits(64) for purpose in PURPOSES} for tag in LABELS},
        freeze_commit=freeze_commit, checkpoint=clock(),
        lowest_reading_k=read(OUT / "STAGE2.json")["lowest_reading_k"],
    ))


def opened_cases(k, seeds):
    frame = read(ROOT / FRAME)["framing"]
    openings = [tuple(row) for row in frame["opening_pairs"]]
    recipe = practice_recipe(openings, frame["opening_tree"])
    recipe["A"] = A
    specs = read(PRACTICE / "PRACTICE_FREEZE.json")["book_pins"]
    history = read(SITEHIT / "STAGE0.json")["plants"]
    used = [read(ROOT / verify(history[tag]["answer"])["path"]) for tag in DEV]
    tasks, draws = [], {}
    for tag in LABELS:
        spec = specs[tag]
        source = SITEHIT / "generated" / f"pg{spec['id']}.txt"
        verify(spec["raw"], source)
        body = parse_body(source.read_text(encoding="utf-8-sig"))[1]
        assert sha256(body.encode()).hexdigest() == spec["normalized_sha256"]
        sample = tokens(body[len(body)//4:3*len(body)//4])
        plain, offsets = recipe["tree_source"](sample, seeds[tag]["source"], "P")
        q, rows, sites = key("Separator16", seeds[tag]["bank"], seeds[tag]["move"])
        cipher = encode(sites, q, rows, plain)
        assert list(map(len, cipher)) == frame["lengths"]
        assert prefix_lengths(plain) == prefix_lengths(cipher) == openings
        assert sum(map(adjacent_count, cipher)) == 0
        assert all(plain != earlier["plaintext"] and q != earlier["q"] for earlier in used)
        answer = dict(q=q, sites=sites, separator_row=rows[-1], plaintext=plain)
        used.append(answer)
        answer_path = WORK / "fresh-answers" / f"{tag}.json"
        answer_path.parent.mkdir(parents=True, exist_ok=True)
        write(answer_path, answer)
        base = packet(N, A, WIDTH, cipher, [])
        assert witness(base | {"crib": plain}, answer) == sum(frame["lengths"])
        shuffled, attempts = postfork_shuffle(base, k, seeds[tag]["shuffle"])
        tasks.append((tag, crib_case(base.copy(), answer, plain, k), answer))
        null = packet(N, A, WIDTH, shuffled, [])
        tasks.append((f"{tag}-shuffle", crib_case(null, answer, plain, k), None))
        draws[tag] = dict(edition=spec["id"], answer=pin(answer_path), source=pin(source),
                          offsets=offsets, shuffle_attempts=attempts,
                          root_matches_development=[dev for dev, earlier in zip(DEV, used[:2])
                                                    if earlier["plaintext"][0][:24] == plain[0][:24]])
    return tasks, draws


def run():
    assert read(OUT / "STAGE3.json")["status"] == "PASS"
    freeze_commit = check_freeze()
    seeds_commit = pushed_commit(SEEDS)
    plan = read(SEEDS)
    assert plan["freeze_commit"] == freeze_commit
    k = plan["lowest_reading_k"]
    end = begin("STAGE4")
    tasks, draws = opened_cases(k, plan["seeds"])
    write(OUT / "FRESH_DRAWS.json", dict(seeds_commit=seeds_commit, draws=draws,
                                         checkpoint=clock()))
    plants = [task for task in tasks if task[2] is not None]
    shuffles = [task for task in tasks if task[2] is None]
    plant_batch = run_batch("FRESH", plants, k, end, freeze_commit, CASE_CPU)
    null_batch = run_batch("FRESH_SHUFFLES", shuffles, k, end, freeze_commit, CONTROL_CPU)
    count = sum(row["read"] for row in plant_batch["cases"].values())
    nulls = [row["solver"] for row in null_batch["cases"].values()]
    incomplete = plant_batch["unstarted"] + null_batch["unstarted"]
    stopped = any(row["solver"]["cap_reason"] == "AWAKE" for row in
                  (*plant_batch["cases"].values(), *null_batch["cases"].values()))
    checkpoint("STAGE4",
        status="AWAKE_LIMIT" if incomplete or stopped else "OPENED_PASS" if count >= 3 else "OPENED_FAIL",
        read=count, total=4, k=k, nulls_keyless=sum(row["status"] == "KEYLESS" for row in nulls),
        nulls_capped=sum(row["status"] == "CAPPED" for row in nulls),
        nulls_with_keys=sum(row["mechanical_keys"] > 0 for row in nulls),
        unstarted=incomplete, seeds_commit=seeds_commit)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["draw", "run"])
    args = parser.parse_args()
    environment(WORK / "tmp")
    {"draw": draw, "run": run}[args.action]()


if __name__ == "__main__":
    main()
