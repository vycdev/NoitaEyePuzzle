"""Run the move-supplied, propagation-only Separator practice search."""

from collections import Counter
from hashlib import sha256
from itertools import accumulate, pairwise, permutations
from pathlib import Path
from random import Random
import subprocess
import sys
from time import process_time, sleep

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write

OUT = ROOT / "results/propfirst_2047_20261128"
WORK = OUT / "generated"
BUILD = WORK / "build"
START = read(OUT / "START.json")
HARD = START["start_awake"] + START["awake_cap_s"]
DEADLINE = HARD - 180
OLD = ROOT / "results/fliprefute_2044_20261128"
DECK_RUNG = ROOT / "results/deckrung_2039_20261128"
CO = ROOT / "results/cipheronly_2000_20261128"
TAGS = ("en1", "en2", "fi1", "fi2")
ORDERS = ("body", "fail-first")
MAX_NODES = 2**64 - 1
DIAG_NODES = 2_000_000
ORDER_CPU, DEV_CPU, DIAG_CPU, PANEL_CPU = 120, 600, 20, 1200

if __name__ == "__main__":
    environment(WORK / "tmp")

from fr2044_run import (COMPILE, clauses_for, flip, limited_source, one_per_stratum,
                        stats, summarize_subtrees, violated, wire)
from fr2044_run import archive as old_archive
from cz1759_model import prefix_lengths
from dr2012_model import (N, SPACE, corpus, draw, encrypt, make_factory, make_key,
                          replay as named_replay, shuffle_control, split, support, trace, w4_control)
from fs1883_geometry import scan
from sp2027_model import MAX_WORD, Schedule, edges, ends_for, prefix_edges
from sz1996_practice import GEOMETRY
from wb2008_model import encode as literal_encode
from wb2008_model import replay as bank_replay


def seed(label):
    return int.from_bytes(sha256(f"propfirst-2047/v1/{label}".encode()).digest()[:8], "big")


def check():
    if awake() >= DEADLINE:
        raise TimeoutError("Measured awake budget reached the closeout reserve")


def checkpoint(label, **fields):
    doc = dict(utc=utc(), awake_s=round(awake() - START["start_awake"], 3), **fields)
    write(OUT / f"{label}.json", doc)
    print(label, doc.get("status"), doc["awake_s"], flush=True)
    return doc


def begin(label):
    check()
    checkpoint(label + "_START", status="RUNNING")


def execute(command, data=None):
    check()
    child = subprocess.run(command, input=data, text=True, capture_output=True,
                           timeout=max(0.01, HARD - awake()), cwd=ROOT)
    if child.returncode:
        raise RuntimeError(f"{command[0]} returned {child.returncode}: {child.stderr}")
    return child.stdout.splitlines()


def build():
    frozen = read(OLD / "FREEZE.json")
    history = {}
    for name in ("rg2039_deck.cpp", "sd2019_v1.cpp", "sd2019_wb.cpp", "fr2044_dfs.cpp"):
        path = ROOT / "scripts" / name
        old = subprocess.check_output(["git", "show", f"49938d9e8:scripts/{name}"], cwd=ROOT)
        assert path.read_bytes() == old
        history[name] = pin(path)
    verify(frozen["dfs_source"])
    verify(frozen["source"])
    source = ROOT / "scripts/rg2039_deck.cpp"
    derived = BUILD / "fr2044_deck_limited.cpp"
    derived.write_text(limited_source(source.read_text()))
    verify(frozen["build"][derived.name], derived)
    includes = ["-I", BUILD, "-I", ROOT / "scripts"]
    prior = {"rg2039-deck": (source, []),
             "fr2044-dfs": (ROOT / "scripts/fr2044_dfs.cpp", includes)}
    toy = ["-DWB_CARDS=6", "-DWB_READERS=2"]
    for name, (src, flags) in prior.items():
        for suffix, defines in (("", []), ("-toy", toy)):
            path = BUILD / (name + suffix)
            execute([*COMPILE, *defines, *flags, src, "-o", path])
            verify(frozen["build"][path.name], path)
    builds = {}
    for suffix, defines in (("", []), ("-toy", toy)):
        path = BUILD / ("pp2047-v1" + suffix)
        execute([*COMPILE, *defines, *includes, ROOT / "scripts/pp2047_search.cpp", "-o", path])
        builds[path.name] = pin(path)
    return dict(historical_binaries={name: pin(BUILD / name) for name in frozen["build"]},
                historical_sources=history, builds=builds)


def header(layout):
    groups, clauses = layout["flat_groups"], layout["clauses"]
    return wire([[DEADLINE], [len(layout["glyphs"]), 0],
                 *([len(row), *row] for row in layout["glyphs"]), layout["move"],
                 [len(groups), len(clauses)], *([len(g), *g] for g in groups),
                 *([len(c), *c] for c in clauses)])


def query(kind, label, horizon, order, cap, nodes=MAX_NODES, prefix=()):
    return [kind, label, horizon, int(order == "fail-first"), cap, nodes,
            "".join(map(str, prefix)) or "-"]


