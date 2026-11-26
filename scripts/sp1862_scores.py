"""Apply the frozen W4 proposer's bridge loss to one reader site at a time."""

from collections import Counter
from random import Random
from statistics import median
import sys
from time import process_time, sleep
from types import SimpleNamespace

from ft1578_runtime import Child, ROOT, environment, pin, read, verify, write
from sp1862_siteprop import CASES, OUT, WORK, begin, checkpoint, opened, remaining

DRAW_SEED = 18620021
SHUFFLE_SEED = 18620022
LETTERS_PER_DECK = 10
PILOT_CAP = 300
TOP_SITES = 10
PROBE_EPSILON = 1e-12
PATH_AVOIDANCE = .03
START = 16


class BridgeFit:
    """The start-16 initializer and six bridge updates, with no reset constraints."""

    def __init__(self, packet):
        import fp1737_native
        import ji1728_joint as joint
        import wr1784_rule as rule

        self.packet = packet
        rule.ASSETS = fp1737_native.WORK = WORK / "assets"
        # Isolate these patches to one deck per worker process.
        fp1737_native.install()
        rule.proposal_masks(rule.ranking(packet))
        self.joint = joint
        self.spec = joint.STARTS[START - 16]

    def scores(self, sites, letters):
        from collections import defaultdict
        import numpy as np
        from ms1705_moves import bridge_layout, bridge_step, phase_prior
        from wt1694_solver import adapt

        p = self.packet
        size = p["n"]
        case = SimpleNamespace(n=size, a=p["a"], readers=sites, crib=p["crib"],
                               ciphertext=p["ciphertext"], moves=dict(p["moves"]))
        # The inherited adapter's sole layout assertion is adapted by the pinned installer.
        data = adapt(case)
        scope = self.joint.floor_scope(case)
        sinkhorn = scope["sinkhorn"]
        spec = self.spec
        moves, unknown, mask = scope["initialise"](data, spec["seed"])
        paths, groups = bridge_layout(data, sites, spec["bridge"])
        prior = phase_prior(size, spec["drift"])
        for _ in range(spec["bridge_steps"]):
            counts, _ = bridge_step(size, moves, paths, groups, PATH_AVOIDANCE)
            for x in unknown:
                target = sinkhorn(counts[x] + prior, mask[x], 24)
                moves[x] = sinkhorn(.35 * moves[x] + .65 * target, mask[x], 12)

        by_site = {}
        for x in letters:
            site = sites[x]
            selected = [path for path in paths if path[1] == site or path[2] == site or site in path[3]]
            selected_groups = [defaultdict(list) for _ in groups]
            for index, (actions, _, _, _) in enumerate(selected):
                for depth, action in enumerate(actions):
                    selected_groups[depth][int(action)].append(index)
            indexed = [{k: np.asarray(v, dtype=np.intp) for k, v in group.items()} for group in selected_groups]
            _, loss = bridge_step(size, moves, selected, indexed, PATH_AVOIDANCE)
            # Empty path sets provide no ranking information.
            by_site[x] = dict(loss=loss if selected else None, paths=len(selected))
        return by_site


def candidates(sites, letter, residual=None, include=()):
    from jl1778_signal import legal_replacements

    all_sites = legal_replacements(sites, letter)
    if residual is None:
        return all_sites
    kept = {site for _, _, site in residual.rank(sites, letter)[:TOP_SITES]}
    kept.update(include)
    assert kept <= set(all_sites)
    return sorted(kept)


def ranked(rows):
    return sorted(rows, key=lambda r: (r["loss"] is None, r["loss"] or 0, r["site"]))


def margin(rows):
    first, second, *_ = ranked(rows)
    return (second["loss"] - first["loss"]
            if first["loss"] is not None and second["loss"] is not None else 0.0)


def one_site(fit, sites, letter, menu, cache):
    rows = []
    for site in menu:
        if site not in cache:
            copy = sites.copy()
            copy[letter] = site
            start = process_time()
            cache[site] = dict(site=site, **fit.scores(copy, (letter,))[letter],
                               cpu_seconds=process_time() - start)
        rows.append(cache[site])
    return ranked(rows)


