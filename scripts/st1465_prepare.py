"""Commit sources, rules and seeds before generating the held-out style packets."""
from collections import defaultdict
from pathlib import Path
import signal
import statistics
import sys

from fg1412_sources import audit_null
from fg1389_run import match_null, model_source
from lb1394_common import LENGTHS, PREFIXES, READERS, evaluate_witness, parse_packet
from st1465_grade import FLOOR, planted_scores
from st1465_packets import graph, render, replay
from st1465_replay import FG, FRONTIER, opened, outputs
from st1465_runtime import (OUT, WORK, begin, checkpoint, committed, configure_environment,
                            children, interrupt, load, native_path, pin, publish, verify, write)
from st1465_sources import collect
from st1465_trace import BINARY_TRACE, build, path_observation

PROTOCOL = OUT / "PROTOCOL.json"
INPUTS = OUT / "SEALED_INPUTS.json"
SCORES = OUT / "SOURCE_SCORES.json"
EVALUATOR = WORK / "evaluator"
STYLES = {"G-EN": "en", "V-FI": "fi"}


def trace_control():
    row = next(row for row in load(OUT / "PINS.json")["historical_opened"] if row["case"] == "en0")
    packet, truth, seed = opened(row)
    tag, seconds = "trace_control29", 20
    runtime = render(tag, packet, seconds, seed)
    job = tag, [BINARY_TRACE, runtime, native_path(tag), f"--frontier-{FRONTIER}"], seconds
    timing = children([job])[tag]
    assert timing["returncode"] == 0 and not timing["watchdog"]
    observation = path_observation("replay_en0", tag, packet, truth)
    assert observation["first_scored"]["depth"] == 19 and observation["mismatch_after_expansion"] is None
    return checkpoint("TRACE_CONTROL", status="PASS", observation=observation, timing=timing,
                      outputs=outputs(tag) + [pin(native_path(tag, ".ancestry.tsv"))])


def metadata():
    begin("STAGE1")
    assert load(OUT / "STAGE0.json")["status"] == "PASS"
    old = committed("141d96d7f", FG / "GENERATION_FREEZE.json")
    generator = [verify(spec) for spec in old["source_model_pins"]]
    model = model_source(old["framing"])
    assert tuple(model["readers"](29)) == READERS == tuple(old["framing"]["readers"])
    assert tuple(old["framing"]["lengths"]) == LENGTHS
    assert tuple(old["framing"]["known_prefixes"]) == PREFIXES and sum(PREFIXES) == 449
    sources, alias_check = collect(model["normalize"])
    checkpoint("SOURCE_RESERVATION", status="COMPLETE", sources=sources, alias_check=alias_check)
    available = [style for style, source in sources.items() if source["status"] == "READY"]
    if not available:
        raise RuntimeError("No authorized style source is available; see SOURCE_RESERVATION.json")
    tracer = build(load(OUT / "PINS.json")["source"])
    trace_control()
    tracer["opened_control"] = pin(OUT / "TRACE_CONTROL.json")
    rows = []
    for group, (style, lang) in enumerate(STYLES.items()):
        for case in range(4):
            i = group * 4 + case
            rows.append(dict(case=f"{lang}{case}", index=case, style=style, language=lang,
                             source_seed=1_465_003_000_000 + i, key_seed=11_465_003_000_000 + i,
                             search_seed=1_465_004_000 + i))
    return checkpoint("PROTOCOL", status="FROZEN", available_styles=available,
                      sources=pin(OUT / "SOURCE_RESERVATION.json"), historical_framing=old["framing"],
                      source_generator=generator, pins=pin(OUT / "PINS.json"), plants=rows,
                      nulls=[dict(case=f"null_{lang}", parent=f"{lang}0", style=style, language=lang,
                                  shuffle_seed=1_465_005_000 + g, search_seed=1_465_004_008 + g)
                             for g, (style, lang) in enumerate(STYLES.items())],
                      pilot_seconds=600, panel_seconds=1200, replay_seconds=600,
                      rules=dict(pilot="Any available pilot has a certificate or its planted path reaches the first scored suffix letter within the official run: panel both available styles. Otherwise panel G-EN only. A missing source blocks its plant and null cells.",
                                 panel="One fresh run per case. Style passes if at least 3 of 4 C1 returns meet 1007/1027 and both the returned and planted legal keys re-encrypt all nine messages; its matched null must have no certificate or C1 abstention. Independently count any null certificate above the historical readability floor.",
                                 resources="Two one-thread children, 4 GiB RSS watchdog, 6 GiB floor, 12,600 awake seconds from START, 180 s closeout reserve. Priority: both available nulls, G-EN, V-FI.",
                                 diagnosis="Compare planted and best legal incumbent S with 1e-10 absolute tie tolerance. An old4 floor failure, a higher-scoring found competitor or a qualifying retained text not selected by C1 is score-limited. A better feasible planted score with no retained qualifying text is search-limited, including no incumbent. Report ties, tool failures and independent floor vetoes separately.",
                                 sealing="Commit protocol before generating. Commit input and answer hashes and planted score statistics before search. Record raw outputs and blind C1 selections before answer-bearing panel grading. No tracker input or supplied key is accepted by a solver.",
                                 ancestry="Only if no pilot certificate and the pinned search scored some suffix letters, run a separate blind 600 s ancestry-observation replay. It gives no recovery credit. A first scored planted state counts only when its parent expansion belongs to the byte-identical completed expansion prefix shared with the official run. The evaluator opens only the eligible pilot answer after both logs are sealed. An unobserved or incomparable path is reported separately."),
                      blind_trace=tracer)