def decode_result(line, root=0):
    tag, label, *fields = line.split()
    assert tag == "result"
    fields, (capped, found, cpu, partial) = fields[:-4], fields[-4:]
    names = ("nodes", "propagation_calls", "no_deck", "word_dead", "deck_nodes", "leaves",
             "leaf_no_deck", "ambiguous", "unresolved_terminal_nodes",
             "compatible_terminal_nodes", "deepest_test", "deepest_live")
    result = dict(zip(names, map(int, fields), strict=True))
    result.update(capped=bool(int(capped)), found=bool(int(found)), cpu_s=float(cpu),
                  deepest_assignment=partial, depth_tested=result["deepest_test"] - root,
                  depth_live=None if result["deepest_live"] < root else result["deepest_live"] - root)
    result["completed"] = not result["capped"] and not result["unresolved_terminal_nodes"]
    result["extinct"] = result["completed"] and result["compatible_terminal_nodes"] == 0
    result["nodes_per_cpu_s"] = result["nodes"] / result["cpu_s"] if result["cpu_s"] else None
    return label, result


def fit_replay(layout, deck, bits):
    glyphs, move = layout["glyphs"], layout["move"]
    assert sorted(deck) == list(range(len(move)))
    flags = [-1] * sum(map(len, glyphs))
    for group, flag in zip(layout["flat_groups"], map(int, bits), strict=True):
        for cell in group:
            flags[cell] = flag
    count = 2 if len(move) == 6 else 27
    result = bank_replay(glyphs, deck, move, 0, split(flags, glyphs), size=count)
    assert result is not None
    sites, bank = result
    bank = [p for p in bank if p] + [0]
    names = {p: i for i, p in enumerate(bank)}
    decoded = [[names[p] for p in row] for row in sites]
    assert literal_encode(decoded, deck, move, bank) == glyphs
    return len(glyphs)


def audit_toy(index, draw_seed):
    rng = Random(draw_seed)
    cards = tuple(range(6))
    while True:
        deck = rng.sample(cards, 6)
        move = list(cards)
        a, b = rng.sample(cards, 2)
        move[a], move[b] = move[b], move[a]
        forbidden = move.index(5)
        banks = [(site, 0) for site in (2, 3, 4) if forbidden not in (0, site)]
        if banks:
            break
    opening = [rng.randrange(2)]
    tails = [[0, rng.randrange(2), 0, rng.randrange(2), 0] for _ in range(3)]
    text = [opening + tail for tail in tails]
    glyphs = literal_encode(text, deck, move, rng.choice(banks))
    if index % 3 == 0:
        # Change one observed glyph away from the shared opening.
        glyphs[-1][-2] = (glyphs[-1][-2] + 1) % 6
    groups = [[0, 6, 12], [1], [2, 8], [3], [4], [7], [9], [10], [13], [14], [15], [16]]
    paths = [[0, 1, 2, 3, 4], [0, 5, 2, 6, 7], [0, 8, 9, 10, 11]]
    if index % 2 == 0:
        # Leave a pinned cell across a gap in the second body.
        groups[1], groups[6] = groups[6], groups[1]
        paths = [[{1: 6, 6: 1}.get(p, p) for p in row] for row in paths]
    clauses = clauses_for(paths)
    if index % 2:
        # A shorter word bound exercises the same positive clauses on six cards.
        clauses.extend(tuple(sorted({p + 1 for p in row[i:i+4]}))
                       for row in paths for i in range(len(row) - 3))
    layout = dict(glyphs=glyphs, move=move, flat_groups=groups, clauses=clauses)
    physical = {}
    word_legal = {}
    for reset in permutations(cards):
        for bank in banks:
            flat = []
            for row in glyphs:
                current = list(reset)
                for glyph in row:
                    site = current.index(glyph)
                    if site not in bank:
                        break
                    flat.append(int(site == 0))
                    current = current[1:] + current[:1]
                    if site == 0:
                        current = [current[p] for p in move]
                else:
                    continue
                break
            else:
                # Keep the physical set before enforcing ties or word rules.
                physical.setdefault(tuple(flat), set()).add(reset)
                if any(len({flat[p] for p in g}) != 1 for g in groups):
                    continue
                bits = [flat[g[0]] for g in groups]
                if not violated(bits, clauses):
                    word_legal.setdefault("".join(map(str, bits)), set()).add(reset)
    by_order = {}
    for order in ORDERS:
        lines = execute([BUILD / "pp2047-v1-toy"], header(layout) +
                        wire([query("oracle", "toy", len(groups), order, 30)]))
        seen, witnesses = {}, {}
        reject_count = 0
        last = None
        for line in lines[:-1]:
            parts = line.split()
            if parts[0] == "dead":
                reject_count += 1
                flags = {cell: int(flag) for flag, group in zip(parts[1], groups, strict=True)
                         if flag != "-" for cell in group}
                assert not any(all(deck_flags[c] == flag for c, flag in flags.items())
                               for deck_flags in physical), (draw_seed, order, parts)
            elif parts[0] == "leaf":
                _, last, count = parts
                assert last not in seen
                seen[last] = int(count)
                witnesses[last] = set()
            else:
                assert parts[0] == "toydeck"
                hit = tuple(map(int, parts[1:]))
                assert hit in word_legal[last] and hit not in witnesses[last]
                witnesses[last].add(hit)
        _, result = decode_result(lines[-1])
        assert not result["capped"]
        assert seen == {bits: min(2, len(decks)) for bits, decks in word_legal.items()}
        assert all(len(witnesses[bits]) == count for bits, count in seen.items())
        assert reject_count == result["no_deck"] + result["leaf_no_deck"]
        by_order[order] = dict(nodes=result["nodes"], no_deck=reject_count,
                               propagation_calls=result["propagation_calls"],
                               cpu_s=result["cpu_s"])
    return dict(seed=draw_seed, enumerated_decks=720, enumerated_deck_bank_pairs=720 * len(banks),
                legal_schedules=len(word_legal), unique=sum(len(v) == 1 for v in word_legal.values()),
                physical_schedules=len(physical), orders=by_order)


