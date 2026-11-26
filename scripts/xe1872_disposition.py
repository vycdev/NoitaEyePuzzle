"""Identify exact archived scores and record the inventory before qualification."""
from xe1872_runtime import checkpoint, read, write

ALREADY_READ = {
    1840: ("Step 1842 panel C reused the 15 targets and exact Poisson-binomial score. Its published decision also includes the renaming tail.",
           "editneigh2_1842_20261126/EYE.json"),
    1844: ("Step 1845 arm A reused the identical repeat-bearing pair maximum and both anchors. Its shift seed, control reference and Eye cutoff changed.",
           "endfield2_1845_20261126/EYE.json"),
}
CLOSED = {
    1781: "The protocol did not declare a relabeling false-alarm cap.",
    1782: "Matched relabeling false alarms exceed 8/40 in all six cells.",
    1847: "The Finnish free-move false alarms exceed 1/10.",
    1854: "The advance-cycle pilot has fewer than half hits in every plant cell.",
    1803: "The first-return hazard pilot has zero hits in every plant cell.",
    1826: "Neither the whole-order nor the first-20 pilot reaches half in any plant cell.",
}
OPEN = {
    1848: "The parent development chose no eligible score but named distinct endpoints as its closest preregistered variant.",
    1850: "Same endpoint score, threshold and draw bank as 1848. Reuse one Eye reading.",
    1852: "The primary K=32 geometric-order maximum stayed closed.",
    1769: "Step 1770 reused occurrence geometry, then scored empty domains and matching. It never scored the step 1769 pair fraction.",
    1800: "Step 1799 measured residue counts and Pearson dispersion. Step 1800 never applied its frozen front-move projection to that profile.",
    1856: "Step 1859 used separate A and B maxima and class references. The 170-rule joint score with its pooled references stayed closed.",
}


def archived_readings():
    panel = read(ALREADY_READ[1840][1])["scores"]["c_other_s3"]
    closing = read(ALREADY_READ[1844][1])["arms"]["A"]
    count_path = "countfield2_1859_20261126/cf1859_stage3.json"
    count = read(count_path)["rows"]
    return {
        "1840": dict(receipt=ALREADY_READ[1840][1], step=1842, score=panel["hits"],
                     cases=panel["cases"], flag=panel["flag"],
                     tails={name: panel[name]["tail"]["decimal"]
                            for name in ("poisson_binomial", "renaming")}),
        "1844": dict(receipt=ALREADY_READ[1844][1], step=1845, score=closing["score"],
                     anchors=closing["anchor_scores"], tail=closing["tail"],
                     flag=closing["pass_eye"]),
        "1859": dict(receipt=count_path, step=1859, classes={
            name: dict(score=row["raw_score"], flag=row["flag"],
                       tails={kind: tail["p"] for kind, tail in row["tails"].items()})
            for name, row in count.items()}),
    }


if __name__ == "__main__":
    inventory = read("exploreye_1871_20261126/xe1871_stage0.json")
    entries = {}
    for item in inventory["candidate_pins"]:
        step = item["step"]
        if step in ALREADY_READ:
            status, reason = "ALREADY_READ", ALREADY_READ[step][0]
        elif step in CLOSED:
            status, reason = "CLOSED", CLOSED[step]
        else:
            status, reason = "OPEN", OPEN[step]
        entries[step] = dict(disposition=status, reason=reason, inventory_fact=item["fact"])
    assert len(entries) == len(CLOSED) + len(OPEN) + len(ALREADY_READ) == 14
    write("inventory", dict(candidates=entries, archived=archived_readings(),
         nearby_receipts={
             1769: ["resetname_1770_20261125/STAGE3.json", "resetres_1769_20261125/STAGE3.json"],
             1800: ["gaplayout_1799_20261126/EYE_PROFILE.json", "gaplayout_1799_20261126/B4.json",
                    "siteanchor_1800_20261126/STAGE3.json"],
             1856: ["countfield2_1859_20261126/cf1859_protocol.json", "countfield_1856_20261126/STAGE3.json"]}))
    checkpoint("stage0_complete", stage=0, already_read=len(ALREADY_READ), closed=len(CLOSED),
               open=len(OPEN), eye_glyph_files_opened=0)
