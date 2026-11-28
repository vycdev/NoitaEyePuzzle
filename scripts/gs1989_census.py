"""Enumerate guarded support masks in fixed rank blocks and replay complete supports."""

from collections import Counter
import json
import resource
from statistics import mean, median
import subprocess

from cs1984_cubes import CubePlan
from ft1578_runtime import ROOT, awake, pin, read, verify, write
from gs1989_build import BINARY, READER, build
from gs1989_run import ARCHIVE, OUT, WORK, begin, checkpoint, native, remaining
from sb1982_run import prepare_branch
from ss1981_score import InconsistentOpening
from su1981_run import command, independently_replay, prepare

BLOCK, FRONTIER_CAP, CPU_CAP = 8, 256, 2400
DECKS = ("EN1", "FI1")
PILOT = (("EN1", "plant"), ("FI1", "plant"), ("EN1", "W4"), ("EN1", "shuffle"))
EXTRA_CONTROLS = (("EN1", "L1249"), ("EN1", "wrong"), ("EN1", "unguarded"), ("FI1", "unguarded"))
FREEZE = OUT / "FREEZE.json"


def mask(sites):
    return sum(1 << p for p in sites)


def site_list(bits, n):
    return [p for p in range(n) if bits >> p & 1]


def rank(packet):
    if any(x == -2 for row in packet["crib"] for x in row):
        return list(range(packet["n"])), "Spaces-only diagnostic, all sites tied"
    try:
        return CubePlan(packet).cards, None
    except InconsistentOpening as error:
        return list(range(packet["n"])), str(error)


def root_outcomes(path):
    with path.open() as stream:
        for line in stream:
            if not line.endswith("\n"):  # A hard awake stop can cut the final buffered row.
                return
            status, *values = line.split()
            if status == "CPU":
                return
            node, inside, outside, required, possible = map(int, values[:5])
            yield status, node, inside, outside, required, possible, float(values[5])


def child_cpu():
    stats = resource.getrusage(resource.RUSAGE_CHILDREN)
    return stats.ru_utime + stats.ru_stime


def terminal_read(packet, support, folder, cpu_cap, end, key_limit):
    conditioned = packet | {"support": site_list(support, packet["n"])}
    del conditioned["support_in"], conditioned["support_out"]
    paths = prepare(folder, conditioned)
    usage = child_cpu()
    with paths["errors"].open("w") as errors:
        native(command(READER, paths, cpu_cap, end, key_limit), end, stderr=errors)
    spent = child_cpu() - usage
    return paths, read(paths["receipt"]), spent


