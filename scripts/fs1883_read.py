"""One frozen reading of the public window geometry, with a conditional crib charge."""

from collections import defaultdict
import json

from fs1883_geometry import LENGTHS, OUT
from fs1883_pilot import cpu, positive, score, statistics, verify_freeze
from fs1883_run import event, pin, read, write


def odds(hit, count, alarms, controls, form):
    if not form:
        hit, alarms = count - hit, controls - alarms
    return max(1, hit) / count / (max(1, alarms) / controls)


def skeleton(geometry, stats):
    from cr1768_geometry import closure, opening_edges, partition, positions, window_edges

    cells = positions(LENGTHS)
    cell_index = {p: i for i, p in enumerate(cells)}
    openings = opening_edges(geometry["opening_pairs"])
    full_windows = [tuple(w[k] for k in "isjtn") for w in geometry["windows_with_offsets"]]
    prior = partition(cells, openings + window_edges(full_windows))
    group = partition([(0, i) for i in range(len(LENGTHS))],
                      [((0, i), (0, j)) for i, _, j, _, _ in full_windows])
    blocks = defaultdict(list)
    messages = {}
    for i, row in enumerate(stats["fields"]["messages"]):
        spans = []
        for k, run in enumerate(row):
            s, end = run["physical"]
            start = s
            clock = run["clock"]
            # A chosen zero-difference internal gap may be assigned fixed
            # wording as a parsimonious completion. Leading fields stay unknown.
            if k and run["difference"] == 0:
                start -= run["physical_gap"]
                clock -= run["reference_gap"]
            spans.append(dict(span=[start, end], clock=clock))
            for p in range(start, end):
                blocks[group[i], clock + p - start].append((i, p))
        messages[geometry["names"][i]] = dict(fixed_wording_spans=spans, field_gaps=row)

    fixed = [p for column in blocks.values() for p in column]
    edges = [(column[0], p) for column in blocks.values() for p in column[1:]]
    new_edges = [(a, b) for a, b in edges if prior[cell_index[a]] != prior[cell_index[b]]]
    p0 = partition(cells, openings)
    labels = partition(cells, openings + edges)
    choices = {}
    for p in fixed:
        i = cell_index[p]
        choices.setdefault(labels[i], i)
    seeds = sorted(choices.values())
    consistent_forks = all(labels[cell_index[a, d]] != labels[cell_index[b, d]]
                           for a, b, d in geometry["opening_pairs"])
    charge = dict(guessed_fixed_letters=len(seeds), positions_fixed=len(closure(labels, seeds)),
                  same_guesses_openings_only=len(closure(p0, seeds)),
                  stage1768_openings_only_reference=dict(guess=792, fixes=840), benchmark=840)
    return dict(messages=messages, extra_equalities=new_edges, charge=charge,
                consistent_with_opening_forks=consistent_forks,
                assumptions="One exact minimum reference clock. Internal zero-difference gaps are hypothesized fixed wording. All copy premises are conditional; earlier full-window chart conflicts still apply.",
                solver_use="Optional puzzle geometry for synthetic testing. No hard letter ties, key fit or recovery authorization.",
                guess_seed_cells=[cells[i] for i in seeds])


def stage3(revision):
    if (OUT / "STAGE3.json").exists() or (OUT / "READ_STARTED.json").exists():
        raise RuntimeError("The one geometry reading was already started")
    event(3, "start", freeze_revision=revision)
    t0 = cpu()
    manifest = verify_freeze(revision)
    pilot = read(OUT / "STAGE2.json")
    assert pilot["freeze_revision"] == revision and pilot["rule"] == manifest["rule"]
    write("READ_STARTED.json", dict(freeze_revision=revision, powered=pilot["powered"]))
    path = OUT / "STAGE0.json"
    source = path.read_bytes()
    assert pin(path, source) in manifest["pins"]
    geometry = json.loads(source)
    assert all(geometry["checks"].values())
    stats = statistics(geometry["trimmed_windows"], witness=True)
    row = dict(statistics=stats, geometry_passes=1, key_fit=False, readable_text=False,
               rule=manifest["rule"], freeze_revision=revision)
    if pilot["powered"]:
        rule = manifest["rule"]
        form = positive(stats, rule)
        c = pilot["comparison"]
        row.update(status="EXPLORATORY", reading="FORM" if form else "QUOTE",
                   score=score(stats, rule["weights"]),
                   hit_and_false_alarm_counts=c,
                   odds_multiplier_form_vs_quote=odds(c["form_hits"], c["form_count"],
                                                       c["quote_alarms"], c["quote_count"], form),
                   odds_multiplier_form_vs_shifted=odds(c["form_hits"], c["form_count"],
                                                         c["null_alarms"], c["null_count"], form))
        if form:
            shape = skeleton(geometry, stats)
            write("FS1883_SKELETON.json", shape)
            row["crib_charge"] = shape["charge"]
    else:
        row.update(status="DESCRIPTIVE_ONLY", reading=None,
                   reason="Frozen power bar missed; no classifier applied to the Eye geometry.")
    write("STAGE3.json", row)
    event(3, "checkpoint", cpu_seconds=round(cpu() - t0, 3), status=row["status"],
          reading=row["reading"], geometry_passes=1)