def stage0():
    start = process_time()
    builds = build()
    toys = [audit_toy(i, seed(f"oracle/{i}")) for i in range(12)]
    assert sum(row["legal_schedules"] for row in toys) > 0
    archives = {}
    for tag in ("en2", "en11", "fi1", "fi2"):
        layout = old_archive(tag)
        count = len(layout["bits"]) + 1
        requests = [query("check", i, 0, "body", 10, prefix=layout["bits"][:i])
                    for i in range(count)]
        lines = execute([BUILD / "pp2047-v1"], header(layout) + wire(requests))
        assert len(lines) == count
        cpu = 0
        for i, line in enumerate(lines):
            op, tag_i, live, seconds = line.split()
            assert (op, tag_i, live) == ("check", str(i), "1"), (tag, line)
            cpu += float(seconds)
        archives[tag] = dict(prefixes=count, refuted=0, cpu_s=cpu, inputs=layout["inputs"])
    assert sum(x["prefixes"] for x in archives.values()) == 1262
    checkpoint("STAGE0", status="PASS", **builds, toys=toys, archives=archives,
               solver_cpu_s=sum(x["cpu_s"] for x in archives.values()) +
               sum(y["cpu_s"] for x in toys for y in x["orders"].values()),
               controller_cpu_s=process_time() - start)


def distance(result, truth):
    partial = result["deepest_assignment"]
    if result["deepest_live"] < 0:
        return dict(depth=0, errors=None, chronological_depth=0, chronological_errors=None)
    known = [(x, y) for x, y in zip(partial, truth, strict=True) if x != "-"]
    chronological = partial.split("-", 1)[0]
    assert len(known) == result["deepest_live"]
    return dict(depth=len(known), errors=sum(int(x) != y for x, y in known),
                chronological_depth=len(chronological),
                chronological_errors=sum(int(x) != y for x, y in zip(chronological, truth)))


def run_jobs(folder, tasks):
    """Run at most two native workers, with file-backed inputs and outputs."""
    directory = WORK / folder
    directory.mkdir(parents=True, exist_ok=True)
    waiting = iter(tasks)
    active = {}

    def launch():
        spec = next(waiting, None)
        if spec is None:
            return
        check()
        tag, command, data = spec
        inp, out, err = (directory / f"{tag}.{ext}" for ext in ("in", "out", "err"))
        with inp.open("x") as staged:
            staged.write(data)
        with inp.open() as incoming, out.open("x") as outgoing, err.open("x") as errors:
            proc = subprocess.Popen(command, stdin=incoming, stdout=outgoing, stderr=errors,
                                    cwd=directory)
        active[tag] = (proc, inp, out, err)

    try:
        launch()
        launch()
        while active:
            if awake() >= DEADLINE + 3:
                raise TimeoutError("Native workers reached the closeout reserve")
            for tag, (proc, inp, out, err) in list(active.items()):
                code = proc.poll()
                if code is None:
                    continue
                del active[tag]
                if code:
                    raise RuntimeError(f"{tag} exited {code}: {err.read_text()}")
                yield tag, inp, out
                launch()
            if active:
                sleep(.75)
    finally:
        for proc, *_ in active.values():
            if proc.poll() is None:
                proc.kill()
            proc.wait()


def recovery_wire(layout, label, order, cap):
    return header(layout) + wire([query("recover", label, len(layout["flat_groups"]), order, cap)])


def recovery(layout, label, inp, out):
    lines = out.read_text().splitlines()
    name, result = decode_result(lines[-1])
    assert name == label and result["found"] == (len(lines) == 2)
    if result["found"]:
        op, bits, *deck = lines[0].split()
        assert op == "deck"
        result["deck"] = list(map(int, deck))
        result["accepted_schedule"] = bits
        result["replayed_bodies"] = fit_replay(layout, result["deck"], bits)
    result["input"], result["output"] = pin(inp), pin(out)
    return result