class Census:
    def __init__(self, packet, folder, end, block_size=BLOCK, key_limit=1, cpu_cap=CPU_CAP):
        self.packet, self.folder, self.end = packet, folder, end
        self.n, self.width = packet["n"], packet["width"]
        self.universe = (1 << self.n) - 1
        self.order, self.rank_note = rank(packet)
        self.blocks = [self.order[i:i + block_size] for i in range(0, self.n, block_size)]
        self.frontier = [(0, self.universe)]
        self.rows, self.reads = [], {}
        self.charged = 0.0
        self.key_limit, self.cpu_cap = key_limit, cpu_cap
        self.done = None
        self.paths = prepare_branch(folder, packet | {
            "sites": [-1] * (packet["a"] - 1) + [0],
            "support_in": [], "support_out": [],
        })
        self.packet = read(self.paths["input"])
        self.rank_path = folder / "rank.json"
        write(self.rank_path, {"order": self.order, "blocks": self.blocks, "note": self.rank_note})

    def requests(self, block, path):
        block_mask = mask(block)
        choices = [0]
        for site in block:
            choices += [choice | (1 << site) for choice in choices]
        sent = 0
        with path.open("w") as stream:
            for required, possible in self.frontier:
                fixed_outside = self.universe ^ possible
                for inside in choices:
                    outside = block_mask ^ inside
                    if inside & fixed_outside or outside & required:
                        continue
                    new_required, new_outside = required | inside, fixed_outside | outside
                    if new_required.bit_count() > self.width or self.n - new_outside.bit_count() < self.width:
                        continue
                    stream.write(f"{new_required} {new_outside}\n")
                    sent += 1
        return sent

    def step(self, number):
        remaining(self.end)
        block = self.blocks[number - 1]
        requests = self.folder / f"block-{number}-masks.txt"
        outcomes = self.folder / f"block-{number}-roots.txt"
        total = len(self.frontier) * (1 << len(block))
        sent = self.requests(block, requests)
        spent, timed_out = 0.0, False
        if sent:
            usage = child_cpu()
            try:
                native([BINARY, self.paths["wire"], requests, outcomes,
                        self.cpu_cap - self.charged, self.end], self.end)
            except subprocess.TimeoutExpired:
                timed_out = True
            spent = child_cpu() - usage
        else:
            outcomes.write_text("")
        self.charged += spent
        requests.unlink()
        next_frontier, calls, times = [], Counter(), []
        totals, additions, exclusions, node_counts = Counter(), Counter(), Counter(), Counter()
        survivor_count = 0
        common_in = common_out = self.universe
        if outcomes.exists():
            for status, nodes, before, excluded, required, possible, seconds in root_outcomes(outcomes):
                assert nodes in (0, 1)
                node_counts[nodes] += 1
                times.append(seconds)
                calls[status] += 1
                if status != "S":
                    continue
                assert nodes == 1 and not (before & ~required or excluded & possible)
                assert not required & ~possible and required.bit_count() <= self.width <= possible.bit_count()
                if required.bit_count() == self.width:
                    possible = required
                assert (required | (self.universe ^ possible)) & mask(block) == mask(block)
                totals[required.bit_count()] += 1
                additions[(required & ~before).bit_count()] += 1
                exclusions[((self.universe ^ possible) & ~excluded).bit_count()] += 1
                common_in &= required
                common_out &= self.universe ^ possible
                survivor_count += 1
                if len(next_frontier) < FRONTIER_CAP:
                    next_frontier.append((required, possible))
        assert len(set(next_frontier)) == len(next_frontier)
        completed = not timed_out and not calls["C"] and sum(calls.values()) == sent
        if not completed:
            self.done = "AWAKE_CAP" if timed_out or awake() >= self.end else "CPU_CAP"
        elif survivor_count > FRONTIER_CAP:
            self.done = "FRONTIER_CAP"
        frontier_file = self.folder / f"frontier-{number}.json"
        write(frontier_file, next_frontier)
        row = dict(block=number, sites=block, masks=total, parent_or_cardinality_rejects=total - sent,
                   root_calls=sum(calls.values()), root_rejects=calls["R"], root_capped=calls["C"],
                   root_node_histogram=dict(node_counts),
                   root_call_cpu_mean=mean(times) if times else None,
                   root_call_cpu_median=median(times) if times else None,
                   root_call_cpu_total=sum(times), child_cpu_seconds=spent,
                   survivors=survivor_count, exact_count=completed, carried=len(next_frontier),
                   common_required_sites=site_list(common_in, self.n) if completed and survivor_count else [],
                   common_excluded_sites=site_list(common_out, self.n) if completed and survivor_count else [],
                   required_in_histogram=dict(totals), newly_forced_in_histogram=dict(additions),
                   newly_forced_out_histogram=dict(exclusions), frontier=pin(frontier_file),
                   root_outcomes=pin(outcomes) if outcomes.exists() else None)
        self.frontier = next_frontier
        self.rows.append(row)
        write(self.folder / "blocks.json", self.rows)
        print(f"{self.folder.name} block {number}: {survivor_count}/{total} survive, "
              f"{spent:.3f} CPU s", flush=True)

    def read_supports(self):
        for required, _ in self.frontier:
            if required.bit_count() != self.width or required in self.reads:
                continue
            left = self.cpu_cap - self.charged
            if left <= 0 or awake() >= self.end:
                self.done = "CPU_CAP" if left <= 0 else "AWAKE_CAP"
                return
            folder = self.folder / f"support-{required:x}"
            try:
                paths, status, spent = terminal_read(self.packet, required, folder, left,
                                                     self.end, self.key_limit)
            except subprocess.TimeoutExpired:
                self.done = "AWAKE_CAP"
                return
            self.charged += spent
            self.reads[required] = dict(support=site_list(required, self.n),
                                       solver=status["status"], keys=status["mechanical_keys"],
                                       nodes=status["nodes"], cpu_seconds=spent, files={
                                           name: pin(paths[name]) for name in ("input", "keys", "receipt")})
            if status["status"] == "CAPPED":
                self.done = "AWAKE_CAP" if status["cap_reason"] == "AWAKE" else "CPU_CAP"
                return

    def run(self, blocks=None):
        for number in range(len(self.rows) + 1, (blocks or len(self.blocks)) + 1):
            if self.done is not None:
                break
            if awake() >= self.end or self.charged >= self.cpu_cap:
                self.done = "AWAKE_CAP" if awake() >= self.end else "CPU_CAP"
                break
            self.step(number)
            if self.done not in ("AWAKE_CAP", "CPU_CAP"):
                self.read_supports()
        return dict(status=self.done or ("COMPLETE" if len(self.rows) == len(self.blocks) else "PREFIX"),
                    rank=pin(self.rank_path), input=pin(self.paths["input"]), wire=pin(self.paths["wire"]),
                    blocks=list(self.rows), terminal_reads=list(self.reads.values()),
                    keys=sum(row["keys"] for row in self.reads.values()), cpu_seconds=self.charged)


