"""Verify the opened step 1941 practice draws and build matched puzzle controls."""

from collections import Counter
from hashlib import sha256
from math import factorial, log2
from random import Random
from urllib.request import Request, urlopen
import shutil

from cd1917_intake import encode
from cz1759_model import prefix_lengths
from cz1760_packets import practice_recipe
from fm1577_common import decrypt
from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write
from nj1775_run import parse_body
from ra1941_intake import FRAME
from ra1941_model import A, N, key
from ra1941_practice import CASES, adjacent_count, packet, shuffle_match, supply_positions, tokens, wire
from ra1941_run import seed as original_seed


OUT = ROOT / "results/sitehit_1950_20261127"
WORK = OUT / "generated"
HIST = ROOT / "results/recoverafter_1941_20261127"
PRACTICE = HIST / "generated/practice"


def seed(label):
    return int.from_bytes(sha256(f"SITEHIT1950/{label}".encode()).digest()[:8], "big")


def clock(stage_deadline=None):
    now = awake()
    start = read(OUT / "START.json")
    stop = min(start["awake_deadline"], stage_deadline or float("inf"))
    free = shutil.disk_usage(ROOT).free
    if free < 6 * (1 << 30):
        raise RuntimeError(f"Disk floor reached: {free} bytes")
    if now >= stop:
        raise TimeoutError(f"Awake limit reached: {now:.3f} >= {stop:.3f}")
    return dict(utc=utc(), awake_seconds=round(now - start["start_awake_clock_estimate"], 3),
                remaining_awake_seconds=round(stop - now, 3), free_bytes=free)


def public_source(spec, deadline):
    wanted = spec["raw"]
    dest = WORK / f"pg{spec['id']}.txt"
    other = [ROOT.with_name("NoitaEyePuzzle" if i == 1 else f"NoitaEyePuzzle-lane{i}")
             for i in range(1, 16) if i != 2]
    matching = [dest, ROOT / wanted["path"], *(root / wanted["path"] for root in other)]
    for filename in matching:
        if filename.is_file() and filename.stat().st_size == wanted["bytes"]:
            raw = filename.read_bytes()
            if sha256(raw).hexdigest() == wanted["sha256"]:
                if not dest.exists():
                    dest.write_bytes(raw)
                return raw, "pinned local copy"
    book = spec["id"]
    urls = (spec["fetch_url"], f"https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt",
            f"https://www.gutenberg.org/files/{book}/{book}-0.txt")
    errors = []
    for url in urls:
        clock(deadline)
        try:
            with urlopen(Request(url, headers={"User-Agent": "Noita puzzle prose research"}),
                         timeout=15) as stream:
                raw = stream.read(wanted["bytes"] + 1)
        except OSError as error:
            errors.append(f"{url} {error}")
            continue
        if len(raw) == wanted["bytes"] and sha256(raw).hexdigest() == wanted["sha256"]:
            dest.write_bytes(raw)
            return raw, url
        errors.append(f"{url} edition bytes differ")
    raise RuntimeError(f"Exact public source PG{book} unavailable: {errors}")


def hit_marginals(plain, cipher, sites, move):
    """Joint reset matching with the planted motion and site membership fixed."""
    domains = [set(range(N)) for _ in range(N)]
    trigger_domains = [domain.copy() for domain in domains]
    for row, word in zip(cipher, plain, strict=True):
        pull = list(range(N))
        for glyph, label in zip(row, word, strict=True):
            domains[glyph].intersection_update(pull[p] for p in sites)
            eligible = sites[-1:] if label == A - 1 else sites[:-1]
            trigger_domains[glyph].intersection_update(pull[p] for p in eligible)
            advanced = pull[1:] + pull[:1]
            pull = [advanced[p] for p in move] if label == A - 1 else advanced

    def count_matchings(remaining):
        # The actual four domains contract to tiny connected components.
        work = [set(domain) for domain in remaining]
        while singletons := [d for d in work if len(d) == 1]:
            used = set.union(*singletons)
            if len(used) != len(singletons):
                return 0
            work = [d - used for d in work if len(d) != 1]
        if not work:
            return 1
        smallest = min(work, key=len)
        others = [d for d in work if d is not smallest]
        return sum(count_matchings([d - {pos} for d in others]) for pos in smallest)

    details = {}
    for label, support in (("site_only", domains), ("site_and_trigger", trigger_domains)):
        nmatch = count_matchings(support)
        assert nmatch
        details[label] = dict(reset_positions_per_glyph=list(map(len, support)),
                              exact_reset_permutations=nmatch,
                              exact_conditional_bits=log2(factorial(N)) - log2(nmatch))
    return details


