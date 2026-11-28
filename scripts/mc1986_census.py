"""Enumerate support masks in fixed rank blocks, using only cs1984 root propagation."""

from collections import Counter
import json
import resource
from statistics import mean, median
import subprocess

from cs1984_cubes import CubePlan, pattern_key
from ft1578_runtime import ROOT, awake, pin, read, verify, write
from mc1986_run import (BINARY, CS, OUT, READER, WORK, begin, checkpoint, native, remaining)
from sb1982_pilot import plant
from sb1982_run import make_packet, prepare_branch
from ss1981_score import InconsistentOpening
from su1981_run import COMPILE, command, independently_replay, move_support, prepare

BLOCK, FRONTIER_CAP, CPU_CAP = 8, 256, 2400
DECKS = ("EN1", "FI1")
PILOT = (("EN1", "plant"), ("FI1", "plant"), ("EN1", "W4"), ("EN1", "shuffle"))
EXTRA_CONTROLS = (("EN1", "L1249"), ("EN1", "wrong"))
FREEZE = OUT / "FREEZE.json"


def mask(sites):
    return sum(1 << p for p in sites)


def site_list(bits, n):
    return [p for p in range(n) if bits >> p & 1]


def build(end):
    source = ROOT / verify(read(CS / "FREEZE.json")["source"])["path"]
    text = source.read_text()
    anchor = "    void run() {\n"
    assert text.count(anchor) == 1 and text.count("int main(int argc, char** argv)") == 1
    adapter = (ROOT / "scripts/mc1986_root.inc").read_text()
    copy = text.replace(anchor, adapter + anchor).split("int main(int argc, char** argv)")[0]
    (WORK / "mc1986_root_kernel.inc").write_text(copy)
    native([*COMPILE, "-I", WORK, ROOT / "scripts/mc1986_v1.cpp", "-o", BINARY], end)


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


def make_case(deck, kind, k, mode):
    original, answer = plant(deck, "plant" if kind == "wrong" else kind)
    words = answer["plaintext"]
    if kind == "wrong":
        from cc1976_followup import schedule_tree, wrong_all_bodies

        space = original["a"] - 1
        _, edits = wrong_all_bodies(schedule_tree(original, k),
                                   [tuple(x == space for x in row) for row in words],
                                   f"mc1986/{deck}")
        assert edits["bodies_edited_in_crib"]
        words = [row.copy() for row in words]
        for row, (source, dest) in zip(words, edits["moves"], strict=True):
            row[source], row[dest] = row[dest], row[source]
    packet, truth = make_packet(original["ciphertext"], words, original["n"], original["a"], 16, k, mode)
    return packet, truth if kind == "plant" else None, answer if kind == "plant" else None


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
                            newly_forced_in=(required & ~before).bit_count())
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
                independently_replay(packet, key)
                n = sum(map(len, packet["ciphertext"]))
                renamed = agreement(explicit_clues(packet), key, truth) if truth is not None else None
                witnesses.append(dict(support=terminal["support"], total=n,
                                      correct=renamed[0] if renamed is not None else None,
                                      reencrypted_messages=len(packet["ciphertext"])))
    assert len(witnesses) == row["keys"]
    return row | dict(blocks=blocks, witnesses=witnesses,
                      read=any(w["correct"] == w["total"] for w in witnesses))