def replay_guarded(packet, key):
    from gs1989_plants import allowed_sites

    independently_replay(packet, key)
    assert set(packet["support"]) <= set(allowed_sites(packet["n"], key["sites"]))


def grade_case(row, truth, support):
    from cc1976_run import explicit_clues
    from sf1965_run import agreement

    blocks = []
    for block in row["blocks"]:
        best = None
        if support is not None and block["root_outcomes"] is not None:
            source = ROOT / verify(block["root_outcomes"])["path"]
            compatible = [(required, possible, before) for status, _, before, _, required, possible, _
                          in root_outcomes(source) if status == "S"
                          and not (required & ~support or support & ~possible)]
            assert len(compatible) <= 1
            if compatible:
                required, possible, before = compatible[0]
                best = dict(required_in=required.bit_count(), possible_in=possible.bit_count(),
                            newly_forced_in=(required & ~before).bit_count(),
                            retained=[required, possible] in read(ROOT / block["frontier"]["path"]))
            if block["exact_count"]:
                assert best is not None, ("Lost planted support", block["block"], row["input"])
        blocks.append(block | {"planted_state": best})
    witnesses = []
    for terminal in row["terminal_reads"]:
        packet = read(ROOT / verify(terminal["files"]["input"])["path"])
        key_path = ROOT / verify(terminal["files"]["keys"])["path"]
        with key_path.open() as stream:
            for line in stream:
                key = json.loads(line)
                replay_guarded(packet, key)
                n = sum(map(len, packet["ciphertext"]))
                renamed = agreement(explicit_clues(packet), key, truth) if truth is not None else None
                witnesses.append(dict(support=terminal["support"], total=n,
                                      correct=renamed[0] if renamed is not None else None,
                                      reencrypted_messages=len(packet["ciphertext"])))
    assert len(witnesses) == row["keys"]
    return row | dict(blocks=blocks, witnesses=witnesses,
                      read=any(w["correct"] == w["total"] for w in witnesses))



