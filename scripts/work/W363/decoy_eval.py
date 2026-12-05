"""Measure language calls on decoy banks and bound directional cutoffs."""

from bisect import bisect_left, bisect_right
from collections import Counter
import gzip
import math
import time

from corpus import digest, read_json
from decoy import CELLS, DATA, EVAL_COUNT, KINDS, N_DRAWS, SOURCES, check_frozen
from run import RESULTS, cell_name, pin, save, unpack, utc


EPS = 1e-12
ARMS = {"epics": ("EN","FI"), "tales": ("TALES_EN","TALES_FI"), "common": SOURCES}
NAMES = tuple(cell_name(m,w) for m,w in CELLS)


def truth_value(source):
    return -1 if source in ("EN","TALES_EN") else 1


def source_data(tickets, predictions):
    result = {s:[] for s in SOURCES}
    for ticket,record in tickets.items():
        result[record["source"]].append(predictions[ticket])
    assert all(len(group)==EVAL_COUNT for group in result.values())
    return result


def rates(rows, source, selector=None):
    truth = truth_value(source)
    given = [row["natural"][1] if selector is None else selector(row["natural"][0]) for row in rows]
    natural = {"n":len(rows), "correct":given.count(truth), "wrong":given.count(-truth)}
    decoy = {}
    for kind in KINDS:
        counts = Counter()
        for row in rows:
            set_rows = row["decoys"][kind]
            assert len(set_rows) == N_DRAWS
            calls = [(original if selector is None else selector(value), changed) for value,original,changed in set_rows]
            counts["n"] += len(calls)
            counts["banks"] += 1
            counts["banks_called"] += any(call != 0 for call,_ in calls)
            counts["single_called"] += sum(call !=0 for call,_ in calls)
            counts["changed"] += sum(changed for _,changed in calls)
            counts["changed_called"] += sum(changed and call !=0 for call,changed in calls)
            counts["banks_with_changed"] += any(changed for _,changed in calls)
            counts["banks_changed_called"] += any(changed and call !=0 for call,changed in calls)
        decoy[kind] = dict(counts)
    return dict(natural=natural,decoy=decoy)


def ratio(counts, field, total):
    return counts.get(field,0) / counts[total]


def qualifies(by_source):
    return all(
        ratio(group["natural"],"correct","n") >= .30 and ratio(group["natural"],"wrong","n") <= .05
        and all(ratio(group["decoy"][k],"banks_called","banks") <= .05 for k in KINDS)
        for group in by_source.values()
    )


def oracle(named_sources, rows_by_source):
    natural = {s:sorted(row["natural"][0] for row in rows_by_source[s]) for s in named_sources}
    keep = {s:math.ceil(.30*len(values)) for s,values in natural.items()}
    neg = [s for s in named_sources if truth_value(s)==-1]
    pos = [s for s in named_sources if truth_value(s)==1]
    lower = max(natural[s][keep[s]-1] for s in neg)
    upper = min(natural[s][-keep[s]] for s in pos)

    # Independently inspect every natural score breakpoint by binary search.
    cuts = sorted({value for values in natural.values() for value in values})
    first = next(cut for cut in cuts if all(bisect_right(natural[s],cut+EPS)>=keep[s] for s in neg))
    last = next(cut for cut in reversed(cuts) if all(len(natural[s])-bisect_left(natural[s],cut-EPS)>=keep[s]
                                                   for s in pos))
    assert abs(first-lower)<=EPS and abs(last-upper)<=EPS
    lower,upper = first,last
    feasible = lower + EPS < upper - EPS
    output = {"cutoffs":[lower,upper],"feasible_retention":feasible,"breakpoints":len(cuts)}
    if not feasible:
        return output

    def choose(score):
        return -1 if score <= lower+EPS else 1 if score >= upper-EPS else 0

    cuts_results = {s:rates(rows_by_source[s],s,choose) for s in named_sources}
    for s in named_sources:
        assert cuts_results[s]["natural"]["correct"] >= keep[s]
        # An independently counted bank emits if an extreme crosses either cutoff.
        for kind in KINDS:
            states = [row["decoys"][kind] for row in rows_by_source[s]]
            accepted = sum(min(value for value,_,_ in bank)<=lower+EPS or
                           max(value for value,_,_ in bank)>=upper-EPS for bank in states)
            assert accepted == cuts_results[s]["decoy"][kind]["banks_called"]
    output.update(by_source=cuts_results, qual=qualifies(cuts_results))
    return output


def evaluate():
    began = time.monotonic()
    frozen = check_frozen()
    pre = read_json(DATA/"prepare.json")
    seal = read_json(DATA/"seal.json")
    replay = read_json(DATA/"replay.json")
    evaluator = DATA/"evaluator.json.gz"
    assert pin(DATA/"seal.json") == replay["seal"]
    assert pin(DATA/"predictions.json.gz") == seal["predictions"]
    assert pin(evaluator) == pre["evaluator"]
    assert digest(gzip.decompress(evaluator.read_bytes())) == replay["evaluator_payload_sha256"]
    data = source_data(unpack(evaluator),unpack(DATA/"predictions.json.gz"))
    metrics = {}
    for name in NAMES:
        selected = {s:[row[name] for row in group] for s,group in data.items()}
        fixed = {s:rates(rows,s) for s,rows in selected.items()}
        bound = {arm:oracle(sources,selected) for arm,sources in ARMS.items()}
        passes = {arm:qualifies({s:fixed[s] for s in sources}) for arm,sources in ARMS.items()}
        metrics[name] = dict(fixed=fixed, oracle=bound, fixed_pass=passes)
    save(RESULTS/"decoy.json", dict(
        reveal_utc=utc(), source_pins=pre["source_pins"], menu=NAMES, bank_size=N_DRAWS,
        seconds={"prepare":pre["seconds"],"score":seal["seconds"],"replay":replay["seconds"],
                 "evaluate":time.monotonic()-began},
        metrics=metrics, pre_reveal={"freeze":frozen,"seal":seal,"replay":replay},
    ))


if __name__=="__main__":
    evaluate()