def freeze(_):
    from mc1986_toys import validate
    from su1981_run import SH

    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    assert not FREEZE.exists()
    end = begin(1)
    build(end)
    cases = validate(end)
    checkpoint("TOYS", "PASS", cases=cases, toys=len(cases),
               keys=sum(case["oracle_keys"] for case in cases),
               legal_supports=sum(case["oracle_supports"] for case in cases),
               frontier_checks=sum(case["frontier_checks"] for case in cases))
    scripts = ("mc1986_v1.cpp", "mc1986_root.inc", "mc1986_run.py", "mc1986_census.py",
               "mc1986_toys.py", "cs1984_v1.cpp", "cs1984_cubes.py", "cs1984_toys.py",
               "sb1982_run.py", "sb1982_pilot.py", "sb1982_opening.py",
               "ss1981_score.py", "su1981_v1.cpp", "su1981_run.py", "su1981_toys.py",
               "ft1578_runtime.py", "cc1976_run.py", "cc1976_followup.py", "sf1965_run.py",
               "jl1966_cases.py", "bc1958_run.py", "bi1954_run.py", "ra1941_practice.py",
               "ra1941_model.py", "cz1760_packets.py", "nj1775_run.py", "cd1917_intake.py")
    inputs = read(SH / "STAGE0.json")["plants"]
    pins = [inputs[deck]["answer"] for deck in DECKS]
    pins.extend(inputs[deck]["packets"][kind] for deck, kind in (*PILOT, EXTRA_CONTROLS[0]))
    for spec in pins:
        verify(spec)
    write(FREEZE, dict(solver="mc1986-v1", root_kernel="cs1984-v1", reader="su1981-v1",
                       sources=[pin(ROOT / "scripts" / name) for name in scripts],
                       binaries=[pin(BINARY), pin(READER)], inputs=pins, validation=pin(OUT / "TOYS.json"),
                       rank="1984 family B in its space-zero gauge. Sort sites by descending expected "
                            "one-space endpoint touches, then ascending index. An inconsistent geometry "
                            "or spaces-only crib has no rank, so use the tied site-index order.",
                       block_size=BLOCK, frontier_cap=FRONTIER_CAP, deck_cpu_seconds=CPU_CAP,
                       root_rule="Census all masks in subset-bit order per carried state. Reject "
                                 "inherited membership contradictions and impossible cardinalities, "
                                 "then use one fresh cs1984 root without invoking search. Carry only "
                                 "its fixed-point required and possible membership bounds. Count a "
                                 "complete overflowing block while retaining only the first 256 "
                                 "states. No continuation after overflow.",
                       reader_rule="Invoke su1981-v1 separately once per unique complete support as "
                                   "it arrives. Use one mechanical witness, charge reader CPU to the "
                                   "same deck budget and independently re-encrypt every witnessed message.",
                       k=24, mode="pattern", pilot_cases=PILOT, extra_full_controls=EXTRA_CONTROLS,
                       pilot_rule="Two blocks, both controls keyless, and on at least one practice "
                                  "deck a complete second block with at most 64 survivors. Audit "
                                  "planted support only after sealing all native results.",
                       stage2_rule="Continue the same K24 pilot states on both practice decks and "
                                   "both pilot controls, charging pilot CPU. Add EN1 L1249 and EN1 "
                                   "wrong-crib controls. On a practice read, try both decks at K18 "
                                   "then K12 and one EN1 spaces-only K24 diagnostic. If both read "
                                   "at a common rung, push four fresh seed sets before drawing.",
                       success="A practice read is exact plaintext up to one crib-anchored naming "
                               "bijection with exact re-encryption. Opened feasibility only.",
                       worker_limit=1, launch_floor_gib=6))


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
    for paths in ("sources", "binaries", "inputs"):
        for spec in plan[paths]:
            verify(spec)
    verify(plan["validation"])


def tag_for(deck, kind, k, mode):
    return f"{deck}-{kind}-K{k}-{mode}"


def sealed_group(name, specs, end, blocks=None, resume=None, prior_k=None):
    runs, grading = {}, {}
    for deck, kind, k, mode in specs:
        tag = tag_for(deck, kind, k, mode)
        packet, truth, answer = make_case(deck, kind, k, mode)
        support = mask(move_support(pattern_key(answer, k, packet["a"] - 1)["separator_row"])) \
            if answer is not None else None
        grading[tag] = (truth, support)
        if awake() >= end:
            runs[tag] = (resume or {}).get(tag) or dict(
                status="AWAKE_CAP", blocks=[], terminal_reads=[], keys=0, cpu_seconds=0)
            continue
        if resume is not None and tag in resume:
            previous = resume[tag]
            census = Census(packet, WORK / "pilot" / tag, end)
            census.rows = previous["blocks"].copy()
            census.reads = {mask(row["support"]): row for row in previous["terminal_reads"]}
            census.charged = previous["cpu_seconds"]
            census.frontier = read(ROOT / verify(census.rows[-1]["frontier"])["path"]) if census.rows else []
            if previous["status"] not in ("COMPLETE", "PREFIX"):
                census.done = previous["status"]
        else:
            census = Census(packet, WORK / name.lower() / tag, end)
        runs[tag] = census.run(blocks)
        write(OUT / f"{name}_PROGRESS.json", runs)
    checkpoint(f"{name}_SEAL", "SEALED", cases=runs, prior_k=prior_k)
    rows = {tag: grade_case(row, *grading[tag]) for tag, row in runs.items()}
    progress = OUT / f"{name}_PROGRESS.json"
    if progress.exists():
        progress.unlink()
    return rows


def pilot(commit):
    end = begin(1)
    check_freeze(commit, end)
    rows = sealed_group("PILOT", [(d, kind, 24, "pattern") for d, kind in PILOT],
                        end, blocks=2)
    qualifying = [d for d in DECKS if (blocks := rows[tag_for(d, "plant", 24, "pattern")]["blocks"])
                  and len(blocks) == 2 and blocks[-1]["exact_count"] and blocks[-1]["survivors"] <= 64]
    controls = [rows[tag_for(d, kind, 24, "pattern")] for d, kind in PILOT if kind != "plant"]
    controls_keyless = all(row["keys"] == 0 and len(row["blocks"]) == 2
                           and row["blocks"][-1]["exact_count"] for row in controls)
    pilot_complete = all(len(row["blocks"]) == 2 and row["blocks"][-1]["exact_count"]
                         for row in rows.values())
    passed = bool(qualifying) and controls_keyless
    checkpoint("STAGE1", "GATE_PASS" if passed else "GATE_STOP",
               freeze_commit=commit, qualifying=qualifying, controls_keyless=controls_keyless,
               pilot_complete=pilot_complete, cases=rows)
    if not passed:
        checkpoint("STAGE2", "GATED", reason="Stage 1 power/control rule did not pass.")