def freeze(_):
    from gs1989_plants import PR_PATHS
    from gs1989_toys import validate
    from su1981_run import SH

    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    assert not FREEZE.exists()
    end = begin(1)
    binaries = build(end)
    toys = validate(end)
    checkpoint("TOYS", "PASS", cases=toys, guarded=16, unguarded=4,
               recovered_keys=sum(row["keys"] for row in toys),
               frontier_checks=sum(row["frontier_checks"] for row in toys))
    originals = read(SH / "STAGE0.json")["plants"]
    input_pins = [originals[deck]["answer"] for deck in DECKS]
    input_pins += [originals[deck]["packets"]["plant"] for deck in DECKS]
    input_pins.append(originals["EN1"]["packets"]["L1249"])
    scripts = ("gs1989_build.py", "gs1989_census.py", "gs1989_guard.inc", "gs1989_plants.py",
               "gs1989_run.py", "gs1989_toys.py", "gs1989_v1.cpp")
    inherited = read(ARCHIVE / "FREEZE.json")["sources"]
    write(FREEZE, dict(
        solver="gs1989-v1", reader="gs1989-reader-v1", stage0=pin(OUT / "STAGE0.json"),
        toy_oracle=pin(OUT / "TOYS.json"), binaries=binaries[:2], build_products=binaries[2:],
        sources=[pin(ROOT / "scripts" / name) for name in scripts],
        inherited_sources=inherited, checker_sources=[pin(path) for path in PR_PATHS], synthetic_input_pins=input_pins,
        seeds={"EN1": {"bank": 19891101, "move": 19891102},
               "FI1": {"bank": 19891111, "move": 19891112},
               "W4": {"bank": 19891121, "move": 19891122},
               "shuffle": {"bank": 19891131, "move": 19891132, "shuffle": 19891133}},
        toy_seeds=list(range(19890000, 19890020)),
        crib={"length_per_message": 24, "mode": "pattern"}, block_size=BLOCK, frontier_cap=FRONTIER_CAP,
        deck_cpu_seconds=CPU_CAP, native_workers=1, total_solver_processes=2, min_free_gib=6,
        model="Read, advance deck left by one, then use a uniform 16-card derangement only for space. "
              "Draw its support uniformly from the 29 sites outside the 27 non-adjacent readers and their successors.",
        guard="A required moved site excludes itself and its predecessor from every reader domain. "
              "Required readers exclude themselves and successors from possible support. Run the clauses "
              "around bridge propagation each root round and restrict the terminal reader identically.",
        rank="Use step 1986's ranked B8 site order unchanged, including sites the guard can later rule out. "
             "Rank by expected one-space endpoint touches, with site index ties. Spaces-only or inconsistent geometry uses site order.",
        root_rule="Enumerate all subset-bit masks of each fixed rank block. Apply inherited and width skips, "
                  "then one root propagation call per mask. Carry fixed-point support bounds only. "
                  "Count a full overflowing block and keep its first 256 survivors, then stop.",
        read_rule="One mechanical key per complete carried support, charging each native read to the same deck budget. "
                  "Independently check the guard and re-encrypt every witnessed message. Opened practice reads require complete text "
                  "agreement under one crib-anchored relabeling. Controls must return no keys in the pilot.",
        pilot={"cases": PILOT, "blocks": 2, "gate": "At least one practice deck completes block 2 with at most 64 survivors. "
               "Both controls produce no keys. Report any incomplete counts as lower bounds."},
        control_rule="W4 uses capped ordinary rows with the no-double filter and a guarded width-four space row. "
                     "Glyph shuffle uses a separately drawn guarded English deck and keeps every opening cell and per-body "
                     "multiset and double count. The other controls are step 1950 L1249, a wrong space schedule on guarded EN, "
                     "and step 1986's unguarded EN1 and FI1 decks.",
        ladder={"full_controls": (*PILOT[2:], *EXTRA_CONTROLS), "pattern_k": [24, 18, 12],
                "rule": "Continue the carried K24 states with pilot CPU charged. If any practice deck reads, try both at "
                        "K18 and K12. Use spaces-only on both at the lowest pattern K that read and draw two English plus two "
                        "Finnish fresh opened practice plants there, with seeds pushed before drawing."},
        eyes_accessed=False, owner_recovery_gate_credit=False))
    checkpoint("FREEZE_READY", "READY", freeze=pin(FREEZE))


def published(path, commit, end):
    relative = str(path.relative_to(ROOT))
    assert commit
    native(["git", "diff", "--exit-code", commit, "--", relative], end)
    native(["git", "cat-file", "-e", f"{commit}:{relative}"], end)
    native(["git", "fetch", "origin", "main"], min(end, awake() + 90))
    native(["git", "merge-base", "--is-ancestor", commit, "FETCH_HEAD"], end)