def order_trial():
    begin("ORDER")
    results = {tag: {} for tag in ("en11", "fi1")}
    layouts = {tag: old_archive(tag) for tag in results}
    decks = {}
    tasks = []
    for tag, layout in layouts.items():
        assert not violated(layout["bits"], layout["clauses"])
        archive_output = ROOT / layout["inputs"][1]["path"]
        decks[tag] = list(map(int, archive_output.read_text().splitlines()[1].split()))
        for order in ORDERS:
            label = f"{tag}/{order}"
            tasks.append((label.replace("/", "_"), [BUILD / "pp2047-v1"],
                          recovery_wire(layout, label, order, ORDER_CPU)))
    for label, inp, out in run_jobs("order", tasks):
        tag, order = label.split("_", 1)
        row = recovery(layouts[tag], f"{tag}/{order}", inp, out)
        row["frontier_distance"] = distance(row, layouts[tag]["bits"])
        row["exact_deck"] = row.get("deck") == decks[tag]
        results[tag][order] = row
        checkpoint("ORDER_PROGRESS", status="RUNNING", rows=results)
    def grade(order):
        rows = [result[order] for result in results.values()]
        return [sum(r["exact_deck"] for r in rows),
                sum(r["frontier_distance"]["depth"] / len(r["deepest_assignment"]) for r in rows
                    if r["deepest_live"] >= 0),
                -sum(r["frontier_distance"]["errors"] or 0 for r in rows),
                int(order == "body")]
    scores = {order: grade(order) for order in ORDERS}
    chosen = max(ORDERS, key=scores.__getitem__)
    checkpoint("ORDER", status="COMPLETE", rows=results, scores=scores, chosen=chosen,
               rule="Exact decks, then sum of normalized deepest depths, then fewer wrong flags, then body order",
               solver_cpu_s=sum(r["cpu_s"] for arms in results.values() for r in arms.values()))


def freeze():
    assert not (OUT / "FREEZE.json").exists()
    begin("STAGE1")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    order = read(OUT / "ORDER.json")
    assert order["status"] == "COMPLETE"
    protocol = read(CO / "PROTOCOL.json")
    books = {}
    for tag, spec in protocol["plant_specs"].items():
        path = DECK_RUNG / "generated/books" / f'pg{spec["id"]}.txt'
        books[tag] = dict(spec, local=verify(spec["raw"], path))
    reader = next(row["executable"] for row in read(DECK_RUNG / "STAGE0.json")["builds"]
                  if Path(row["executable"]["path"]).name == "co2012-v1")
    models = {}
    for lang, model in protocol["model_pins"].items():
        pin_spec = model["pin"]
        local = ROOT / pin_spec["path"]
        if not local.exists():
            local = ROOT.with_name(ROOT.name + "-lane3") / pin_spec["path"]
        models[lang] = verify(pin_spec, local)
    files = ("pp2047_run.py", "pp2047_search.cpp", "fr2044_run.py", "rg2039_run.py",
             "rg2039_deck.cpp", "sd2019_v1.cpp", "sd2019_wb.cpp", "dr2012_model.py",
             "dr2012_v1.cpp", "pl1988_model.py", "eg1279_generator.py", "fs1883_geometry.py",
             "sp2027_model.py", "wb2008_model.py", "wd2007_model.py", "cz1759_model.py",
             "cz1760_packets.py", "cz1759_sources.py", "sv1998_practice.py",
             "ls1748_data.py", "ra1941_practice.py", "ws1993_cases.py",
             "jp1746_model.py", "ds2017_schedules.py", "nc1957_model.py", "el1774_model.py",
             "cd1917_intake.py", "sz1996_practice.py", "ft1578_runtime.py")
    controls = dict(dev={"shuffle-en": ["en1", "shuffle"], "shuffle-fi": ["fi1", "shuffle"]},
                    panel={"w4": ["fi1", "W4"], "shuffle": ["en1", "shuffle"]})
    cohorts = {}
    for stage in ("dev", "panel"):
        cohorts[stage] = dict(
            plant_labels={tag: f"propfirst-2047/v1/{stage}/{tag}" for tag in TAGS},
            move_sizes={tag: 16 if stage == "dev" else Random(
                seed(f"{stage}/width/{tag}")).randint(2, 11) for tag in TAGS},
            controls={tag: dict(parent=parent, kind=kind, seed=seed(f"{stage}/control/{tag}"))
                      for tag, (parent, kind) in controls[stage].items()},
            reader_seeds={tag: seed(f"panel/reader/{tag}") for tag in (*TAGS, *controls["panel"])}
            if stage == "panel" else {})
    return checkpoint(
        "FREEZE", status="FROZEN", version="pp2047-v1", order=order["chosen"], branches=[0, 1],
        inputs=dict(geometry=pin(ROOT / GEOMETRY), repaired_ties=pin(OLD.parent /
                    "windowimply_2013_20261128/FREEZE.json"), books=books,
                    earlier_source_offsets=pin(DECK_RUNG / "STAGE0.json")),
        source=[pin(ROOT / "scripts" / f) for f in files],
        builds=read(OUT / "STAGE0.json")["builds"],
        order_selection=pin(OUT / "ORDER.json"),
        co2012=dict(executable=verify(reader), models=models, cpu_s=PANEL_CPU),
        generator="Step 2044 froze only archived sheets. Use the inherited step 2039 "
        "generator, rg2039_run.generate calling frozen dr2012_model.draw and Sheets. "
        "Reject only complete bodies that break the word rules. Draw in fixed tag order "
        "with at most 1,000 candidates per tag and exclude repeated source fragments.",
        framing="Step 2044 B9 order and cut: maximum observed shared opening or latest "
        "detected window start; fixed repaired copy ties projected to the cut. "
        "Controls use the matched parent's cut. A word rule applies throughout every "
        "generated practice body and within the searched cut for fitted schedules.",
        propagation="Contiguous flags on each body, with step 2039 forced reset slots, "
        "separated bank and per-glyph remaining-slot checks. Unassigned gaps stop charts.",
        search="Letter before space. Fail-first uses all surviving values under the "
        "propagator and word clauses, including when a tie assigns across a gap. "
        "Tie by step 2044's static order. At a complete pre-window schedule use the "
        "remaining per-case CPU budget for deck enumeration capped at two witnesses. "
        "Only a single deck with exhausted alternatives and complete replay is returned.",
        cohorts=cohorts, dev_cpu_s=DEV_CPU, panel_cpu_s=PANEL_CPU, workers=2,
        awake_clock="CLOCK_UPTIME_RAW", awake_cap_s=10800,
        diagnostic=dict(per_type_per_sheet=10, node_cap=DIAG_NODES, cpu_s=DIAG_CPU,
                        seeds={tag: seed(f"dev/diagnostic/{tag}") for tag in TAGS},
                        rule="One equally ranked stratum for each eligible single flip with "
                        "the rest of the full schedule fixed, separately by tie status. "
                        "Search with the prior bits plus the flip, withholding subsequent bits. "
                        "Search matched true prefixes through the wrong root's deepest tested "
                        "decision. No deck enumeration in either diagnostic arm, even at the horizon."),
        gate_p="At least 2 of 4 exact unique decks with nine-body replay and neither "
        "shuffle yields a deck, 600 CPU seconds per case.",
        gate_g="At least 3 of 4 exact unique decks within 1,200 CPU seconds each, nine-body "
        "replay, and co2012-v1 with the move withheld returns a legal selected reading "
        "agreeing in at least 98% of characters. Both controls keyless and no returned "
        "wrong replaying deck. Freeze and seal both cohorts before their own search.",
        actual_input=False)


