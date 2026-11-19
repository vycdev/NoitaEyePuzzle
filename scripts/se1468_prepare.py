"""Freeze the original plant sampler and seal new English practice packets."""
from hashlib import sha256
import json
from pathlib import Path
import statistics

from fg1389_run import match_null, model_source
from fg1412_sources import audit_null
from lb1394_common import LENGTHS, PREFIXES, READERS, evaluate_witness, parse_packet
from se1468_grade import FLOOR, planted_scores
from se1468_packets import graph, render, replay
from se1468_replay import FG, ST, FRONTIER, packet_from
from se1468_runtime import OUT, checkpoint, committed, configure_environment, load, pin, publish, verify

PROTOCOL = OUT / "PROTOCOL.json"
RESERVATION = OUT / "SOURCE_RESERVATION.json"
SEAL = OUT / "SEALED_INPUTS.json"
SCORES = OUT / "SOURCE_SCORES.json"
CASES = ("en0", "en1", "en2", "en3")
NULL = "null_en0"


def paths():
    return [*sorted(Path("scripts").glob("se1468_*.py")), *sorted(OUT.glob("*.json"))]


def model_and_body(plan):
    for item in plan["source_generator"]:
        verify(item)
    source = load(verify(plan["source_reservation"])["path"])["chosen"]
    model = model_source(plan["historical_framing"])
    configure_environment()
    assert tuple(model["readers"](29)) == READERS
    return model, Path(verify(source["body"])["path"]).read_text(), source["id"]


def make_plant(model, body, source_id, row):
    text, draws = model["source"](body, row["source_seed"])
    key, rejections = model["keygen"](row["key_seed"], 29)
    ct = model["encrypt"](text, key, 29)
    packet = dict(n=29, a=27, readers=list(READERS), language="en", ciphertext=ct,
                  crib=[line[:n] + [None] * (len(line) - n) for line, n in zip(text, PREFIXES, strict=True)])
    assert model["prefix"](packet) == graph(packet)
    assert tuple(map(len, text)) == LENGTHS and sum(PREFIXES) == 449
    assert all(a != b for line in ct for a, b in zip(line, line[1:]))
    assert model["decrypt"](ct, key, 29) == text
    return packet, dict(key, plaintext=text, source_id=source_id, draw_offsets=draws, row_rejections=rejections)


def answer_commitment(answer):
    encoded = (json.dumps(answer, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    return dict(bytes=len(encoded), sha256=sha256(encoded).hexdigest())


def freeze():
    assert not PROTOCOL.exists()
    old = committed("141d96d7f", FG / "GENERATION_FREEZE.json")
    generator = [verify(spec) for spec in old["source_model_pins"]]
    assert tuple(old["framing"]["lengths"]) == LENGTHS
    assert tuple(old["framing"]["known_prefixes"]) == PREFIXES
    assert tuple(old["framing"]["readers"]) == READERS
    chosen = load(RESERVATION)["chosen"]
    assert chosen["normalized_letters"] >= 5880
    plan = checkpoint("PROTOCOL", status="FROZEN", source_reservation=pin(RESERVATION),
                      source_label=chosen["label"], source_generator=generator, historical_framing=old["framing"],
                      pins=pin(OUT / "PINS.json"), frontier=FRONTIER, model="L1249, unknown names, floor readers",
                      cases=[dict(case=case, source_seed=1_468_003_000_000 + i,
                                  key_seed=11_468_003_000_000 + i, search_seed=1_468_004_000 + i)
                             for i, case in enumerate(CASES)],
                      null=dict(case=NULL, parent=CASES[0], search_seed=1_468_004_004,
                                shuffle_seed=1_468_005_000),
                      pilot_seconds=600, panel_seconds=1200, minimum_correct=1007, minimum_plants=3,
                      rule="C1 primary, C1-S secondary development comparator if frozen on opened data.",
                      null_rule="Abstain or no certificate. Also count every quartet-floor certificate.",
                      pilot_rule="All four and null on any certificate or a certified first scored planted "
                                 "suffix state. Otherwise run en0, en1 and the null.",
                      panel_drop_order=[NULL, ["en0", "en1"], ["en2", "en3"]],
                      diagnosis="Model-limited if the planted order-four score falls below the floor or a "
                                "wrong legal filling has a higher S. Search-limited if otherwise the exact "
                                "plant is unreached. Selection-limited if the exact leader is declined.",
                      sealing="Plaintext and key witnesses live in evaluator memory during generation. "
                              "Only committed answer digests persist through search. Regenerate each witness "
                              "after its raw and blind-selection seals using the same frozen sampler.",
                      resources=dict(worker_slots=2, worker_threads=1, rss_cap_gib=4, min_free_gib=6))
    revision = publish("Freeze STYLEEN29 source, planted inputs and search protocol", paths())
    committed(revision, PROTOCOL)
    return plan, revision


def stage1():
    configure_environment()
    assert load(OUT / "STAGE0.json")["status"] == "PASS"
    plan, revision = freeze()
    model, body, source_id = model_and_body(plan)
    rows, scores, parents = {}, [], {}
    for item in plan["cases"]:
        name = item["case"]
        packet, answer = make_plant(model, body, source_id, item)
        path = render(f"sealed_{name}", packet, plan["panel_seconds"], item["search_seed"])
        canonical, raw = packet_from(path)
        assert canonical == packet
        assert evaluate_witness(answer, raw) == replay(packet, answer)
        parents[name] = packet, raw
        rows[name] = dict(input=pin(path), answer_commitment=answer_commitment(answer),
                          draw_offsets=answer["draw_offsets"], known=449, roundtrip_messages=9)
        scores.append(dict(case=name, **planted_scores(packet, answer)))
    item = plan["null"]
    packet, parsed = parents[item["parent"]]
    control, attempts = match_null(packet, item["shuffle_seed"])
    path = render(f"sealed_{NULL}", control, plan["panel_seconds"], item["search_seed"])
    audit_null(parsed, parse_packet(path), item["shuffle_seed"])
    rows[NULL] = dict(input=pin(path), matched_parent=item["parent"], shuffled_rows=9, shuffle_attempts=attempts)
    previous_file = ST / "SOURCE_SCORES.json"
    previous = committed("f48edd7e4", previous_file)
    historical = {name: previous["scores"][name] for name in ("1412-en", "1412-fi", "V-FI")}
    scores_by_style = {**historical, plan["source_label"]: scores}
    means = {name: {key: statistics.mean(row[key] for row in entries) for key in ("old4", "old4_whole", "S")}
             for name, entries in scores_by_style.items()}
    deltas = {key: means[plan["source_label"]][key] - means["1412-en"][key]
              for key in ("old4", "old4_whole", "S")}
    checkpoint("SOURCE_SCORES", status="SEALED_BEFORE_SEARCH", scores=scores_by_style, means=means,
               delta_vs_1412_english=deltas, historical=pin(previous_file), floor=FLOOR,
               suffix_count=578, units="Natural log probability per character, original within-message context")
    checkpoint("SEALED_INPUTS", status="SEALED", cases=rows, protocol=pin(PROTOCOL), scores=pin(SCORES),
               pre_generation_commit=revision, roundtrip_messages=36, matched_null_messages=9,
               answer_storage="No persisted cleartext or key answers during search. Evaluator verifies answer hashes.")
    return checkpoint("STAGE1", status="PASS", source=plan["source_label"], sources=pin(RESERVATION),
                      input_seal=pin(SEAL), scores=pin(SCORES), roundtrip_messages=36, matched_null_messages=9)


if __name__ == "__main__":
    stage1()