def pack(case, packet, seed):
    rendered = render(f"sealed_{case}", packet, 1200, seed)
    parsed = parse_packet(rendered)
    assert parsed["seed"] == seed and parsed["language"] == packet["language"]
    return rendered, parsed


def make_plants(freeze, recovering=False):
    assert not INPUTS.exists() or (recovering and not load(INPUTS)["cases"]), "Preserve the existing seal"
    source = load(verify(freeze["sources"])["path"])["sources"]
    for item in freeze["source_generator"]:
        verify(item)
    model = model_source(freeze["historical_framing"])
    EVALUATOR.mkdir(mode=0o700, exist_ok=recovering)
    assert not any(EVALUATOR.iterdir())
    score_rows = defaultdict(list)
    opened_prior = load(OUT / "PINS.json")["historical_opened"]
    for row in opened_prior:
        packet, truth, _ = opened(row)
        score_rows[f"1412-{row['language']}"].append(dict(case=row["case"], **planted_scores(packet, truth)))
    inputs, case_data = {}, {}
    for item in freeze["plants"]:
        style, case = item["style"], item["case"]
        if style not in freeze["available_styles"]:
            continue
        raw = source[style]
        body = Path(verify(raw["body"])["path"]).read_text()
        text, offsets = model["source"](body, item["source_seed"])
        key, rejection_counts = model["keygen"](item["key_seed"], 29)
        ct = model["encrypt"](text, key, 29)
        packet = dict(n=29, a=27, readers=list(READERS), language=item["language"], ciphertext=ct,
                      crib=[row[:n] + [None] * (len(row) - n) for row, n in zip(text, PREFIXES, strict=True)])
        assert model["prefix"](packet) == graph(packet)
        assert all(x != y for row in ct for x, y in zip(row, row[1:]))
        path, parsed = pack(case, packet, item["search_seed"])
        answer = dict(key, plaintext=text, source_id=raw["id"], draw_offsets=offsets,
                      row_rejections=rejection_counts)
        assert model["decrypt"](ct, key, 29) == text
        assert evaluate_witness(answer, parsed) == replay(packet, answer) and sum(map(len, text)) == 1027
        answer_path = EVALUATOR / f"{case}.json"
        write(answer_path, answer)
        answer_path.chmod(0o600)
        score_rows[style].append(dict(case=case, **planted_scores(packet, answer)))
        inputs[case] = dict(item, input=pin(path), answer=pin(answer_path),
                            known=449, source_id=raw["id"], draw_offsets=offsets, roundtrip_messages=9)
        case_data[case] = packet, parsed
    for item in freeze["nulls"]:
        if item["parent"] not in case_data:
            continue
        packet, parsed = case_data[item["parent"]]
        control, attempts = match_null(packet, item["shuffle_seed"])
        path, packed = pack(item["case"], control, item["search_seed"])
        audit_null(parsed, packed, item["shuffle_seed"])
        inputs[item["case"]] = dict(item, input=pin(path), suffix_shuffle_attempts=attempts,
                                    null_roundtrip_messages=9)
    averages = {name: {key: statistics.mean(row[key] for row in rows) for key in ("old4", "old4_whole", "S")}
                for name, rows in score_rows.items()}
    distances = {name: {key: group[key] - averages[f"1412-{STYLES[name]}"][key] for key in group}
                 for name, group in averages.items() if name in STYLES}
    checkpoint("SOURCE_SCORES", status="SEALED_BEFORE_SEARCH", scores=dict(score_rows), means=averages,
               delta_from_historical_same_language=distances, units="Natural log probability per character",
               old4_scope="578 unknown suffix positions with their original within-message left context",
               old4_whole_scope="All 1027 positions, each message scored from its own start",
               C1_floor=FLOOR)
    return checkpoint("SEALED_INPUTS", status="SEALED", protocol=pin(PROTOCOL), scores=pin(SCORES),
                      cases=inputs, roundtrip_messages=9 * len(case_data), answers_revealed_to_solver=False,
                      blind_runtime="Only solver packets and model paths are passed. Answers reside in the evaluator directory.")


