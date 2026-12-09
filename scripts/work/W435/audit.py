"""Re-read saved charts through physical pupil rows and backwards state transitions."""

import csv
from collections import Counter
from prepare import GEN, OUT, ROOT
from guarded import model_holds
from onehot import independent_base
from w435_grades import decision, stats
from support import ANCHOR, LABELS, cpu, load, save, sha

NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
CUTOFF = 62


def triangle(y, column, orientation):
    if orientation == "up":
        return ((y, column), (y, column + 1), (y + 1, column))
    assert orientation == "down"
    return ((y + 1, column + 2), (y + 1, column + 1), (y, column + 2))


def extract(pupils):
    result = []
    for y in range(0, len(pupils), 2):
        a, b = map(len, pupils[y:y + 2])
        row = []
        for x in range(0, max(a, b), 3):
            kinds = []
            if x + 1 < a and x < b:
                kinds.append("up")
            if x + 2 < min(a, b):
                kinds.append("down")
            for kind in kinds:
                first, second, third = (pupils[r][c] for r, c in triangle(y, x, kind))
                row.append(25 * first + 5 * second + third)
        result.append(row)
    return result


def sources():
    derived = ROOT / "data/derived"
    pin = load(OUT / "preflight.json")
    assert all(sha(derived / name) == digest for name, digest in pin["carriers"].items())
    template = load(derived / "messages.json")["messages"]
    indexed = {name: [] for name in NAMES}
    with (derived / "trigrams.csv").open(newline="") as stream:
        for index in csv.DictReader(stream):
            indexed[index["message"]].append(index)
    for name in NAMES:
        eye = extract(template[name]["rows"])
        expected = [int(entry["value"]) for entry in indexed[name]]
        assert [g for row in eye for g in row] == expected == template[name]["values"]
    return template, indexed