def frozen_inputs(frozen):
    for item in frozen["source"] + list(frozen["builds"].values()):
        verify(item)
    assert read(OUT / "ORDER.json")["chosen"] == frozen["order"]
    verify(frozen["order_selection"])
    for tag in ("geometry", "repaired_ties", "earlier_source_offsets"):
        verify(frozen["inputs"][tag])
    for spec in frozen["inputs"]["books"].values():
        verify(spec["local"])


def word_legal(plain):
    for row in plain:
        age = 0
        for i, letter in enumerate(row):
            if letter == SPACE:
                if i and row[i - 1] == SPACE:
                    return False
                age = 0
            else:
                age += 1
                if age > MAX_WORD:
                    return False
    return True


def normalize_key(key):
    shift = key["sites"][SPACE]
    reset = [key["physical"][(i + shift) * key["advance"] % N] for i in range(N)]
    move = [(key["row"][(i + shift) % N] - shift) % N for i in range(N)]
    sites = [(p - shift) % N for p in key["sites"]]
    return make_key(reset, 1, sites, move)


def prepare_layout(packet, frozen):
    glyphs, move, windows = (packet[k] for k in ("glyphs", "supplied_move", "framing_windows"))
    forks = prefix_lengths(glyphs)
    opening = prefix_edges(forks)
    ends = ends_for(glyphs, windows)
    cut = [max(n, max((depth for i, j, depth in forks if b in (i, j)), default=0))
           for b, n in enumerate(ends)]
    body_order = sorted(range(len(ends)), key=lambda b: (-ends[b], b))
    copies = edges(read(ROOT / frozen["inputs"]["repaired_ties"]["path"])["layout"]["windows"])
    model = Schedule(glyphs, cut, opening, copies)
    opening_cells = sorted({c for e in opening for c in e}, key=lambda r: (r[1], r[0]))
    order = list(dict.fromkeys(model.at[c] for c in opening_cells + [
        (b, t) for b in body_order for t in range(cut[b])]))
    groups = [model.groups[v] for v in order]
    rank = {v: i for i, v in enumerate(order)}
    paths = [[rank[v] for v in row] for row in model.paths]
    offsets = [0, *accumulate(map(len, glyphs))]
    return dict(glyphs=glyphs, move=move, groups=groups, clauses=clauses_for(paths),
                flat_groups=[[offsets[b] + t for b, t in group] for group in groups],
                cut=cut, body_order=body_order)


def truth_bits(layout, plain):
    bits = []
    for group in layout["groups"]:
        flags = {int(plain[b][t] == SPACE) for b, t in group}
        assert len(flags) == 1, group
        bits.append(flags.pop())
    assert not violated(bits, layout["clauses"])
    return bits