def check_freeze(commit, end):
    published(FREEZE, commit, end)
    plan = read(FREEZE)
    for field in ("sources", "inherited_sources", "checker_sources", "binaries", "synthetic_input_pins"):
        for entry in plan[field]:
            verify(entry)
    verify(plan["toy_oracle"])
    return plan


def tag_for(deck, kind, k, mode):
    return f"{deck}-{kind}-K{k}-{mode}"


def run_group(name, specs, plan, end, blocks=None, previous=None):
    from gs1989_plants import prepare_case

    cases, expected = {}, {}
    for deck, kind, k, mode in specs:
        tag = tag_for(deck, kind, k, mode)
        initial = previous.get(tag) if previous is not None else None
        if awake() >= end:
            cases[tag] = dict(initial or {}, status="AWAKE_CAP")
            continue
        packet, truth, support, info = prepare_case(deck, kind, k, mode, plan["seeds"])
        expected[tag] = (truth, mask(support) if support is not None else None)
        folder = WORK / ("pilot" if initial is not None else name.lower()) / tag
        census = Census(packet, folder, end)
        if initial is not None:
            census.rows = initial["blocks"].copy()
            census.reads = {mask(row["support"]): row for row in initial["terminal_reads"]}
            census.charged = initial["cpu_seconds"]
            if census.rows:
                census.frontier = read(ROOT / verify(census.rows[-1]["frontier"])["path"])
            if initial["status"] not in ("COMPLETE", "PREFIX"):
                census.done = initial["status"]
        cases[tag] = census.run(blocks) | info
        write(WORK / f"{name}_PROGRESS.json", cases)
    checkpoint(f"{name}_SEAL", "SEALED", cases=cases)
    return {tag: grade_case(row, *expected[tag]) if tag in expected else
            dict(blocks=[], keys=0, read=False, cpu_seconds=0) | row for tag, row in cases.items()}


def pilot(commit):
    end = begin(1)
    plan = check_freeze(commit, end)
    cases = run_group("PILOT", [(deck, kind, 24, "pattern") for deck, kind in PILOT], plan, end, blocks=2)
    def qualifies(row):
        return len(row["blocks"]) == 2 and row["blocks"][1]["exact_count"] and row["blocks"][1]["survivors"] <= 64

    passing_decks = [deck for deck in DECKS if qualifies(cases[tag_for(deck, "plant", 24, "pattern")])]
    controls_keyless = all(not cases[tag_for(deck, kind, 24, "pattern")]["keys"] for deck, kind in PILOT[2:])
    passed = bool(passing_decks) and controls_keyless
    checkpoint("STAGE1", "GATE_PASS" if passed else "GATE_STOP", freeze_commit=commit,
               qualifying_decks=passing_decks, controls_keyless=controls_keyless, cases=cases)
    if not passed:
        checkpoint("STAGE2", "GATED", reason="The frozen pilot gate did not pass.")


def full(commit):
    pilot_receipt = read(OUT / "STAGE1.json")
    assert pilot_receipt["status"] == "GATE_PASS"
    end = begin(2)
    plan = check_freeze(commit, end)
    k24 = run_group("K24", [(deck, kind, 24, "pattern") for deck, kind in (*PILOT, *EXTRA_CONTROLS)],
                    plan, end, previous=pilot_receipt["cases"])
    pattern = {24: {deck: k24[tag_for(deck, "plant", 24, "pattern")] for deck in DECKS}}
    lowest, spaces = None, {}
    if any(row["read"] for row in pattern[24].values()):
        lowest = 24
        for k in (18, 12):
            pattern[k] = run_group(f"K{k}", [(deck, "plant", k, "pattern") for deck in DECKS], plan, end)
            if any(row["read"] for row in pattern[k].values()):
                lowest = k
        spaces = run_group("SPACES", [(deck, "plant", lowest, "spaces") for deck in DECKS], plan, end)
    checkpoint("STAGE2", "FRESH_PENDING" if lowest is not None else "DONE", freeze_commit=commit,
               cases=k24, pattern=pattern, spaces=spaces, lowest_pattern_k=lowest)