def reconstruct(packet, template, indexed):
    output = []
    for name, panel in zip(NAMES, packet, strict=True):
        physical = [[None for _ in row] for row in template[name]["rows"]]
        index = 0
        for pair, row in enumerate(panel):
            for local, value in enumerate(row):
                record = indexed[name][index]
                assert (int(record["index"]), int(record["row_pair"])) == (index, pair)
                block, orientation = divmod(local, 2)
                kind = ("up", "down")[orientation]
                assert kind == record["type"]
                digits = (value // 25, value // 5 % 5, value % 5)
                for (y, x), digit in zip(triangle(2 * pair, 3 * block, kind), digits, strict=True):
                    assert physical[y][x] is None
                    physical[y][x] = digit
                index += 1
        assert index == len(indexed[name]) and all(None not in row for row in physical)
        scanned = extract(physical)
        assert scanned == panel
        output.append(scanned)
    return output


def target(packet, phase):
    framed = {}
    for panel_index, panel in enumerate(packet):
        cursor = 0
        for row_index, row in enumerate(panel):
            for local in range(phase, len(row) - 2, 3):
                raw = cursor + local
                if raw >= CUTOFF:
                    key = f"{panel_index}:{row_index}"
                    framed.setdefault(key, []).append((raw, tuple(row[local:local + 3])))
            cursor += len(row)
    return framed


def link(triplet, chart):
    profile = Counter(chart[g] for g in triplet)
    if len(profile) == 3:
        return ()
    if len(profile) == 1:
        return None
    doubled = next(c for c, count in profile.items() if count == 2)
    missing = (set(range(3)) - profile.keys()).pop()
    return doubled, missing


def chart_audit(frame, chart, path_given=None):
    assert set(chart) == set(LABELS) and set(chart.values()) == {0, 1, 2} and chart[ANCHOR] == 0
    omitted, paths = {}, {}
    if path_given is not None:
        assert set(path_given) == set(frame)
    for row, tape in frame.items():
        exits = {0, 1, 2}
        events = [link(word, chart) for _, word in tape]
        kept = len(tape)
        for i in range(len(tape) - 1, -1, -1):
            event = events[i]
            if event is None or (event and event[1] not in exits):
                break
            if event:
                exits = {event[0]}
            kept = i
        if kept:
            omitted[row] = [raw for raw, _ in tape[:kept]]
        states = [min(exits) if path_given is None else path_given[row][0]]
        for event in events[kept:]:
            if event:
                assert states[-1] == event[0]
                states.append(event[1])
            else:
                assert event == ()
                states.append(states[-1])
        if path_given is not None:
            assert kept == 0 and list(path_given[row]) == states
        paths[row] = states
    return sum(map(len, omitted.values())), omitted, paths


def normalized(raw):
    return {int(g): c for g, c in raw.items()}


def model_for(frame, chart, states):
    values = [chart[g] for g in LABELS]
    for key in frame:
        values.extend(states[key])
    return [3 * i + c + 1 if c == val else -(3 * i + c + 1)
            for i, val in enumerate(values) for c in range(3)]


def main():
    start = cpu()
    ready = load(OUT / "preflight.json")
    campaign = load(OUT / "campaign.json")
    proof_replay = load(OUT / "proof_replays.json")
    assert campaign["state"] != "running"
    maximum = min(5.0, 650 - campaign["replay_cpu_seconds"] - proof_replay["cpu_seconds"])
    packet_path = GEN / "masked_packets.json"
    assert sha(packet_path) == ready["packet_sha256"]
    packets = load(packet_path)
    template, indexed = sources()
    physical = {}
    best = {}
    checked_witnesses = []
    additional = {}
    attempts = 0
    complete = True
    records = sorted(campaign["records"], key=lambda record: (
        0 if record["status"] == "SAT" and not record["packet"].startswith("positive_")
        else 1 if record["status"] == "SAT" else 2
    ))
    for record in records:
        if cpu() - start > maximum - 0.1:
            complete = False
            break
        ticket, phase = record["packet"], record["phase"]
        if ticket not in physical:
            packet = reconstruct(packets[ticket], template, indexed)
            physical[ticket] = packet
        frame = target(physical[ticket], phase)
        path_name = record["trace"]
        if not path_name:
            continue
        path = GEN / path_name
        assert sha(path) == record["trace_sha256"]
        trial = load(path)
        fields = {field: trial[field] for field in ("seed_chart", "last_hint") if trial.get(field)}
        if record["status"] == "SAT":
            witness_path = OUT / record["witness"]
            assert sha(witness_path) == record["witness_sha256"]
            witness = load(witness_path)
            assert witness["packet"] == ticket and witness["phase"] == phase
            assert witness["cutoff"] == CUTOFF
            assert chart_audit(frame, normalized(witness["chart"]), witness["states"])[0] == 0
            checked_witnesses.append(witness_path.name)
            fields["selected_witness"] = witness["chart"]
        for field, raw_chart in fields.items():
            chart = normalized(raw_chart)
            count, omitted, paths = chart_audit(frame, chart)
            attempts += 1
            key = f"{ticket}:{phase}"
            if key not in best or count < best[key]["omissions"]:
                best[key] = {"omissions": count, "omitted_raw_by_row": omitted, "source": field,
                             "trace": path.name}
            if count == 0 and proof_replay["phase_status"][key] != "SAT":
                assert proof_replay["phase_status"][key] == "UNKNOWN"
                if maximum - (cpu() - start) < 0.25:
                    complete = False
                    continue
                chart_audit(frame, chart, paths)
                base, _ = independent_base(frame)
                model_holds(base, (), model_for(frame, chart, paths))
                out = OUT / f"{ticket}_p{phase}_audit_witness.json"
                save(out, {"packet": ticket, "phase": phase, "cutoff": CUTOFF,
                           "chart": chart, "states": paths})
                additional[key] = {"file": out.name, "sha256": sha(out)}
    checked_phases = {}
    for key, status in proof_replay["phase_status"].items():
        ticket, phase = key.split(":")
        checked_phases[ticket, int(phase)] = "SAT" if key in additional else status
    arms = stats(checked_phases)
    report = {"complete": complete, "traces_examined": len(best), "chart_checks": attempts,
              "rebuilt_packets": len(physical), "selected_witnesses": checked_witnesses,
              "additional_witnesses": additional, "best_by_phase": best,
              "arms": arms, "decision": decision(arms), "cpu_seconds": cpu() - start}
    save(OUT / "independent_replay.json", report)
    print("Physical audit:", {key: value for key, value in report.items()
                              if key not in ("best_by_phase", "arms")})


if __name__ == "__main__":
    main()
