"""Record the diagnosis before the cs2122-v1 pilot begins."""

from ec2122_common import GRADED, OUT, ROOT, checkpoint, p37
from ft1578_runtime import read, verify


def conclude():
    data = read(OUT / "STAGE1.json")
    assert data["status"] == "COMPLETE"
    supply = data["supply"]
    outputs = read(GRADED / "P37_OUTPUTS.json")["outputs"]
    previous = {}
    for name, row in supply.items():
        original = read(ROOT / verify(outputs[p37()[name]["opaque"]]["output"])["path"])
        log = read(ROOT / verify(original["reader"]["journal"])["path"])
        visits = [event for event in [*log["identity"]["screen"], *log["events"]] if event["width"] == row["width"]]
        previous[name] = dict(width=row["width"], max_uninterrupted_cap_cpu_s=max(e["cap"] for e in visits),
                              old_slice_caps_cpu_s=[e["cap"] for e in visits],
                              uninterrupted_to_key_cpu_s=row["first_key_cpu_s"], correct=row["correct"])
    reads = sum(row["read"] for row in supply.values())
    if reads:
        cause = ("P37 spread reader CPU across short restarts at many sizes, while EN2's proof "
                 "refinement rounds repeatedly rebuilt completed formulas and its watchdog "
                 "undercounted active native-child CPU.")
    else:
        cause = ("The frozen reader capped at both supplied true sizes, while EN2's proof "
                 "refinement rebuilds and native CPU undercount amplified the total cost.")
    checkpoint("STAGE1_CAUSE", status="COMPLETE", cause=cause, supply_reads=reads, readers=previous,
               sampler=data["sampler"], en2_proof_overruns=read(GRADED / "STAGE2.json")[
                    "proof_allocations_overrun_by_more_than_1_cpu_s"],
               interpretation="Historical build caps were found at a guard in a later refinement "
                              "round. The per-size phase label does not report where most CPU was spent.",
               hardware_source="https://github.com/apple-oss-distributions/xnu/blob/main/osfmk/kern/bsd_kern.c")


if __name__ == "__main__":
    conclude()