def run_worker(mode, manifest, destination):
    from lw1780_layout import install

    install()
    config = read(manifest)
    plant = read(ROOT / config["packet"]["path"])
    packet = read(ROOT / config["score_packet"]["path"])
    sites = config["sites"]
    fit = BridgeFit(packet)
    scoring_letters = config["letters"]
    result = dict(rows={}, restriction=None)
    if mode == "pilot":
        letter, = scoring_letters
        menu = candidates(sites, letter)
        sample = Random(DRAW_SEED + 1).sample(menu, min(3, len(menu)))
        scored = one_site(fit, sites, letter, sample, {})
        elapsed = sum(row["cpu_seconds"] for row in scored)
        projected = elapsed * len(menu) / len(sample)
        result.update(legal_candidates=len(menu), timed_candidates=scored,
                      projected_cpu_seconds=projected, restriction=projected > PILOT_CAP)
    else:
        from jl1778_signal import Residual

        residual = Residual(plant) if config["restricted"] else None
        result["restriction"] = config["restricted"]
        for letter in scoring_letters:
            menu = candidates(sites, letter, residual, (sites[letter],))
            rows = one_site(fit, sites, letter, menu, {})
            found = next(row["loss"] for row in rows if row["site"] == sites[letter])
            rank = (1 + sum(row["loss"] is not None and row["loss"] < found - PROBE_EPSILON
                            for row in rows) if found is not None else None)
            top = rows[0]
            unique = (rank == 1 and top["site"] == sites[letter]
                      and (len(rows) == 1 or margin(rows) > PROBE_EPSILON))
            result["rows"][str(letter)] = dict(true_site=sites[letter], rank=rank, unique_first=unique,
                                               margin=margin(rows) if len(rows) > 1 else 0.0, scores=rows)
            write(destination, result)
    write(destination, result)


def manifest(label, letters, sites, restricted, *, shuffled=False):
    from sw1853_checks import shuffle

    data, _, archive = opened(label)
    score_packet = archive["packet"]
    tag = label + ("-shuffle" if shuffled else "")
    if shuffled:
        path = WORK / "inputs" / f"sp1862_{tag}.packet.json"
        write(path, shuffle(data, SHUFFLE_SEED))
        score_packet = pin(path)
    path = WORK / "inputs" / f"sp1862_stage2_{tag}.json"
    write(path, dict(packet=archive["packet"], score_packet=score_packet, letters=letters,
                     sites=sites, restricted=restricted))
    verify(score_packet)
    return path


def workers(jobs, mode):
    waiting, running, finished = list(jobs), {}, {}
    try:
        while waiting or running:
            while waiting and len(running) < 2 and remaining() > 240:
                tag, spec = waiting.pop(0)
                output = WORK / "solve" / f"sp1862_stage2_{tag}.json"
                log = WORK / "logs" / f"sp1862_stage2_{tag}.log"
                child = Child("sp1862_scores.py", ("worker", mode, spec, output), log,
                              remaining() - 240)
                running[tag] = child, output
            for tag, (child, output) in list(running.items()):
                timing = child.poll()
                if timing is None:
                    continue
                assert timing["returncode"] == 0 and timing["peak_sampled_threads"] <= 1, timing
                data = read(output)
                assert data
                del running[tag]
                finished[tag] = data | dict(timing=timing, raw=pin(output))
            if running:
                sleep(.5)
            elif waiting and remaining() <= 240:
                raise TimeoutError("Stage 2 reached the awake closeout reserve")
    finally:
        for child, _ in running.values():
            child.poll(stop="controller_exit")
    return finished


