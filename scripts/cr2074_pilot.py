"""Preregister and run the development agreement, repair and site tests."""

import argparse
from itertools import chain

from cr2074_common import (BASELINE, BR, N, NAMESPACE, NATIVE, OUT, PILOT_CAP, ROOT, SCREEN_CAP,
                           SETTINGS, SPACE, TAGS, TOP, begin, checkpoint, command, from_pin,
                           grading, output, panel, pin, read, replay, scramble, setup, task, verify)


def preregister():
    end = begin("PILOT_PLAN")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    assert not (OUT / "PILOT_PLAN.json").exists()
    inputs = read(BR / "PILOT_INPUTS.json")["jobs"]
    cases = {tag: inputs[f"K-scrambled-24-{tag}"]["evaluator_input"] for tag in TAGS}
    for spec in cases.values():
        verify(spec)
    checkpoint("PILOT_PLAN", status="PREREGISTERED", sheets=cases, known_letters=0, top=TOP,
               programs=list(map(pin, (NATIVE, BASELINE))),
               methods=[pin(ROOT / "scripts" / f"cr2074_{suffix}")
                        for suffix in ("common.py", "pilot.py", "entry.hpp")],
               seeds=dict(namespace=NAMESPACE, start="scramble(stage1, tag, wrong_count)",
                          reader="SHA-256 of namespace/label/reader, first 8 bytes little-endian",
                          native="mt19937_64 streams for launch and reshuffle."),
               consensus=dict(runs=SETTINGS[0], leaders=SETTINGS[1], slice_cpu_s=SETTINGS[2],
                              ties="Earlier launch for equal S.",
                              mask="Keep positions unanimously agreed by the best three finishers during "
                                   "the shuffle. The next frozen K descents may swap any card. Refresh the "
                                   "mask each round and retain the best-S deck for the final K descent.",
                              rounds="Two thirds of available CPU divided by a four-call round, rounded "
                                     "down. Stop restarting on S=0 and hand off to unmodified K with "
                                     "all remaining time."),
               agreement=dict(starts=48, rounds=1, cap_cpu_s=62, leads="Compare both subsets on the "
                              "best-S finisher, and give the original deck's accuracy on the same "
                              "slots as well as its overall accuracy.",
                              equivalent="A wrong card counts at an unused reset position when swapping "
                                         "its glyph into the planted deck still exactly re-encrypts the "
                                         "planted nine texts. A full selected legal key reproducing all "
                                         "planted text and glyphs also certifies its whole deck.",
                              pass_rule="At least 85% right and a gap of at least 15 percentage points "
                                        "on at least 3 of 4 sheets. Both subsets must be nonempty. "
                                        "Stop on a miss with no retuning or rerun."),
               repair=dict(starts=[48, 64], cap_cpu_s=PILOT_CAP, baseline="Frozen K from identical "
                           "scrambles and paired seeds.", pass_rule="At least 5/8 reads at 98% plus "
                           "full legal replay and two more reads than K."),
               site=dict(starts=48, per_site_cpu_s=SETTINGS[3], sheet_cap_cpu_s=SCREEN_CAP,
                         rank="Lowest S, then ascending site.", legal="Exclude a site if its own "
                         "pull source is its predecessor.", pass_rule="Top three on every sheet to "
                         "withhold the site at P18. Otherwise supply it."),
               freeze_rule="P18 requires 1a and 1b passes. Stage 3 can proceed after 1b regardless "
                           "of P18. An explicit 1a stop closes the remaining arms.")
    command(["git", "diff", "--check"], end)


def dev_cases():
    plan = read(OUT / "PILOT_PLAN.json")
    for spec in (*plan["programs"], *plan["methods"]):
        verify(spec)
    return {tag: from_pin(spec)["case"] for tag, spec in plan["sheets"].items()}


def start_deck(case, tag, errors):
    return scramble(case["key"]["physical"], errors, "stage1", tag, errors)


def decks_in(lines, label):
    return [list(map(int, line.split()[1:])) for line in lines if line.startswith(label + " ")]


def position_correct(case, deck, whole_deck_equivalent=False):
    truth = case["key"]["physical"]
    if whole_deck_equivalent:
        return [True] * N
    unused = set(range(N)) - set(chain.from_iterable(case["glyphs"]))
    is_right = []
    for pos, (card, expected) in enumerate(zip(deck, truth, strict=True)):
        if card == expected:
            is_right.append(True)
        elif card in unused and expected in unused:
            other = truth.index(card)
            swap = truth[:]
            swap[pos], swap[other] = swap[other], swap[pos]
            assert replay(case["key"] | dict(physical=swap), case["plain"], case["glyphs"])
            is_right.append(True)
        else:
            is_right.append(False)
    return is_right


def counts(right, subset):
    values = [right[pos] for pos in subset]
    return dict(right=sum(values), size=len(values), rate=sum(values) / len(values) if values else None)


