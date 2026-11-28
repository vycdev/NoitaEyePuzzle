"""Compare archived synthetic Noita practice decks against the frozen S-A envelope."""

from hashlib import sha256
import json
from pathlib import Path

from cd1917_intake import encode
from cz1760_packets import practice_recipe
from fm1577_common import decrypt
from jc1962_fresh import subseed
from nc1957_run import frame
from nj1775_run import parse_body
from ra1941_model import key
from ra1941_practice import tokens
from rg1970_measure import exposures, mask
from sc1973_run import (IDENTITY, LANE1, LAW, PRACTICE_PLAN, ROOT, SPACE, begin, counter_check,
                        load, panel_score, placement, prefix_lengths, receipt, save, sha, tick)

LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
STEP1950 = Path("results/sitehit_1950_20261127")
STEP1965 = Path("results/spacefree_1965_20261127")
STEP1966 = Path("results/joinlow_1966_20261128")
STEP1969 = Path("results/windowjoin_1969_20261128")
TAGS = ("EN1", "EN2", "FI1", "FI2")


def pinned_bytes(clone, pin):
    path = clone / pin["path"]
    data = path.read_bytes()
    assert sha256(data).hexdigest() == pin["sha256"], path
    assert "bytes" not in pin or len(data) == pin["bytes"], path
    return data


def json_pin(value, pin):
    data = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    assert len(data) == pin["bytes"] and sha256(data).hexdigest() == pin["sha256"], pin["path"]


def regenerate(case, source, spec, recipe, seeds, expected_offsets, answer_pin):
    data = pinned_bytes(case, source)
    body = parse_body(data.decode("utf-8-sig"))[1]
    assert sha256(body.encode()).hexdigest() == spec["normalized_sha256"]
    corpus = tokens(body[len(body) // 4:3 * len(body) // 4])
    plain, offsets = recipe["tree_source"](corpus, seeds["source"], "P")
    assert offsets == expected_offsets
    reset, moves, sites = key(LAW, seeds["bank"], seeds["move"])
    answer = dict(q=reset, sites=sites, separator_row=moves[-1], plaintext=plain)
    json_pin(answer, answer_pin)
    panel = encode(sites, reset, moves, plain)
    assert decrypt(panel, reset, moves, sites) == plain
    return panel


def run():
    started = tick()
    begin("STAGE3")
    power = receipt("POWER")
    decision = receipt("STAGE2")
    eye = receipt("STAGE0")["eye_T"]
    sa, envelope = power["scores"]["S-A"], power["distributions"]["S-A"]
    fixed_frame = frame()
    index = mask(fixed_frame)
    exposure = exposures(index)
    rows = []

    def record(group, tag, panel, evidence):
        assert tuple(map(len, panel)) == fixed_frame.lengths
        assert tuple(prefix_lengths(panel)) == fixed_frame.forks
        assert all(0 <= glyph < len(IDENTITY) for line in panel for glyph in line)
        hits = counter_check(panel, fixed_frame, index, exposure)
        value = panel_score(panel, index, exposure)
        band = ("below" if value < envelope["q05"] else
                "above" if value > envelope["q95"] else "inside")
        side = "below" if value < eye else "above" if value > eye else "equal"
        rows.append(dict(group=group, deck=tag, T=value, relative_to_eye=side,
                         delta_from_eye=value - eye, relative_to_S_A_5_95=band,
                         outside_S_A_range=not envelope["minimum"] <= value <= envelope["maximum"],
                         S_A_placement=placement(value, sa), masked_lag1=int(hits[:, 0].sum()),
                         adjacent_equalities=sum(a == b for line in panel
                                                 for a, b in zip(line, line[1:])),
                         independent_counter_exact=True, evidence=evidence))

    basics = load(STEP1950 / "STAGE0.json")["plants"]
    duplicates = load(STEP1966 / "PRACTICE_PACKETS.json")["bodies"]
    for tag in ("EN1", "FI1"):
        pin = basics[tag]["packets"]["plant"]
        panel = json.loads(pinned_bytes(LANE2, pin))["ciphertext"]
        assert panel == duplicates[f"{tag}/plant"]["ciphertext"]
        record("1950 practice base (also 1956/1966)", tag, panel,
               dict(clone="lane2", packet=pin, identical_in_1966_practice_bundle=True))

    pilot = STEP1969 / "PILOT_CIPHERTEXT.json"
    pin = dict(path=str(pilot), sha256=sha(pilot))
    for tag, item in json.loads(pinned_bytes(LANE1, pin)).items():
        record("1969 copied pilot", tag, item["ciphertext"], dict(clone="lane1", packet=pin))

    # Recreate the eight earlier fresh plants in memory from their saved seeds.
    assert tick() - started < 900
    books = load(PRACTICE_PLAN)["book_pins"]
    plan = load(STEP1966 / "FREEZE.json")
    structure = load(plan["frame"]["path"])["framing"]
    recipe = practice_recipe(list(fixed_frame.forks), structure["opening_tree"])
    recipe["A"] = SPACE + 1

    seeds = load(STEP1965 / "FRESH_SEEDS.json")["seeds"]
    draws = load(STEP1965 / "FRESH_DRAWS.json")["draws"]
    prior = load(STEP1965 / "FRESH.json")["cases"]
    for tag in TAGS:
        assert tick() - started < 900
        info = draws[tag]
        panel = regenerate(LANE2, info["source"], books[tag], recipe, seeds[tag],
                           info["offsets"], info["answer"])
        pin = prior[tag]["pins"]["input"]
        assert json.loads(pinned_bytes(LANE2, pin))["ciphertext"] == panel
        assert [sum(a == b for a, b in zip(line, line[1:])) for line in panel] == (
            info["adjacent_count_by_row"])
        record("1965 fresh", tag, panel, dict(clone="lane2", packet=pin, source=info["source"],
                                             answer_digest=info["answer"]["sha256"],
                                             regenerated_from_committed_seeds=True))

    seeds = load(STEP1966 / "FRESH_SEEDS.json")["seeds"]
    draws = load(STEP1966 / "FRESH_DRAWS.json")
    bundle = json.loads(pinned_bytes(LANE1, draws["packet_bundle"]))
    for tag in TAGS:
        assert tick() - started < 900
        label = f"fresh-{tag}"
        info = draws["cases"][label]
        derived = {purpose: subseed(seeds[label], purpose) for purpose in ("source", "bank", "move")}
        assert derived == info["subseeds"]
        source = plan["fresh_books"][tag]
        panel = regenerate(LANE1, source, books[tag], recipe, derived, info["source_offsets"],
                           info["encoder_answer"])
        assert bundle[label]["ciphertext"] == panel
        record("1966 fresh", tag, panel,
               dict(clone="lane1", packet=draws["packet_bundle"], source=source,
                    answer_digest=info["encoder_answer"]["sha256"],
                    regenerated_from_committed_seeds=True))

    save("STAGE3", status="PASS", indicative=True, stage2_verdict=decision["status"],
         S_A_envelope=envelope, rows=rows, eye_input_reads=0, readable_text=False,
         stage_awake_seconds=tick() - started)


if __name__ == "__main__":
    run()
