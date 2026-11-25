"""Replay the saved v4w decision and rank move letters by failure involvement."""

from collections import Counter
from math import sqrt
from pathlib import Path
import sys

from b83_1757_common import ASSETS, RESERVE, WORK, awake, left, packet_case, path, read

# Keep the same phase caps, cutoffs, proposal and final ranked reader as v4w.
# Only the controller records blame. The original worker is imported unchanged.
BASELINE_WORKER = WORK / "baseline"
K = 4


def install_baseline():
    import signal

    from ft1578_runtime import GIB
    from sh1727_panel import install_telemetry
    import sh1723_run as frozen

    BASELINE_WORKER.mkdir(exist_ok=True)
    frozen.SOLVER = BASELINE_WORKER
    stop = awake() + left() - RESERVE
    frozen.deadline = lambda _: stop + 300
    install_telemetry()
    parent_worker = frozen.Worker

    def memory(phase):
        return 9 * GIB // 2 if phase == "engine" else 5 * GIB

    def command(phase, cap, *args):
        limit = memory(phase)
        return [str(ASSETS / "sh1723_footprint"), str(limit), str(cap), sys.executable, "-B",
                str(Path(__file__).resolve()), str(limit), phase, *map(str, args)]

    class Worker(parent_worker):
        def __init__(self, stem, phase, cap, args):
            self.memory = memory(phase)
            super().__init__(stem, phase, cap, args)

        def poll(self, stop=False):
            row = super().poll(stop)
            if row is None:
                return None
            confirmed = f"FOOTPRINT_ACTIVE {self.memory}" in self.log.read_text().splitlines()
            if (row["status"] == "ERROR" and row["returncode"] == -signal.SIGKILL and confirmed
                    and 100 * row["peak_rss_bytes"] >= 95 * self.memory):
                row["status"] = "MEMORY_CAP"
            if row["status"] in {"FINISHED", "CPU_CAP", "MEMORY_CAP"} and not confirmed:
                row["status"] = "ERROR"
            row.update(footprint_confirmed=confirmed, footprint_limit_bytes=self.memory)
            if row["status"] == "SESSION_LIMIT":
                from ft1578_runtime import write

                write(BASELINE_WORKER / f"{self.log.name.split('.', 1)[0]}.stopped.json", row)
            return row

    frozen.command = command
    frozen.Worker = Worker
    return frozen


def runs_pushes(rows, cards):
    result = []
    for row in rows:
        push = [0] * cards
        for new, old in enumerate(row):
            push[(old + 1) % cards] = new
        result.append(push)
    return result


def replay_frontiers(packet, guess):
    n = packet["n"]
    readers = {site: x for x, site in enumerate(packet["sites"])}
    pushes = runs_pushes(guess["T"], n)
    reset = [guess["q"].index(glyph) for glyph in range(n)]
    heard = []
    for cipher, crib in zip(packet["ciphertext"], packet["crib"], strict=True):
        states, letters = [reset], []
        for glyph, known in zip(cipher, crib, strict=True):
            x = readers.get(states[-1][glyph])
            if x is None or known is not None and x != known:
                break
            letters.append(x)
            states.append([pushes[x][slot] for slot in states[-1]])
        heard.append((letters, states))
    return heard, pushes, readers


