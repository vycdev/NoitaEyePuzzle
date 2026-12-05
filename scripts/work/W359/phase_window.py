"""Count distinct row-phase vectors for one supplied binary membership."""

from collections import Counter

from framing import PHASES


def advance(states, profile):
    for count in profile:
        states = {next_state for state in states if (next_state := state + 1 - count) in (0, 1)}
    return frozenset(states)


def counts_and_minimum(rows, member, arm):
    support = frozenset((0, 1))
    summary = {}
    for nominal in PHASES:
        counts = Counter({(support, 0): 1})
        best = {(support, 0): ()}
        last_panel = None
        for key, options in rows.items():
            profiles = [[sum(g in member for g in triple) for _, triple in tape] for tape in options]
            reset = arm == "free" or key[0] != last_panel
            extended = Counter()
            exemplars = {}
            for (states, cost), number in counts.items():
                for phase, profile in enumerate(profiles):
                    reached = advance(support if reset else states, profile)
                    if reached:
                        cell = (reached, cost + (phase != nominal))
                        extended[cell] += number
                        vector = (*best[states, cost], phase)
                        if cell not in exemplars or vector < exemplars[cell]:
                            exemplars[cell] = vector
            counts, best = extended, exemplars
            last_panel = key[0]
        histogram = Counter()
        for (_, cost), number in counts.items():
            histogram[cost] += number
        minimum = min(histogram, default=None)
        vector = min((value for (_, cost), value in best.items() if cost == minimum), default=None)
        summary[nominal] = {"histogram": dict(histogram), "minimum": minimum, "example": vector}
    if len({sum(r["histogram"].values()) for r in summary.values()}) != 1:
        raise ValueError("nominal phase changed the total number of compatible vectors")
    return summary


def literal_paths(tapes, member):
    paths = {}
    for key, tape in tapes.items():
        profile = [sum(g in member for g in triple) for _, triple in tape]
        for start in (0, 1):
            path = [start]
            for count in profile:
                path.append(path[-1] + 1 - count)
            if all(state in (0, 1) for state in path):
                paths[key] = path
                break
        else:
            raise ValueError(f"phase vector fails the literal row {key}")
    return paths