def agreement():
    end = begin("AGREEMENT")
    tasks = {tag: task(case, "T", "agreement", 48, start_deck(case, tag, 48), f"stage1/{tag}/48")
             for tag, case in dev_cases().items()}
    inputs, jobs = panel("AGREEMENT", tasks, 62, end)
    rows = {}
    for tag, job in jobs.items():
        row = from_pin(inputs[tag]["answer"])
        lines = output(job)
        finishers = decks_in(lines, "finisher-deck")
        scores = [int(line.split()[3]) for line in lines if line.startswith("finisher ")]
        assert len(finishers) == len(scores) == SETTINGS[0]
        leads = sorted(range(SETTINGS[0]), key=scores.__getitem__)[:SETTINGS[1]]
        leader, = decks_in(lines, "leader-deck")
        assert leader == finishers[leads[0]]
        agreed, = decks_in(lines, "agreed")
        assert agreed == [i for i in range(N) if all(finishers[k][i] == leader[i] for k in leads)]
        disagree = sorted(set(range(N)) - set(agreed))
        read_out = grading("AGREEMENT", tag, row, job)
        right = position_correct(row["case"], leader, read_out["exact_text"])
        starting = position_correct(row["case"], row["deck"])
        accepted = (len(agreed) * len(disagree) > 0 and
                    100 * sum(right[p] for p in agreed) >= 85 * len(agreed) and
                    sum(right[p] for p in agreed) / len(agreed)
                    - sum(right[p] for p in disagree) / len(disagree) >= .15 - 1e-12)
        rows[tag] = dict(agreed=counts(right, agreed), disagree=counts(right, disagree),
                         starting=counts(starting, range(N)), starting_agreed=counts(starting, agreed),
                         starting_disagree=counts(starting, disagree), agreed_positions=agreed,
                         scores=scores, leaders=leads, distinct_finishers=len(set(map(tuple, finishers))),
                         passed=accepted, read=read_out)
    passes = sum(row["passed"] for row in rows.values())
    checkpoint("AGREEMENT", status="PASS" if passes >= 3 else "STOP_NO_SIGNAL",
               passes=passes, rows=rows, cpu_s=round(sum(job["cpu_s"] for job in jobs.values()), 6))


def repair():
    end = begin("REPAIR")
    assert read(OUT / "AGREEMENT.json")["status"] == "PASS"
    tasks = {}
    for tag, case in dev_cases().items():
        for errors in (48, 64):
            deck = start_deck(case, tag, errors)
            for arm in ("C", "K"):
                name = f"{tag}-{errors}-{arm}"
                tasks[name] = task(case, arm, "pilot", errors, deck, f"stage1/{tag}/{errors}")
    inputs, jobs = panel("REPAIR", tasks, PILOT_CAP, end)
    rows = {name: grading("REPAIR", name, from_pin(inputs[name]["answer"]), job)
            for name, job in jobs.items()}
    counts = {arm: {errors: sum(row["exact_read"] for row in rows.values()
                               if row["arm"] == arm and row["errors"] == errors)
                    for errors in (48, 64)} for arm in ("C", "K")}
    consensus, baseline = (sum(counts[arm].values()) for arm in ("C", "K"))
    passed = consensus >= 5 and consensus - baseline >= 2
    checkpoint("REPAIR", status="PASS" if passed else "FAIL_POWER",
               reads=counts, rows=rows, cpu_s=round(sum(job["cpu_s"] for job in jobs.values()), 6))


def screen():
    end = begin("SITE")
    assert read(OUT / "AGREEMENT.json")["status"] == "PASS"
    tasks = {tag: task(case, "H", "site-screen", 48, start_deck(case, tag, 48),
                       f"stage1/{tag}/48", site=-1) for tag, case in dev_cases().items()}
    inputs, jobs = panel("SITE", tasks, SCREEN_CAP, end)
    rows = {}
    for name, job in jobs.items():
        task_row = from_pin(inputs[name]["answer"])
        site = task_row["case"]["key"]["sites"][SPACE]
        legal = {p for p, q in enumerate(task_row["move"]) if q != (p - 1) % N}
        observed = [line.split()[1:] for line in output(job) if line.startswith("site-score ")]
        scores = {int(p): int(s) for p, s, _ in observed}
        assert legal == scores.keys()
        ranks = sorted(scores, key=lambda p: (scores[p], p))
        rows[name] = dict(legal_sites=len(ranks), scores=scores, true_site=site,
                          rank=ranks.index(site) + 1, top_three=ranks[:3], cpu_s=job["cpu_s"])
    withhold = all(row["rank"] <= 3 for row in rows.values())
    checkpoint("SITE", status="COMPLETE", choice="withheld" if withhold else "supplied",
               rows=rows, cpu_s=round(sum(job["cpu_s"] for job in jobs.values()), 6))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("plan", "agreement", "repair", "site"))
    action = parser.parse_args().action
    setup()
    {"plan": preregister, "agreement": agreement, "repair": repair, "site": screen}[action]()