def protocol():
    from ji1728_joint import STARTS

    return dict(start=START, bridge_spec=STARTS[START - 16], bridge_avoidance=PATH_AVOIDANCE,
                statistic="Frozen start 16 bridge_step mean negative log path probability, "
                          "after its six standard updates. For a letter, use bridges in which its reader "
                          "is an endpoint or an intermediate exclusion. Refit all soft rows independently "
                          "at every trial site. Lower loss wins.",
                hard_constraints="Cyclically nonadjacent, 26 other sites fixed, no supplied reset or moves "
                                 "beyond identity for letter zero. Initializer uses frozen observed-pair bans. "
                                 "Root feasibility and shared-reset anchors are excluded from this ranking "
                                 "for both plants and the shuffle.",
                pilot="Time 3 seeded sites for the first sampled English letter and multiply the mean "
                      "by the number of legal sites. If projected CPU exceeds 300 seconds, rank the legal "
                      "sites by the 1853 residual conditional on the fixed sites and keep top 10 plus truth. "
                      "The matched shuffle uses the same restricted menu if needed.",
                draw_seed=DRAW_SEED, pilot_seed=DRAW_SEED + 1, shuffle_seed=SHUFFLE_SEED,
                sampled_letters_per_deck=LETTERS_PER_DECK, shuffle="English, same 10 letters and per-message "
                "glyph multiplicities, nine independent permutations from one seeded RNG.",
                pass_rule="At least 16 isolated first places among 20 plant letters and the maximum "
                          "shuffle top-versus-runner-up margin at most the median plant margin. "
                          "Treat ties within absolute 1e-12 as joint places.",
                code=[pin(ROOT / "scripts" / f) for f in ("sp1862_siteprop.py", "sp1862_scores.py")],
                stage1=pin(OUT / "STAGE1.json"))


def stage2():
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    freeze = OUT / "STAGE2_PROTOCOL.json"
    relative = freeze.relative_to(ROOT)
    from sp1862_siteprop import git

    assert git("show", f"origin/main:{relative}") == freeze.read_bytes()
    intake = read(OUT / "STAGE0.json")
    for spec in (*read(freeze)["code"], *intake["code_pins"], *intake["assets"]["files"].values()):
        verify(spec)
    begin("STAGE2", protocol=pin(freeze), origin_commit=git("rev-parse", "origin/main").decode().strip())
    rng = Random(DRAW_SEED)
    drawn = {}
    for label in CASES:
        data, key, _ = opened(label)
        counts = Counter(x for body in data["crib"] for x in body)
        drawn[label] = rng.sample(sorted(counts), LETTERS_PER_DECK), key["sites"]
    label = CASES[0]
    sampled, sites = drawn[label]
    pilot = workers([("cost-pilot", manifest(label, sampled[:1], sites, False))], "pilot")["cost-pilot"]
    checkpoint("STAGE2_PILOT", status="COMPLETE", **pilot)
    restriction = pilot["restriction"]
    jobs = [(tag, manifest(tag, letters, bank, restriction)) for tag, (letters, bank) in drawn.items()]
    jobs.append((label + "-shuffle", manifest(label, sampled, sites, restriction, shuffled=True)))
    results = workers(jobs, "ranks")
    plants = [row for tag in CASES for row in results[tag]["rows"].values()]
    null = list(results[label + "-shuffle"]["rows"].values())
    first = sum(row["unique_first"] for row in plants)
    real_middle = median(row["margin"] for row in plants)
    null_max = max(row["margin"] for row in null)
    passed = first >= 16 and null_max <= real_middle + PROBE_EPSILON
    histogram = Counter(str(row["rank"]) for row in plants)
    checkpoint("STAGE2", status="PASS" if passed else "POWER_STOP", unique_first=first,
               true_rank_distribution=dict(sorted(histogram.items())), total_letters=len(plants),
               plant_median_margin=real_middle, null_max_margin=null_max,
               null_pass=null_max <= real_middle + PROBE_EPSILON, cases=results,
               restricted=restriction, protocol=pin(freeze))


if __name__ == "__main__":
    environment(WORK / "sp1862_tmp")
    mode, *args = sys.argv[1:]
    if mode == "worker":
        from pathlib import Path

        run_worker(args[0], Path(args[1]), Path(args[2]))
    elif mode == "freeze":
        write(OUT / "STAGE2_PROTOCOL.json", protocol())
    elif mode == "stage2":
        stage2()