def wrong_key_trial(cipher, label):
    paths = supply_positions(cipher)
    visited = Counter()
    actual_seed = seed(f"{label}/wrong-key")
    rng = Random(actual_seed)
    for _ in range(256):
        q, rows, sites = key("Separator16", rng.getrandbits(64), rng.getrandbits(64))
        readers = set(sites)
        # Visit the distinct nodes in chronological order using their exact
        # predecessors. Shared nodes must update all branches that reach them.
        after = {(): q}
        for count, (i, t) in enumerate(paths):
            prefix = tuple(cipher[i][:t])
            active = after[prefix]
            slot = active.index(cipher[i][t])
            if slot not in readers:
                break
            advanced = active[1:] + active[:1]
            after[(*prefix, cipher[i][t])] = (
                [advanced[p] for p in rows[-1]] if slot == sites[-1] else advanced)
        else:
            count = len(paths)
        visited[count] += 1
    return dict(seed=actual_seed, trials=256, hits_before_first_miss=dict(sorted(visited.items())),
                max_hits=max(visited), reached_all=visited[len(paths)])


def run():
    environment(WORK)
    deadline = read(OUT / "START.json")["intake_deadline"]
    begin = clock(deadline)
    write(OUT / "STAGE0_START.json", begin)
    plan = read(HIST / "PRACTICE_FREEZE.json")
    for item in plan["dependency_pins"]:
        verify(item)
    verify(plan["rank_table"])
    rank_source = ROOT / plan["rank_table"]["path"]
    ranks = read(rank_source)
    pinned_wires = {}
    draws = read(HIST / "PRACTICE_DRAWS.json")
    frame = read(ROOT / FRAME)["framing"]
    opening = [tuple(x) for x in frame["opening_pairs"]]
    recipe = practice_recipe(opening, frame["opening_tree"])
    recipe["A"] = A
    manifest = {}
    for label in CASES:
        clock(deadline)
        source = plan["book_pins"][label]
        raw, provenance = public_source(source, deadline)
        body = parse_body(raw.decode("utf-8-sig"))[1]
        assert len(body) == source["normalized_chars"]
        assert sha256(body.encode()).hexdigest() == source["normalized_sha256"]
        seeds = plan["seeds"][label]
        assert seeds == {purpose: original_seed(f"practice/{label}/{purpose}")
                         for purpose in ("source", "bank", "move", "shuffle")}
        plain, offsets = recipe["tree_source"](tokens(body[len(body)//4:3*len(body)//4]),
                                               seeds["source"], "P")
        q, rows, sites = key("Separator16", seeds["bank"], seeds["move"])
        cipher = encode(sites, q, rows, plain)
        assert list(map(len, cipher)) == frame["lengths"]
        assert prefix_lengths(plain) == prefix_lengths(cipher) == opening
        assert decrypt(cipher, q, rows, sites) == plain
        assert not any(map(adjacent_count, cipher))
        answer = dict(q=q, sites=sites, separator_row=rows[-1], plaintext=plain)
        answer_path = WORK / f"{label}-answer.json"
        write(answer_path, answer)
        assert answer_path.read_bytes() == (PRACTICE / f"{label}_opened_answer.json").read_bytes()
        verify(draws["plants"][label]["answer"], answer_path)
        assert offsets == draws["plants"][label]["plaintext_offsets"]
        positions = supply_positions(cipher)
        known = positions[:120]
        shuffled, attempts = shuffle_match(cipher, known, opening, seeds["shuffle"])
        assert attempts == draws["plants"][label]["shuffles_per_row"]
        assert all(Counter(a) == Counter(b) and adjacent_count(b) == 0 for a, b in zip(cipher, shuffled))
        assert prefix_lengths(shuffled) == opening
        controls = {"plant": cipher, "shuffle": shuffled}
        laws = {}
        for law in ("W4", "L1249"):
            move_seed = seed(f"{label}/{law}/rows")
            _, control_rows, control_sites = key(law, seeds["bank"], move_seed)
            assert sites == control_sites
            null = encode(sites, q, control_rows, plain)
            assert decrypt(null, q, control_rows, sites) == plain
            assert prefix_lengths(null) == opening and list(map(len, null)) == frame["lengths"]
            controls[law] = null
            laws[law] = dict(move_seed=move_seed, adjacent_counts=list(map(adjacent_count, null)))
            write(WORK / f"{label}-{law}-key.json", dict(q=q, sites=sites, rows=control_rows))
        files = {}
        for kind, glyphs in controls.items():
            crib = [[None] * len(row) for row in glyphs]
            chosen = known if kind in ("plant", "shuffle") else supply_positions(glyphs)[:120]
            for i, t in chosen:
                crib[i][t] = plain[i][t]
            dest = WORK / f"{label}-{kind}.json"
            write(dest, packet(N, A, 16, glyphs, crib))
            if kind in ("plant", "shuffle"):
                old_label = label if kind == "plant" else f"{label}-shuffle"
                old_file = PRACTICE / f"{old_label}_120/packet.json"
                assert dest.read_bytes() == old_file.read_bytes()
                tag = f"{old_label}_120"
                verify(draws["solve_inputs"][tag]["packet"], dest)
                original_wire = WORK / f"replay-1941-{tag}.txt"
                wire(original_wire, read(dest), ranks[label[:2].lower()])
                pinned_wires[tag] = verify(draws["solve_inputs"][tag]["wire"], original_wire)
            files[kind] = pin(dest)
        ntrees = len({tuple(row[:t + 1]) for row in cipher for t in range(len(row))})
        assert ntrees == len(positions)
        manifest[label] = dict(seeds=seeds, answer=pin(answer_path), packets=files,
                               source=dict(pin=pin(WORK / f"pg{source['id']}.txt"), provenance=provenance),
                               laws=laws, shuffle_attempts=attempts,
                               distinct_tree_cells=ntrees, physical_cells=sum(map(len, cipher)),
                               unit_site_hit_bits=log2(N / A),
                               independent_cell_site_hit_bits=ntrees * log2(N / A),
                               conditional_hit_counts=hit_marginals(plain, cipher, sites, rows[-1]),
                               wrong_key_trial=wrong_key_trial(cipher, label), replayed_messages=len(plain))
        print(f"{label} reproduced: {ntrees} cells, {manifest[label]['wrong_key_trial']['max_hits']} wrong-key hits max", flush=True)
    write(OUT / "STAGE0_WIRE.json", dict(status="PASS", checked=len(pinned_wires),
                                        finish=clock(deadline), wires=pinned_wires))
    write(OUT / "STAGE0.json", dict(status="PASS", start=begin, finish=clock(deadline),
                                   scope="four opened plant/answer and shuffle pins, no puzzle glyph input",
                                   rank_table=pin(rank_source), plans=pin(HIST / "PRACTICE_FREEZE.json"),
                                   plants=manifest))


if __name__ == "__main__":
    try:
        run()
    except Exception as error:
        write(OUT / "STAGE0_STOP.json", dict(status="FAIL", utc=utc(), error=repr(error)))
        raise