def generate(stage, frozen):
    cohort = frozen["cohorts"][stage]
    spec = frozen["inputs"]["books"]
    frame = read(ROOT / frozen["inputs"]["geometry"]["path"])["geometry"]["frame"]
    factory = make_factory(frame, (), spec, None)
    by_id = {x["id"]: x for x in spec.values()}

    def remember(source):
        book = by_id[source["book"]]
        mid = corpus(ROOT / book["local"]["path"], book["normalized_sha256"])
        for off in source["offsets"]:
            factory.known_fragments.add(sha256(bytes(mid[off:off + factory.width])).hexdigest())

    earlier = read(ROOT / frozen["inputs"]["earlier_source_offsets"]["path"])["fresh"]
    for tag in TAGS:
        remember(earlier[tag]["source"])
    if stage == "panel":
        for tag in TAGS:
            remember(read(WORK / "dev/truth" / f"{tag}.json")["source"])
    cases = {}
    for tag, label in cohort["plant_labels"].items():
        book = spec[tag[:2] + str(int(tag[-1]) - 1)]
        for attempt in range(1000):
            check()
            case = draw(factory, book, ROOT / book["local"]["path"],
                        f"{label}/word-legal/{attempt}", cohort["move_sizes"][tag], check)
            if word_legal(case["plain"]):
                case["word_rule_rejections"] = attempt
                cases[tag] = case
                break
        else:
            raise RuntimeError(f"Word-legal source generator cap for {tag}")
    for tag, ctl in cohort["controls"].items():
        parent = cases[ctl["parent"]]
        case = (w4_control(parent, ctl["seed"], check) if ctl["kind"] == "W4"
                else shuffle_control(parent, ctl["seed"]))
        case["parent"] = ctl["parent"]
        cases[tag] = case
    folder = WORK / stage
    incoming, evaluators = folder / "inputs", folder / "truth"
    incoming.mkdir(parents=True)
    evaluators.mkdir(mode=0o700)
    detected = {tag: scan(case["glyphs"]) for tag, case in cases.items()}
    receipts = {}
    ciphertexts = set()
    for tag, case in cases.items():
        check()
        glyphs = case["glyphs"]
        assert all(a != b for row in glyphs for a, b in pairwise(row))
        assert list(map(len, glyphs)) == frame["lengths"]
        assert prefix_lengths(glyphs) == list(map(tuple, frame["opening_pairs"]))
        source = cases[case["parent"]] if "parent" in case else case
        key = normalize_key(source["key"])
        packet = dict(glyphs=glyphs, supplied_move=key["row"],
                      framing_windows=detected[case.get("parent", tag)])
        layout = prepare_layout(packet, frozen)
        if case["role"] == "plant":
            assert support(key) == cohort["move_sizes"][tag]
            assert encrypt(key, case["plain"]) == glyphs
            assert fit_replay(layout, key["physical"], truth_bits(layout, case["plain"])) == 9
        else:
            assert all(Counter(a) == Counter(b) for a, b in zip(glyphs, source["glyphs"], strict=True))
        packet_path, truth_path = incoming / f"{tag}.json", evaluators / f"{tag}.json"
        write(packet_path, packet)
        write(truth_path, case)
        receipts[tag] = dict(input=pin(packet_path), answer=pin(truth_path), role=case["role"],
                             cut=layout["cut"], decisions=len(layout["groups"]),
                             detected_windows=len(detected[tag]),
                             word_rule_rejections=case.get("word_rule_rejections"),
                             source=case.get("source"),
                             counts_matched=True if "parent" in case else None)
        cipher_digest = sha256(bytes(g for row in glyphs for g in row)).hexdigest()
        assert cipher_digest not in ciphertexts
        ciphertexts.add(cipher_digest)
    checkpoint(stage.upper() + "_INPUT_SEAL", status="SEALED", cases=receipts,
               freeze=pin(OUT / "FREEZE.json"))
    return receipts


def search_cohort(stage, frozen, cases, budget):
    order = frozen["order"]
    layouts, tasks = {}, []
    for tag, row in cases.items():
        path = verify(row["input"])["path"]
        layout = layouts[tag] = prepare_layout(read(ROOT / path), frozen)
        tasks.append((tag, [BUILD / "pp2047-v1"], recovery_wire(layout, tag, order, budget)))
    results = {}
    for tag, inp, out in run_jobs(stage + "/search", tasks):
        results[tag] = recovery(layouts[tag], tag, inp, out)
        checkpoint(stage.upper() + "_SEARCH_PROGRESS", status="RUNNING", rows=results)
    checkpoint(stage.upper() + "_OUTPUT_SEAL", status="SEALED",
               outputs={tag: r["output"] for tag, r in results.items()})
    return layouts, results


def grade_cohort(cases, layouts, results):
    truths = {}
    for tag, rec in cases.items():
        truths[tag] = case = read(ROOT / verify(rec["answer"])["path"])
        row = results[tag]
        row["role"] = case["role"]
        if case["role"] == "plant":
            key = normalize_key(case["key"])
            bits = truth_bits(layouts[tag], case["plain"])
            row.update(exact_deck=row.get("deck") == key["physical"], decisions=len(bits),
                       frontier_distance=distance(row, bits))
        else:
            row["matched_parent"] = case["parent"]
        row["cpu_to_deck"] = row["cpu_s"] if row["found"] else None
    return truths


