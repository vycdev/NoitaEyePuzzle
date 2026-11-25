"""Report-only split for width trials that ended with incomplete proposals."""
from time import process_time

import numpy as np

from w83_1758_common import answer_path
from w83_1758_run import solver_file
from w83_1758_runtime import OUT, begin, checkpoint, pin, read, setup


def capped_starts():
    setup()
    begin("CAPPED_ORACLE")
    start = process_time()
    cases = {}
    for width in (4, 8, 6):
        for lang in ("en", "fi"):
            tag = f"w{width}-{lang}"
            grade = read(OUT / f"GRADE_{tag}.json")
            if not grade or grade["status"] != "MISS":
                continue
            decision = read(OUT / f"DECISION_{tag}.json")
            assert decision["decision_locked_before_oracle"]
            proposal = read(OUT / f"PROPOSAL_{tag}.json")
            answer = read(answer_path(tag))
            weights = []
            for index, timing in sorted(proposal["starts"].items()):
                raw = solver_file(f"{tag}-start{int(index):02d}", "npz")
                if not raw.is_file():
                    continue
                with np.load(raw, allow_pickle=False) as data:
                    q = data["q"].tolist()
                names_wrong = sum(a != b for a, b in zip(q, answer["q"], strict=True))
                weights.append(dict(start=int(index), wrong_soft_reset_names=names_wrong,
                                    worker_status=timing["status"], weights=pin(raw)))
            cases[tag] = dict(
                status=decision["status"], started=len(proposal["starts"]),
                completed=proposal["completed"], weights_reached_disk=len(weights),
                capped_after_smoothing=sum(row["worker_status"] in {"AWAKE_CAP", "CPU_CAP", "STAGE_TIME_LIMIT"}
                                           for row in weights),
                smallest_soft_name_error=min((row["wrong_soft_reset_names"] for row in weights), default=None),
                selected=grade["oracle"],
                repair_queried=bool(decision["phases"]),
                raw_reset_diagnostics=weights,
            )
    checkpoint("CAPPED_ORACLE", status="REPORT_ONLY", cases=cases, cpu_seconds=process_time()-start)


if __name__ == "__main__":
    capped_starts()
