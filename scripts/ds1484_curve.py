"""Fit a paired, right-censored certificate-time curve for the puzzle decks."""
from math import exp, log
from statistics import median

from ds1484_run import DC, DL, FG, OUT, PANEL, checked, checkpoint, read


def thin(row):
    selected = row.get("C1")
    return dict(source=row.get("tag"), status=row.get("status"),
                first=row.get("first_certificate_seconds") if (row.get("first_certificate_seconds") or 0) > 0 else None,
                observed_seconds=row.get("native_seconds", row.get("elapsed_seconds", row["timing"].get("awake_seconds"))),
                certificates=row.get("certificates", row.get("eligible_distinct")),
                best=row.get("best_correct", row.get("best_retained_correct")),
                correct=selected["correct"] if selected else None,
                cap=row.get("budget", row["timing"].get("budget_seconds")))


def archive_rows():
    graded = read(FG / "JOB_GRADE.json")["cases"]
    seals = {row["case"]: row["file"] for row in read(FG / "JOB_SEALED_OUTPUTS.json")["case_seals"]}
    stage31 = read(DC / "STAGE1.json")["cases"]
    table = {}
    for name in PANEL:
        past = checked(seals[name])
        numbers, = [row for row in past["evaluations"] if row["seconds"] == 1200]
        assert numbers["selected"]["rank"] == 1
        legacy = dict(status=past["native_status"], first=numbers["selected"]["seconds"],
                      observed_seconds=past["native_seconds"], certificates=numbers["certificates"],
                      best=graded[name][0]["correct"], correct=graded[name][0]["correct"], cap=1200,
                      receipt=seals[name])
        p29 = DL / f"CASE_replay_F1_29_{name}.json"
        entry = dict(legacy29=legacy)
        if p29.is_file():
            entry["F1_29"] = thin(read(p29)) | {"receipt": str(p29)}
        for arm in ("F1", "F2"):
            path = DL / f"CASE_ladder_31_{arm}_{name}.json"
            entry[f"{arm}_31"] = thin(read(path)) | {"receipt": str(path)}
        if name in stage31:
            entry["clause31"] = thin(stage31[name]["clause"])
        table[name] = entry
    return table


def statistic(rows):
    """Treat timing caps as lower bounds and preserve terminal failures separately."""
    from scipy.optimize import brentq, minimize, minimize_scalar
    from scipy.special import log_ndtr
    import numpy as np

    if not any(event for _, _, event in rows):
        return None
    x, y, event = np.array(rows).T
    event = event.astype(bool)

    def negative_log_likelihood(beta, log_sigma):
        scaled = (y - beta*x) / exp(log_sigma)
        return float((log_sigma + scaled[event]**2/2).sum() - log_ndtr(-scaled[~event]).sum())

    opt = minimize(lambda v: negative_log_likelihood(*v), [1., 0.],
                   bounds=[(-12, 20), (-7, 5)], method="L-BFGS-B")
    if not opt.success or not (-11.99 < opt.x[0] < 19.99 and -6.99 < opt.x[1] < 4.99):
        return None

    def profile(beta):
        ceiling = max(8, log(1 + max(abs(y - beta*x))) + 8)
        return minimize_scalar(lambda s: negative_log_likelihood(beta, s), method="bounded",
                               bounds=(-12, ceiling)).fun

    # Conditional likelihood limits can be very wide for a single event.
    # Bracket the likelihood crossing instead of reporting a grid edge as a limit.
    beta = float(opt.x[0])

    def outside_profile(value):
        return 2*(profile(value) - opt.fun) - 3.841459

    def edge(direction):
        step = .5
        while abs(candidate := beta + direction*step) < 700:
            if outside_profile(candidate) > 0:
                return exp(brentq(outside_profile, *sorted([beta, candidate])))
            step *= 2
        return None

    return dict(beta=beta, factor=exp(beta), log_noise_scale=float(exp(opt.x[1])),
                events=int(event.sum()), capped=int((~event).sum()),
                profile_95_factor=[edge(-1), edge(1)])


def growth(table, engine):
    individual, fit_groups, baselines = {}, {}, []
    # A frontier timing proxy can describe the clause observations, but it
    # cannot identify the effect of another card on the clause solver itself.
    defensible = engine == "F2"
    for name, row in table.items():
        baseline = row.get("F1_29", row["legacy29"])
        baselines.append(baseline["first"])
        observations, numeric = {}, []
        for n in (30, 31):
            label = "clause31" if engine == "clause" and n == 31 else f"{engine}_{n}"
            trial = row.get(label)
            if trial is None:
                continue
            first = trial["first"]
            end = min(trial["observed_seconds"], trial["cap"])
            terminal = first is None and trial["status"] in ("ALL", "UNSAT", "BEAM_EXHAUSTED")
            if not first and end <= 0:
                continue
            value = log((first or end) / baseline["first"])
            observations[str(n)] = dict(factor_per_card=exp(value / (n - 29)), event=first is not None,
                                        terminal=terminal, time=first or end)
            if not terminal:
                numeric.append((n-29, value, first is not None))
        fit_groups[name] = numeric
        individual[name] = dict(baseline=baseline, observations=observations)
    fit = statistic([row for group in fit_groups.values() for row in group])
    for n in (30, 31):
        rows = [row["observations"][str(n)] for row in individual.values() if str(n) in row["observations"]]
        if len(rows) == len(PANEL) and rows:
            observed_factors = [r["factor_per_card"] for r in rows]
            if n == 30:
                lower30 = median(observed_factors)
            else:
                lower31 = median(observed_factors)
        elif n == 30:
            lower30 = None
        else:
            lower31 = None
    if fit is not None:
        leave_one = {name: statistic([val for other, vals in fit_groups.items() if other != name for val in vals])
                     for name in PANEL}
        fit.update(median31_seconds=median(baselines)*exp(2*fit["beta"]),
                   leave_one_text_out={name: None if row is None else row["factor"] for name, row in leave_one.items()})
    settings = ("30/31 use F2, so the frontier width and in two cases the mask width change at 30."
                if engine == "F2" else
                "30/31 use clause timing, with two unrun 31 points and a frontier proxy at 29. The fit cannot isolate clause time growth.")
    return dict(status="ESTIMATED" if fit is not None else "UNIDENTIFIED", fit=fit, case_bounds=individual,
                lower_median_factor_29_to_30=lower30, lower_median_factor_29_to_31=lower31,
                identifies_engine_projection=defensible and fit is not None,
                comparison="29-card F1 when available, 32-bit same-width for other texts. " + settings +
                " The fit excludes terminal failures and uses search caps as right censoring.",
                reason=None if fit is not None else "The available observations did not identify a finite per-card estimate.")


def curve():
    table = archive_rows()
    stage2 = read(OUT / "STAGE2.json")
    for name, cells in stage2["cases"].items():
        if name != "null":
            for engine, result in cells.items():
                table[name][f"{engine}_30"] = thin(result)
    fit = {engine: growth(table, engine) for engine in ("F2", "clause")}
    f1 = (table["en0"]["F1_31"]["first"] / table["en0"]["F1_29"]["first"])**0.5
    eligible = [(data["fit"]["median31_seconds"], engine)
                for engine, data in fit.items() if engine in stage2["passing_engines"] and data["identifies_engine_projection"]
                and data["fit"]["median31_seconds"] <= 8 * 3600]
    checkpoint("CURVE", status="COMPLETE", table=table, growth=fit,
               historical_en0_F1_factor_per_card=f1,
               long_job_engine=min(eligible)[1] if eligible else None)


if __name__ == "__main__":
    curve()