def local_sensitivity(packet, root, guess):
    """Score which move uses could repair the first failed read in each message.

    Hold the observed trace fixed up to the failure. Exchange two positions
    immediately after one earlier action and credit the extra lawful reads.
    This probes dependence on a local route, and never supplies a new key.
    """
    replay, pushes, readers = replay_frontiers(packet, guess)
    n, a = packet["n"], packet["a"]
    masks = root["root_domains"]
    known_uses = Counter(x for crib in packet["crib"] for x in crib[:-1] if x is not None)
    hidden_uses, weak, gain = Counter(), Counter(), Counter()
    frontiers = []
    for cipher, crib, (text, states) in zip(packet["ciphertext"], packet["crib"], replay, strict=True):
        failed = len(text)
        frontiers.append(failed)
        hidden_uses.update(x for i, x in enumerate(text) if crib[i] is None)
        if failed == len(cipher):
            continue
        glyph = cipher[failed]
        anchor = max((i for i, card in enumerate(cipher[:failed]) if card == glyph), default=0)
        best, weak_best = {}, {}
        # Carry a candidate destination forward through the unchanged trace.
        goals = [readers.get(site) is not None if crib[failed] is None
                 else readers.get(site) == crib[failed] for site in range(n)]
        for i in range(failed - 1, anchor - 1, -1):
            x = text[i]
            original = states[i + 1][glyph]
            if x != 0:
                old = states[i][glyph]
                distance = failed - i
                weight = 1 / sqrt(distance) if crib[i] is None else .25 / sqrt(distance)
                for target, reaches in enumerate(goals):
                    if target == original or not reaches or not masks[x * n + target] & (1 << old):
                        continue
                    weak_best[x] = max(weak_best.get(x, 0), weight)
                    # Preserve all earlier observed emissions and detect any
                    # farther legal continuation under this one-use perturbation.
                    candidate = [target if p == original else original if p == target else p
                                 for p in states[i + 1]]
                    further = 0
                    for t in range(i + 1, min(len(cipher), failed + 12)):
                        letter = readers.get(candidate[cipher[t]])
                        required = text[t] if t < failed else crib[t]
                        if letter is None or required is not None and letter != required:
                            break
                        if t >= failed:
                            further += 1
                        candidate = [pushes[letter][slot] for slot in candidate]
                    best[x] = max(best.get(x, 0), weight * further)
                    if further == 12:
                        break
            goals = [goals[new] for new in pushes[x]]
        gain.update(best)
        weak.update(weak_best)

    return dict(frontiers=frontiers, known_uses=[known_uses[x] for x in range(a)],
                hidden_uses=[hidden_uses[x] for x in range(a)],
                gain=[gain[x] for x in range(a)], weak=[weak[x] for x in range(a)])


def rank(packet, root, guesses, trials):
    from b83_1757_worker import rank_by_replay

    candidates = list(guesses)
    for label, guess in guesses:
        ordering = rank_by_replay(packet, guess)
        selected = [menu[order[0]] for menu, order in zip(guess["rankings"], ordering, strict=True)]
        candidates.append((label + "-replay-promoted", dict(guess, T=selected)))
    selected = max(enumerate(candidates), key=lambda item: (
        sum(len(text) for text, _ in replay_frontiers(packet, item[1][1])[0]), -item[0]))[1]
    audit = local_sensitivity(packet, root, selected[1])
    core_hits = Counter()
    for trial in trials.values():
        if trial["output"] is None:
            continue
        output = read(path(trial["output"]))
        for row in output.get("rounds", []):
            core_hits.update(set(row.get("rows_widened", ())) | set(row.get("pins_dropped", ())))
        for row in output.get("events", []):
            if row.get("core"):
                core_hits.update(row["core"])
            for core in row.get("cores", ()):
                core_hits.update(core)

    a = packet["a"]
    # Downweight letters that repeatedly transition under supplied text.
    # Score physical replay first, with the v4w conflict counts as a tie-breaker.
    score = [((audit["gain"][x] + .05 * audit["weak"][x]) /
              sqrt(1 + audit["known_uses"][x])) for x in range(a)]
    fixed = {x for x, _ in packet["moves"]}
    order = sorted(range(a), key=lambda x: (x in fixed, -score[x], -core_hits[x], -audit["hidden_uses"][x], x))
    free = [x for x in order if x not in fixed][:K]
    return audit | dict(order=order, free=free, score=score,
                        conflict_hits=[core_hits[x] for x in range(a)], replay_candidate=selected[0])


def baseline(frozen, tag, archived=None):
    archived = packet_case(tag) if archived is None else archived
    item = {field: archived[field] for field in ("packet", "root", "proposal", "soft")}
    pair = tuple(path(item[field]) for field in ("packet", "root"))
    result = frozen.read_case(tag, 1, pair, item)
    if result is None:
        return None
    original = read(path(item["proposal"]))
    reranked = result["trials"].get("v2", {}).get("reranked")
    candidates = [("original", original)]
    if reranked:
        candidates.append(("v2", read(path(reranked))))
    packet, root = map(read, pair)
    return result | dict(blame=rank(packet, root, candidates, result["trials"]))


def worker(limit, phase, *args):
    import sh1723_guarded_worker as guarded

    guarded.worker.ASSETS = ASSETS
    if phase.startswith("repair"):
        guarded.check_limit(int(limit))
        from sh1723_read_compat import install

        install()
    guarded.worker.check_limit = guarded.check_limit
    guarded.worker.main()


if __name__ == "__main__":
    worker(*sys.argv[1:])