def full(commit):
    assert read(OUT / "STAGE1.json")["status"] == "GATE_PASS"
    end = begin(2)
    check_freeze(commit, end)
    specs = [(d, kind, 24, "pattern") for d, kind in (*PILOT, *EXTRA_CONTROLS)]
    pilot_rows = read(OUT / "STAGE1.json")["cases"]
    rows = sealed_group("K24", specs, end, resume=pilot_rows)
    controls_keyless = all(rows[tag_for(d, kind, 24, "pattern")]["keys"] == 0
                           for d, kind in (*PILOT, *EXTRA_CONTROLS) if kind != "plant")
    practice_reads = [deck for deck in DECKS if rows[tag_for(deck, "plant", 24, "pattern")]["read"]]
    ladder, diagnostic, lowest = {}, {}, 24 if len(practice_reads) == 2 else None
    if practice_reads:
        for k in (18, 12):
            cases = sealed_group(f"K{k}", [(deck, "plant", k, "pattern") for deck in DECKS],
                                 end, prior_k=24)
            ladder[k] = cases
            if all(case["read"] for case in cases.values()):
                lowest = k
        diagnostic = sealed_group("SPACES", [("EN1", "plant", 24, "spaces")], end)
    checkpoint("STAGE2", "FRESH_PENDING" if lowest is not None else "DONE",
               freeze_commit=commit, cases=rows, practice_reads=practice_reads, ladder=ladder,
               spaces=diagnostic, lowest_both_read=lowest, controls_keyless=controls_keyless)


def fresh_plan(_):
    from secrets import randbits
    from ra1941_practice import FRAME
    from ss1981_run import FRESH, PRACTICE, SH

    end = begin(2)
    stage = read(OUT / "STAGE2.json")
    assert stage["status"] == "FRESH_PENDING"
    book_pins = read(PRACTICE / "PRACTICE_FREEZE.json")["book_pins"]
    books = {tag: verify(book_pins[tag]["raw"], SH / "generated" / f"pg{book_pins[tag]['id']}.txt")
             for tag in FRESH}
    remaining(end)
    write(OUT / "FRESH_FREEZE.json", dict(k=stage["lowest_both_read"], books=books,
          normalized={tag: book_pins[tag]["normalized_sha256"] for tag in FRESH},
          framing=pin(ROOT / FRAME), stage2=pin(OUT / "STAGE2.json"),
          seeds={tag: {field: randbits(64) for field in ("source", "bank", "move")} for tag in FRESH}))


def fresh(commit):
    from hashlib import sha256
    from ra1941_practice import A, N, encode, key, parse_body, practice_recipe, prefix_lengths, tokens

    end = begin(2)
    plan_path = OUT / "FRESH_FREEZE.json"
    published(plan_path, commit, end)
    plan = read(plan_path)
    verify(plan["stage2"])
    frame = read(ROOT / verify(plan["framing"])["path"])["framing"]
    openings = [tuple(row) for row in frame["opening_pairs"]]
    recipe = practice_recipe(openings, frame["opening_tree"])
    recipe["A"] = A
    cases, truths = {}, {}
    used_sources, used_resets = set(), set()
    for tag, seeds in plan["seeds"].items():
        if awake() >= end:
            cases[tag] = dict(status="AWAKE_CAP", blocks=[], terminal_reads=[], keys=0, cpu_seconds=0)
            truths[tag] = (None, None)
            continue
        book = ROOT / verify(plan["books"][tag])["path"]
        body = parse_body(book.read_text(encoding="utf-8-sig"))[1]
        assert sha256(body.encode()).hexdigest() == plan["normalized"][tag]
        words, offsets = recipe["tree_source"](tokens(body[len(body)//4:3*len(body)//4]),
                                                seeds["source"], "P")
        reset, moves, sites = key("Separator16", seeds["bank"], seeds["move"])
        source_id, reset_id = tuple(map(tuple, words)), tuple(reset)
        assert source_id not in used_sources and reset_id not in used_resets
        used_sources.add(source_id)
        used_resets.add(reset_id)
        cipher = encode(sites, reset, moves, words)
        assert list(map(len, cipher)) == frame["lengths"]
        assert prefix_lengths(words) == prefix_lengths(cipher) == openings
        k = plan["k"]
        packet, truth = make_packet(cipher, words, N, A, 16, k, "pattern")
        answer = dict(q=reset, separator_row=moves[-1], sites=sites, plaintext=words)
        support = mask(move_support(pattern_key(answer, k, A - 1)["separator_row"]))
        truths[tag] = (truth, support)
        cases[tag] = Census(packet, WORK / "fresh" / tag, end).run() | dict(offsets=offsets)
    checkpoint("FRESH_SEAL", "SEALED", cases=cases, freeze_commit=commit)
    cases = {tag: grade_case(row, *truths[tag]) for tag, row in cases.items()}
    checkpoint("FRESH", "DONE", cases=cases, reads=sum(row["read"] for row in cases.values()),
               k=plan["k"], freeze_commit=commit, opened_feasibility_only=True)


def close(_):
    stage = read(OUT / "STAGE2.json")
    begin(3)
    checkpoint("STAGE3", "CHECKED", stage2=stage["status"] if stage else "NOT_REACHED")