def diagnostic(frozen, layouts, truths):
    begin("DIAGNOSTIC")
    ordered = frozen["order"]
    requests, truth_by_tag = {}, {}
    for tag in TAGS:
        layout = layouts[tag]
        groups, clauses = (layout[k] for k in ("groups", "clauses"))
        bits = truth_by_tag[tag] = truth_bits(layout, truths[tag]["plain"])
        seed_value = frozen["diagnostic"]["seeds"][tag]
        rng = Random(seed_value)
        requests[tag] = {}
        for kind in ("tied", "untied"):
            candidates = [i for i, group in enumerate(groups) if (len(group) > 1) == (kind == "tied")
                          and not violated(flip(bits, (i,)), clauses)]
            for i, pos in enumerate(one_per_stratum(candidates, 10, rng)):
                requests[tag][f"{kind}-{i:02}"] = dict(kind=kind, position=pos)
    checkpoint("DIAGNOSTIC_PLAN", status="FROZEN", roots=requests)

    def arm(wrong, other=None):
        work, roots = [], {}
        for tag, probes in requests.items():
            layout, bits = layouts[tag], truth_by_tag[tag]
            labels = list(probes)
            for start in range(0, len(labels), 4):
                name = f"{tag}_{start}"
                queries = []
                for label in labels[start:start + 4]:
                    pos = probes[label]["position"]
                    stem = list(bits[:pos + 1])
                    if wrong:
                        stem[pos] ^= 1
                    horizon = len(bits) if wrong else other[tag][label]["depth_tested"]
                    root = len(stem)
                    roots[tag, label] = root
                    queries.append(query("subtree", label, horizon, ordered, DIAG_CPU,
                                         DIAG_NODES, prefix=stem))
                work.append((name, [BUILD / "pp2047-v1"], header(layout) + wire(queries)))
        results = {tag: {} for tag in TAGS}
        name = "wrong" if wrong else "true"
        batches = {}
        for batch, inp, out in run_jobs("dev/diagnostic/" + name, work):
            tag = batch.split("_")[0]
            for line in out.read_text().splitlines():
                label = line.split()[1]
                _, result = decode_result(line, roots[tag, label])
                assert result["deck_nodes"] == 0 and not result["found"]
                results[tag][label] = result
            batches[batch] = dict(input=pin(inp), output=pin(out))
            checkpoint("DIAGNOSTIC_" + name.upper() + "_PROGRESS", status="RUNNING",
                       rows=results, batches=batches)
        assert all(len(r) == 20 for r in results.values())
        return results, batches

    wrong, wrong_batches = arm(True)
    true, true_batches = arm(False, wrong)
    rows, summary = {}, {}
    for tag in TAGS:
        assert all(r["capped"] or r["compatible_terminal_nodes"] for r in true[tag].values())
        count = len(truth_by_tag[tag])
        rows[tag] = [dict(id=label, **r, quarter=min(4, 1 + 4 * r["position"] // count),
                          wrong=wrong[tag][label], true=true[tag][label])
                     for label, r in requests[tag].items()]
        summary[tag] = summarize_subtrees(rows[tag], count)
    combined = [r for rows_by_tag in rows.values() for r in rows_by_tag]
    pooled = {}
    for label in ("all", "tied", "untied"):
        selected = [r for r in combined if label == "all" or r["kind"] == label]
        entry = summarize_subtrees(selected, 0)
        del entry["projected_cpu_s"], entry["projected_observed_work_cpu_s"]
        entry["wrong_caps"] = sum(r["wrong"]["capped"] for r in selected)
        entry["wrong_immediate"] = sum(r["wrong"]["extinct"] and r["wrong"]["nodes"] == 1
                                       for r in selected)
        entry["wrong_reached_horizon"] = sum(r["wrong"]["compatible_terminal_nodes"] > 0
                                             for r in selected)
        entry["wrong_peak_depth_live"] = max((r["wrong"]["depth_live"] or 0 for r in selected), default=0)
        pooled[label] = entry
    quarter = {str(q): dict(total=sum(r["quarter"] == q for r in combined),
                            extinct=sum(r["quarter"] == q and r["wrong"]["extinct"] for r in combined))
               for q in range(1, 5)}
    old = read(OLD / "STAGE1B.json")
    reference = {tag: old["per_sheet"][tag] for tag in ("en11", "fi1")}
    return checkpoint("DIAGNOSTIC", status="COMPLETE", rows=rows, wrong_batches=wrong_batches,
                      true_batches=true_batches, pooled=pooled, per_sheet=summary, by_quarter=quarter,
                      reference_2044=dict(pooled=old["pooled"], strict_archives=reference),
                      solver_cpu_s=pooled["all"]["wrong_cpu_s"] + pooled["all"]["true_cpu_s"])


def stage1():
    start = process_time()
    frozen = freeze()
    frozen_inputs(frozen)
    cases = generate("dev", frozen)
    layouts, rows = search_cohort("dev", frozen, cases, DEV_CPU)
    truths = grade_cohort(cases, layouts, rows)
    exact = [tag for tag in TAGS if rows[tag]["exact_deck"] and rows[tag]["replayed_bodies"] == 9
             and rows[tag]["cpu_s"] <= DEV_CPU]
    shuffle_decks = [tag for tag in frozen["cohorts"]["dev"]["controls"] if rows[tag]["found"]]
    passed = len(exact) >= 2 and not shuffle_decks
    search_time = sum(r["cpu_s"] for r in rows.values())
    checkpoint("GATE_P", status="PASS" if passed else "FAIL", exact=exact,
               shuffle_decks=shuffle_decks, rows=rows, solver_cpu_s=search_time)
    profiles = diagnostic(frozen, layouts, truths)
    checkpoint("STAGE1", status="COMPLETE", gate_p="PASS" if passed else "FAIL",
               gate_g="PENDING" if passed else "GATED_OFF", order=frozen["order"],
               solver_cpu_s=search_time + profiles["solver_cpu_s"],
               controller_cpu_s=process_time() - start)


def reader_rows(path):
    lines = path.read_text().splitlines()
    exact, cpu = [], None
    i = 0
    while i < len(lines):
        kind, *fields = lines[i].split()
        if kind == "search":
            cpu = float(fields[0])
        if kind == "exact":
            when = float(fields[0])
            label, coverage, _ = lines[i+1].split()
            assert label == "witness" and int(coverage) == 1027
            reset, sites, move = [list(map(int, line.split())) for line in lines[i+2:i+5]]
            exact.append((when, make_key(reset, 1, sites, move)))
            i += 4
        i += 1
    assert cpu is not None
    return cpu, exact


def stage2():
    gate_p = read(OUT / "GATE_P.json")
    assert gate_p["status"] == "PASS" and read(OUT / "STAGE1.json")["status"] == "COMPLETE"
    begin("STAGE2")
    started = process_time()
    frozen = read(OUT / "FREEZE.json")
    frozen_inputs(frozen)
    cases = generate("panel", frozen)
    layouts, rows = search_cohort("panel", frozen, cases, PANEL_CPU)
    reader = frozen["co2012"]
    reader_command = [ROOT / verify(reader["executable"])["path"],
                      *(ROOT / verify(reader["models"][lang])["path"] for lang in ("en", "fi"))]
    tasks = []
    for tag, row in rows.items():
        if not row["found"]:
            continue
        glyphs = layouts[tag]["glyphs"]
        data = wire([[0, 1, frozen["cohorts"]["panel"]["reader_seeds"][tag], reader["cpu_s"], DEADLINE],
                     row["deck"], *([len(g), *g] for g in glyphs)])
        tasks.append((tag, reader_command, data))
    reader_outputs = {}
    for tag, inp, out in run_jobs("panel/reader", tasks):
        reader_outputs[tag] = dict(input=pin(inp), output=pin(out))
        checkpoint("PANEL_READER_PROGRESS", status="RUNNING", rows=reader_outputs)
    checkpoint("PANEL_READER_SEAL", status="SEALED", outputs=reader_outputs)
    truths = grade_cohort(cases, layouts, rows)
    for tag, files in reader_outputs.items():
        row, case = rows[tag], truths[tag]
        glyphs = case["glyphs"]
        cpu, exact = reader_rows(ROOT / files["output"]["path"])
        row["reader"] = dict(cpu_s=cpu, legal_keys=len(exact), **files)
        for when, key in exact:
            assert key["physical"] == row["deck"]
            text = trace(key, glyphs)
            assert named_replay(key, text, glyphs) == list(map(len, glyphs))
            if case["role"] == "plant":
                correct = sum(a == b for x, y in zip(text, case["plain"], strict=True)
                              for a, b in zip(x, y, strict=True))
                row["reader"].update(correct=correct, total=1027, cpu_to_selected=when,
                                     replayed_bodies=len(glyphs), size=support(key),
                                     difference_equivalence="Exact legal nine-body re-encryption")
            write(WORK / "panel/reader" / f"{tag}-selected.json", dict(key=key, plain=text))
    qualifies = [tag for tag in TAGS if rows[tag]["exact_deck"] and rows[tag]["cpu_s"] <= PANEL_CPU and
                 rows[tag].get("reader", {}).get("correct", 0) * 100 >= 98 * 1027]
    controls = [tag for tag in frozen["cohorts"]["panel"]["controls"] if rows[tag]["found"]]
    wrong = [tag for tag in TAGS if rows[tag]["found"] and not rows[tag]["exact_deck"]]
    passed = len(qualifies) >= 3 and not controls and not wrong
    return checkpoint("STAGE2", status="PASS" if passed else "FAIL", gate="G",
                      qualifying=qualifies, control_decks=controls, wrong_decks=wrong, rows=rows,
                      solver_cpu_s=sum(r["cpu_s"] + r.get("reader", {}).get("cpu_s", 0)
                                       for r in rows.values()),
                      controller_cpu_s=process_time() - started)


if __name__ == "__main__":
    stages = {"stage0": stage0, "order": order_trial, "stage1": stage1, "stage2": stage2}
    name = sys.argv[1]
    try:
        stages[name]()
    except TimeoutError as err:
        checkpoint("TIME_LIMIT", status="INCOMPLETE", stage=name, blocker=str(err))
        raise
