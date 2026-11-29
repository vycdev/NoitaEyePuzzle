"""Compare opened two-mover search paths with the planted reader-site paths."""

from collections import Counter

from tm2084_run import OUT, ROOT, checkpoint, opened_cases, pair_output, read, verify
from dr2012_model import IDENTITY, N
from tm2073_sheets import physical_replay


def path_and_prelude(case, sites, pulls):
    """Trace by moving physical cards and collect the score's mandatory bank."""
    advance = case["key"]["advance"]
    reset = case["key"]["physical"]
    to_coordinate = pow(advance, -1, N)
    physical_pulls = [[pull[p * to_coordinate % N] * advance % N for p in IDENTITY]
                      for pull in pulls]
    path, required = [], set(sites)
    for body in case["glyphs"]:
        deck, line, straight = reset.copy(), [], True
        for glyph in body:
            site = deck.index(glyph) * to_coordinate % N
            line.append(site)
            if straight:
                required.add(site)
            deck = deck[advance:] + deck[:advance]
            if site in sites:
                deck = [deck[p] for p in physical_pulls[sites.index(site)]]
                straight = False
        path.append(line)
    return path, required


def possible_fitted_banks(path, required, sites, pulls):
    """Recreate the weighted path score and bound ties when trimming to 27 sites."""
    blocked = {pull.index((site - 1) % N) for site, pull in zip(sites, pulls, strict=True)}
    weights = Counter()
    for body in path:
        for clock, site in enumerate(body):
            weights[site] += 6 if clock < 16 else 5 if clock < 36 else 4
    first = sites[0]
    dp = [0, 0]
    take = [False, False]
    for offset in range(2, N - 1):
        site = (first + offset) % N
        select = dp[offset - 2] + weights[site] + (8 * 1027 if site in required else 0)
        take.append(site not in blocked and select > dp[offset - 1])
        dp.append(select if take[-1] else dp[offset - 1])
    bank, offset = {first}, N - 2
    while offset >= 2:
        if take[offset]:
            bank.add((first + offset) % N)
            offset -= 2
        else:
            offset -= 1
    assert required <= bank and not bank & blocked
    optional = sorted(bank - required, key=lambda p: -weights[p])
    room = 27 - len(required)
    if len(optional) <= room:
        return bank, set(), 0
    cutoff = weights[optional[room - 1]] if room else max(weights[p] for p in optional) + 1
    fixed = required | {p for p in optional if weights[p] > cutoff}
    tied = {p for p in optional if weights[p] == cutoff}
    return fixed, tied, 27 - len(fixed)


def bound(counts, fixed, tied, choose):
    base = sum(counts[p] for p in fixed)
    order = sorted(counts[p] for p in tied)
    return [base + sum(order[:choose]), base + sum(order[len(order) - choose:])]


def analyze(case, hypothesis):
    sites, pulls = hypothesis["sites"], hypothesis["pulls"]
    path, required = path_and_prelude(case, sites, pulls)
    true_bank = case["key"]["sites"]
    planted = [[true_bank[a] for a in body] for body in case["plain"]]
    fixed, tied, choose = possible_fitted_banks(path, required, sites, pulls)
    actual = Counter(p for body in path for p in body)
    wrong = Counter(a for body, truth in zip(path, planted, strict=True)
                    for a, b in zip(body, truth, strict=True) if a != b)
    coverage = bound(actual, fixed, tied, choose)
    assert coverage[0] <= hypothesis["coverage"] <= coverage[1], (coverage, hypothesis["coverage"])
    first_per_body = [next((i for i, (a, b) in enumerate(zip(body, truth, strict=True), 1) if a != b), None)
                      for body, truth in zip(path, planted, strict=True)]
    w0, w1 = hypothesis["sizes"]
    return dict(sites=sites, widths=hypothesis["sizes"], mover_fires=[actual[p] for p in sites],
                width_legal_roles=[8 <= w0 <= 16 and 4 <= w1 <= 12, 8 <= w1 <= 16 and 4 <= w0 <= 12],
                bank_coverage=hypothesis["coverage"], total_site_mismatches=sum(wrong.values()),
                wrong_site_cells_counted_in_coverage=bound(wrong, fixed, tied, choose),
                first_wrong_clock_by_body=first_per_body)


def best_pair(output):
    _, marker, report = output.read_text().partition("two-mover\n")
    assert marker
    return pair_output(report)[3]


def planted_omissions(case):
    key = case["key"]
    changes = []
    for removed in case["movers"]:
        reduced = key | {"moves": {a: row for a, row in key["moves"].items() if a != removed}}
        replay, miss = physical_replay(reduced, plain=case["plain"])
        assert miss is None
        changes.append(sum(a != b for body, planted in zip(replay, case["glyphs"], strict=True)
                           for a, b in zip(body, planted, strict=True)))
    return changes


def diagnose():
    summary = read(OUT / "STAGE1.json")
    rows = {}
    for tag, (case, _, prior) in opened_cases().items():
        old = None
        if "-EN" in tag:
            old = analyze(case, best_pair(ROOT / verify(prior["run"]["output"])["path"]))
        current = None
        if summary and (run := summary["rows"][tag].get("run")) and run["exit"] == 0:
            best = best_pair(ROOT / verify(run["output"])["path"])
            if best:
                current = analyze(case, best)
        rows[tag] = dict(planted_fires=case["fires"], old_portfolio=old, supplied_sites=current,
                         changed_glyphs_after_omitting_each_planted_move=planted_omissions(case),
                         planted_widths=case["sizes"])
    checkpoint("CEILING_DIAGNOSIS" if summary else "ENGLISH_PORTFOLIO", status="CHECKED", rows=rows)


if __name__ == "__main__":
    diagnose()
