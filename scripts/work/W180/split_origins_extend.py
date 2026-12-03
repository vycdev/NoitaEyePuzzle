"""Complete the W180 two-run free-origin menu beyond its three pilot periods."""

import json
import resource
import sys
import time
from pathlib import Path

from clock import prefix_shuffle
from screen import ARMS, NOTE, PERIODS, ROOT, digest, read_inputs, utc, write_receipt
from split_origins import BODY_INDICES, PERIODS as PILOT, evaluate


def run_frames(bodies, physical, verify, label, periods):
    frames = {}
    for name, trim in ARMS.items():
        subset = [bodies[index][trim:] for index in BODY_INDICES]
        replay = [physical[index][trim:] for index in BODY_INDICES]
        rows = []
        for period in periods:
            rows.append(evaluate(subset, replay, period, verify))
            if len(rows) % 5 == 0:
                print(f"Finished {label} {name} through period {period}", flush=True)
        frames[name] = rows
    return frames


def main():
    _, hard = resource.getrlimit(resource.RLIMIT_CPU)
    resource.setrlimit(resource.RLIMIT_CPU, (1000, hard))
    start, clock = utc(), time.perf_counter()
    note = NOTE.read_text()
    protocol = note.split("### Follow-up — complete the jointly relaxed", 1)[1]
    protocol = protocol.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0]
    periods = [period for period in PERIODS if period not in PILOT]
    bodies, physical, _, provenance = read_inputs()
    pilot_path = ROOT / "results/work/W180/split_origins.json"
    pilot_bytes = pilot_path.read_bytes()
    pilot = json.loads(pilot_bytes)
    assert pilot["inputs"] == provenance
    for rows in pilot["eye"].values():
        assert [row["period"] for row in rows] == list(PILOT)
        assert not any(row["triple_supports"] for row in rows)

    controls = []
    for row in pilot["nulls"]:
        seed, case = row["seed"], row["case"]
        packet, proposal = prefix_shuffle(bodies, 24, seed)
        assert all(row[field] == value for field, value in proposal.items())
        controls.append({"case": case, "seed": seed, **proposal,
                         "frames": run_frames(packet, packet, case == 0, f"null {case}", periods)})
    eye = run_frames(bodies, physical, True, "Eye", periods)

    paths = (Path(__file__), Path(__file__).with_name("split_origins.py"),
             Path(__file__).with_name("screen.py"), Path(__file__).with_name("clock.py"))
    receipt = {"start_utc": start, "end_utc": utc(), "inputs": provenance,
               "python": sys.version.split()[0], "pilot_sha256": digest(pilot_bytes),
               "protocol_sha256": digest(protocol.strip().encode()),
               "sources_sha256": {path.name: digest(path.read_bytes()) for path in paths},
               "wall_seconds": round(time.perf_counter() - clock, 3),
               "cpu_seconds": round(time.process_time(), 3),
               "body_indices": BODY_INDICES, "nulls": controls, "eye": eye}
    print(f"Receipt bytes: {write_receipt('split_origins_extend.json', receipt)}")


if __name__ == "__main__":
    main()
