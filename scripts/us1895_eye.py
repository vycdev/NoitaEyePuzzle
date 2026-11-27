"""Transfer only arithmetic from published step-1893 Eye aggregates."""

from collections import defaultdict
from math import ceil, factorial, log2

from us1895_common import OLD, OUT, checkpoint, cpu, read


def envelope(rows):
    fields = ("margin_bits", "crossing_letters", "threshold_ratio_at_918")
    return {key: [min(r[key] for r in rows), max(r[key] for r in rows)] for key in fields}


def run():
    start = cpu()
    checkpoint("STAGE3_START")
    historical = read(OLD / "un1893_STAGE2.json")
    ladder = read(OUT / "us1895_STAGE2.json")
    assert historical["classes"]["hard"] == 918 and historical["a"] == 27
    latest = ladder["largest"]
    cells = [r for r in ladder["cells"] if r["n"] == latest]
    best_exact_stress = max((ratio for c in cells for ratio in c["exact_seed_ratios"]), default=None)
    exact_loss_stress_lower = max((lower / c["predicted"] for c in cells if c["predicted"]
                                   for lower in c["lower_bounds"] if lower is not None), default=None)
    stress = (max(c["ratio"] for c in cells if c["ratio"] is not None)
              if ladder["status"] == "PASSED" else best_exact_stress)
    extra_naming = log2(factorial(historical["a"]))
    q_credit = historical["classes"]["hard"] * (log2(historical["n"]-1)-log2(historical["a"]))
    ranges = defaultdict(list)
    for old in historical["rows"]:
        if old["layer"] != "hard" or old["family"] not in ("L1249", "W4"):
            continue
        assert old["independent_letters"] == 918
        # The original rate is retained since the toy output-null law is
        # itself under test. An extra orbit charge is a sensitivity, since
        # named assignments are already in the old withheld-site count.
        base = old["estimates"]["study_primary"]["key_bits"]
        d = old["redundancy_bits_per_class"]
        for name, k, multiplier in (
            ("historical", base, 1),
            ("extra_27_factorial", base + extra_naming, 1),
            ("ratio_stress", base, stress),
            ("ratio_and_extra_27_factorial", base + extra_naming, stress),
            ("censored_ratio_lower", base, exact_loss_stress_lower),
            ("censored_ratio_lower_and_extra_27_factorial", base + extra_naming,
             exact_loss_stress_lower),
        ):
            if multiplier is None:
                continue
            ranges[old["family"], old["lang"], old["sites"], name].append(
                dict(margin_bits=918*d-multiplier*k,
                     crossing_letters=ceil(multiplier*k/d),
                     threshold_ratio_at_918=918*d/k))
    out = [dict(family=family, lang=lang, sites=sites, scenario=name, **envelope(values))
           for (family, lang, sites, name), values in ranges.items()]
    checkpoint("STAGE3", input="Step 1893 hard-class aggregate, same public held-out source estimates",
               calibrated=ladder["status"] == "PASSED", largest_n=latest, worst_exact_seed_ratio=best_exact_stress,
               worst_censored_ratio_lower=exact_loss_stress_lower, multiplier=stress,
               censored_transfer="Strict lower bound from the toy, shown as an arithmetic sensitivity. "
                                 "The unpowered six-card sample does not validate transfer.",
               extra_27_factorial_bits=extra_naming,
               guarded_output_rate_credit_if_iid_assumed=q_credit,
               rate_credit_applied=False, ranges=out, cpu_seconds=cpu()-start)


if __name__ == "__main__":
    run()
