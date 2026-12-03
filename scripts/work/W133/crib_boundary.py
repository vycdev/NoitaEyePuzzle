"""Verify the earliest chronological disclosure that falsifies each survived crib."""

import signal
from time import perf_counter

from crib import audit_census
from exact import Problem
from packets import GENERATED, LENGTH, PREFIX, RESULTS, dump, load
from run import CAP_SECONDS, PacketTimeout, packet_id, timer_expired, verify_seal


SCHEDULES = {"left": (1, 0), "right": (0, 1), "both": (1, 1)}


def prefix_packet(original, emitted, extra):
    a, b = extra
    windows = [{**window, "seen": labels[:PREFIX + amount]}
               for window, labels, amount in zip(original["windows"], emitted, extra)]
    return {**original, "arm": f"{original['arm']}.add{a:02d}-{b:02d}", "windows": windows}


def count_for(mode, entry, emitted, checked):
    direction = SCHEDULES[mode]
    max_extra = LENGTH - PREFIX

    def test(add):
        trial = prefix_packet(entry, emitted, tuple(add * k for k in direction))
        ident = packet_id(trial)
        if ident not in checked:
            answer = Problem(trial, (0, 1)).solve()
            checked[ident] = (trial, answer)
        return ident, checked[ident][1]["status"] == "SAT"

    assert test(0)[1]
    endpoint, feasible = test(max_extra)
    if feasible:
        return {"first_reject": None, "boundaries": [endpoint]}
    low, high = 0, max_extra
    while high - low > 1:
        mid = (low + high) // 2
        if test(mid)[1]:
            low = mid
        else:
            high = mid
    return {"first_reject": high, "boundaries": [test(low)[0], test(high)[0]]}


def audit_boundaries(checked, names):
    # A joint result is enough for the mathematical endpoint. The independent
    # census executable also computes both local counts before the joint count.
    # Provide all three exact primary-route results for that physical replay.
    packets = []
    solved = {}
    for ident in sorted(names):
        packet, joint = checked[ident]
        packets.append(packet)
        solved[ident] = {"models": {
            "left": Problem(packet, (0,)).solve(), "right": Problem(packet, (1,)).solve(), "joint": joint,
        }}
    return audit_census(packets, solved)


def main():
    started = perf_counter()
    commitment = verify_seal("crib", GENERATED / "crib.public.json", GENERATED / "crib.forecasts.json")
    receipt = load(RESULTS / "crib.json")
    assert all(receipt[key] == value for key, value in commitment.items())
    public = load(GENERATED / "crib.public.json")
    answers = load(GENERATED / "crib.answers.json")
    survivors = [entry for entry in public if entry["arm"] != "plant"
                 and receipt["rows"][packet_id(entry)]["assignments"][2]]
    signal.signal(signal.SIGPROF, timer_expired)
    checked, boundary_names, rows = {}, set(), {}
    for entry in survivors:
        ident = packet_id(entry)
        emitted = answers[entry["case"]]["emissions"]
        signal.setitimer(signal.ITIMER_PROF, CAP_SECONDS)
        try:
            result = {mode: count_for(mode, entry, emitted, checked) for mode in SCHEDULES}
            rows[ident] = result
            for record in result.values():
                boundary_names.update(record["boundaries"])
        except PacketTimeout:
            rows[ident] = {"status": "CAP"}
        finally:
            signal.setitimer(signal.ITIMER_PROF, 0)
    audited = audit_boundaries(checked, boundary_names)
    for row in rows.values():
        if row.get("status") == "CAP":
            continue
        for result in row.values():
            counts = [audited["rows"][name]["joint"] for name in result["boundaries"]]
            result["joint_counts"] = counts
            if None in counts:
                result["status"] = "CAP"
            else:
                assert counts[0] > 0
                assert len(counts) == 1 or counts[1] == 0
    dump(RESULTS / "crib_boundary.json", {
        "commitment": commitment, "rows": rows, "primary_queries": len(checked),
        "audited_boundaries": len(boundary_names), "audited_witnesses": audited["witnesses"],
        "audited_emissions": audited["emissions"], "wall_seconds": perf_counter() - started,
    })
    print(f"Verified the disclosure boundaries of {len(rows)} survived cribs.")


if __name__ == "__main__":
    main()
