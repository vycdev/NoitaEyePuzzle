"""Recount the archived score summaries without the NumPy scoring path."""

from collections import Counter
from math import ceil, isclose, log2, prod
from struct import Struct

from ft1578_runtime import ROOT, read, verify
from ra1941_intake import checkpoint
from ra1941_sources import OUT

RECORD = Struct("<24I")


def independent(configuration, wanted, support):
    source = configuration["call"]["file"]
    verify(source)
    data = (ROOT / source["path"]).read_bytes()
    rows = configuration["call"]["n"]
    assert len(data) == rows * RECORD.size
    pair_sum = triple_sum = joint_numerator = positive_keys = 0
    hist = [Counter() for _ in support]
    side_sums = [0, 0, 0, 0]
    side_panels = 0
    for index, row in enumerate(RECORD.iter_unpack(data)):
        x = row[:8].count(wanted[0])
        y = row[8:16].count(wanted[1])
        pair_sum += x
        triple_sum += y
        joint_numerator += x * y
        positive_keys += bool(x * y)
        for i, k in enumerate(row[16:20]):
            hist[i][k] += 1
        if (index // 12) % 8 == 0:
            side_panels += 1
            for i, k in enumerate(row[20:]):
                side_sums[i] += k
        else:
            assert row[20:] == (0, 0, 0, 0)
    joined = (joint_numerator / 64 + 0.5) / (rows + 1)
    hits = [count[k] for count, k in zip(hist, wanted[2:], strict=True)]
    masses = [(v + 0.5) / (rows + 0.5 * (n + 1)) for v, n in zip(hits, support, strict=True)]
    score = log2(joined * prod(masses))
    assert isclose(score, configuration["log2_score"], abs_tol=1e-12)
    assert isclose(joined, configuration["joined_recovery"], abs_tol=1e-12)
    assert joint_numerator / 64 / rows == configuration["unsmoothed_joint_key_mass"]
    assert positive_keys == configuration["joint_positive_keys"]
    assert pair_sum / 8 / rows == configuration["first_pair_and_shift_rate"]
    assert triple_sum / 8 / rows == configuration["final_triple_rate"]
    assert hits == configuration["exact_bin_hits"]
    assert side_panels == configuration["side"]["square"]["panels"]
    expected_side = [configuration["side"][item][field]
                     for item in ("square", "survival") for field in ("defined", "same")]
    assert side_sums == expected_side
    bands = []
    for counts in hist:
        ranks = (ceil(0.025 * rows), ceil(0.975 * rows))
        cumulative = 0
        answers = []
        for count, frequency in sorted(counts.items()):
            cumulative += frequency
            while len(answers) < len(ranks) and cumulative >= ranks[len(answers)]:
                answers.append(count)
        bands.append(answers)
    assert bands == configuration["profile95"]
    return score, bands


def main():
    model = read(OUT / "STAGE2.json")
    power = read(OUT / "STAGE1.json")
    for trial in power["attempts"]:
        for call in trial["calls"]:
            verify(call["file"])
        expected = trial["result"]
        pairs = trial["replicates"]
        assert expected["separator_above20"] == sum(r["ratio"] > 20
                                                    for r in pairs["Separator83"])
        assert expected["L1249_below1"] == sum(r["ratio"] < 1 for r in pairs["L1249"])
    protocol = read(OUT / "FREEZE.json")
    obs = read(OUT / "STAGE0.json")["observations"]
    support = protocol["profile_opportunities"]
    denominator = [0] * 4
    for pair in obs["pairs"]:
        if pair["unrelated"]:
            i, j = pair["pair"]
            for clock in range(pair["fork"], min(obs["lengths"][i], obs["lengths"][j])):
                denominator[min(clock // 20, 3)] += 1
    assert denominator == support
    if model is None:
        assert power["status"] == "UNPOWERED"
        checkpoint("VERIFY", status="PASS", checked_pilots=len(power["attempts"]),
                   replayed_configurations=0, raw_inputs_reopened=0)
        return
    scores, bands = {}, {}
    wanted = model["target"]
    for name, config in model["configs"].items():
        scores[name], bands[name] = independent(config, wanted, support)
    baseline = max(scores["L1249"], scores["W4"])
    passed = []
    for name, row in model["configs"].items():
        adjusted = scores[name] - log2(row["grid_size"])
        assert isclose(2**(adjusted - scores["L1249"]), row["ratio_L1249"])
        assert isclose(2**(adjusted - scores["W4"]), row["ratio_W4"])
        if adjusted >= baseline + log2(20) and all(a <= x <= b for (a, b), x in
                                                    zip(bands[name], wanted[2:], strict=True)):
            passed.append(name)
    assert sorted(passed) == sorted(model["passing_settings"])
    checkpoint("VERIFY", status="PASS", checked_pilots=len(power["attempts"]),
               replayed_configurations=len(scores), rows_recounted=sum(
                   config["call"]["n"] for config in model["configs"].values()),
               agreement_opportunities=denominator, passage=passed, raw_inputs_reopened=0)


if __name__ == "__main__":
    main()
