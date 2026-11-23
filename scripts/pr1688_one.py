"""Use the step-1681 empty-pool fallback with a retained membership stream."""

from unittest.mock import patch

import ep1681_worker as baseline
from fm1577_common import read, write
from pr1688_runtime import WORK


def run(mode, request, output, deadline):
    baseline.WORK = WORK
    baseline.LIBRARY = WORK / "tmp/reopen.dylib"
    data = read(request)
    if mode == "backbone":
        result = baseline.backbone(data["packet"], data["key"], output, deadline, data["per_row_seconds"])
    else:
        old_score = baseline.score_union

        def retain(packet, key, distinct, fixed, language, stop, report):
            score = old_score(packet, key, distinct, fixed, language, stop, report)
            if score["status"] != "COMPLETE":
                return score
            target = output.with_suffix(".one")
            with target.open("wb") as stream:
                for reading, (row, replacement) in distinct.items():
                    stream.write(bytes([row % 256]))
                    stream.write(bytes(replacement or [0]*packet["n"]))
                    stream.write(b"".join(reading))
            return score | dict(stored_fallback=True, scoring_fixed=fixed,
                                sweep=dict(distinct_texts=len(distinct)))

        with patch.object(baseline, "score_union", retain):
            result = baseline.union_pool(data, output, deadline)
    write(output, result)