def own_paths():
    return [*sorted(Path("scripts").glob("st1465_*.py")), *sorted(OUT.glob("*.json"))]


def stage1(recovering=False):
    configure_environment()
    if recovering:
        publication = load(OUT / "INPUT_PUBLICATION.json")
        empty = committed(publication["revision"], INPUTS)
        assert not empty["cases"] and not (OUT / "STAGE2_START.json").exists()
        checkpoint("FETCH_RECOVERY", status="RETRY_WITH_PINNED_PUBLIC_MIRROR",
                   empty_seal_revision=publication["revision"], empty_seal=pin(INPUTS),
                   previous_protocol=pin(PROTOCOL), previous_source_reservation=pin(OUT / "SOURCE_RESERVATION.json"),
                   note="Both initial downloads returned HTTP 503. The published empty seal contained no plants, answers or solves. The public mirror succeeded. Two supplemental alias regex scans timed out; a single-thread literal file prefilter now precedes the same identity and alias checks. The work, seeds, source generator and search rule are unchanged.")
    freeze = metadata()
    revision = publish("Freeze STYLETRANS29 sources, seeds and search rules", own_paths())
    committed(revision, PROTOCOL)
    seal = make_plants(freeze, recovering)
    checkpoint("STAGE1", status="PASS" if len(freeze["available_styles"]) == 2 else "AVAILABLE_STYLES_ONLY",
               pre_generation_revision=revision, available_styles=freeze["available_styles"],
               sealed_inputs=pin(INPUTS), source_scores=pin(SCORES), roundtrip_messages=seal["roundtrip_messages"])
    sealed_commit = publish("Seal STYLETRANS29 practice packets before search", own_paths())
    checkpoint("INPUT_PUBLICATION", status="PUSHED", revision=sealed_commit, sealed=pin(INPUTS))
    return seal


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, interrupt)
    signal.signal(signal.SIGHUP, interrupt)
    if sys.argv[1:] not in (["prepare"], ["recover"]):
        raise SystemExit("Use prepare after replay, or recover for the published empty seal")
    try:
        stage1(sys.argv[1] == "recover")
    except (Exception, KeyboardInterrupt) as exc:
        if not (OUT / "STAGE1.json").exists():
            checkpoint("STAGE1", status="FAIL", reason=f"{type(exc).__name__}: {exc}")
        raise