def fresh_plan(_):
    from ra1941_practice import FRAME
    from ss1981_run import FRESH, PRACTICE, SH

    stage = read(OUT / "STAGE2.json")
    assert stage["status"] == "FRESH_PENDING"
    remaining(begin(2))
    specs = read(PRACTICE / "PRACTICE_FREEZE.json")["book_pins"]
    books = {tag: verify(specs[tag]["raw"], SH / "generated" / f"pg{specs[tag]['id']}.txt") for tag in FRESH}
    seed_names = ("source", "bank", "move")
    write(OUT / "FRESH_FREEZE.json", dict(stage2=pin(OUT / "STAGE2.json"), k=stage["lowest_pattern_k"],
          framing=pin(ROOT / FRAME), books=books,
          normalized={tag: specs[tag]["normalized_sha256"] for tag in FRESH},
          seeds={tag: {name: 19892000 + 10 * i + j for j, name in enumerate(seed_names)}
                 for i, tag in enumerate(FRESH)}, opened_feasibility_only=True))


def fresh(commit):
    from gs1989_plants import encode_guarded, fresh_source, normalized_support
    from ra1941_model import A, N
    from sb1982_run import make_packet

    end = begin(2)
    plan_path = OUT / "FRESH_FREEZE.json"
    published(plan_path, commit, end)
    plan = read(plan_path)
    verify(plan["stage2"])
    cases, expected = {}, {}
    texts = set()
    for tag, seeds in plan["seeds"].items():
        if awake() >= end:
            cases[tag] = dict(status="AWAKE_CAP", blocks=[], keys=0, read=False, cpu_seconds=0)
            continue
        words, offsets = fresh_source(plan, tag)
        text = tuple(map(tuple, words))
        assert text not in texts
        texts.add(text)
        cipher, answer, forks = encode_guarded(words, seeds)
        k = plan["k"]
        packet, truth = make_packet(cipher, words, N, A, 16, k, "pattern")
        expected[tag] = (truth, mask(normalized_support(answer, k, "pattern")))
        cases[tag] = Census(packet, WORK / "fresh" / tag, end).run() | dict(offsets=offsets, guard_checker_forks=forks)
    checkpoint("FRESH_SEAL", "SEALED", cases=cases)
    cases.update({tag: grade_case(cases[tag], *truth) for tag, truth in expected.items()})
    checkpoint("FRESH", "DONE", cases=cases, reads=sum(row["read"] for row in cases.values()),
               k=plan["k"], freeze_commit=commit, opened_feasibility_only=True)


def close(_):
    remaining(begin(3))
    from shutil import rmtree

    keep_names = {"cs1984-v1", "mc1986-v1", "sb1982-v1", "su1981-v1", "gs1989-v1", "gs1989-reader-v1"}
    retained, removed = [], 0
    for path in sorted(WORK.rglob("*")):
        if not path.is_file():
            continue
        if (path.parent == WORK and path.name in keep_names) or path.name.startswith("frontier-") or (
                path.name == "keys.jsonl" and path.stat().st_size):
            retained.append(pin(path))
        else:
            removed += path.stat().st_size
            path.unlink()
    for path in sorted(WORK.rglob("*"), reverse=True):
        if path.is_dir() and not any(path.iterdir()):
            path.rmdir()
    cache = WORK / "cache"
    if cache.exists():
        rmtree(cache)
    write(OUT / "RETAINED.json", dict(files=retained, retained_bytes=sum(row["bytes"] for row in retained),
          removed_bytes=removed, rule="Replay binaries, carried frontiers and nonempty puzzle witnesses."))
    stage2 = read(OUT / "STAGE2.json")
    checkpoint("STAGE3", "CHECKED", stage2=stage2["status"] if stage2 else "UNREACHED",
               retained=pin(OUT / "RETAINED.json"))
