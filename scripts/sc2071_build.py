"""Rebuild the archived puzzle programs in this step's work directory."""

import importlib
import json
from unittest.mock import patch

from sc2071_common import ARCHIVE, BUILD, FLAGS, ROOT, WORK, check, checkpoint, deadline, enter, opened, pin, read, run, source_pin, verify


def rebuild():
    enter("STAGE0_START")
    BUILD.mkdir(parents=True, exist_ok=True)
    from dr2012_model import CELLS, SPACE, replay, split

    freeze = read(ROOT / "results/deckready_2012_20261128/FREEZE.json")
    source = ROOT / "scripts/dr2012_v1.cpp"
    verify(next(row for row in freeze["source_pins"] if row["path"] == str(source.relative_to(ROOT))))
    co = BUILD / "co2012-v1"
    run([*freeze["build"], str(source), "-o", str(co)])
    binaries = [verify(freeze["executable"], co)]

    with patch("ft1578_runtime.environment", lambda _: None):
        dr = importlib.import_module("dr2012_run")
    with patch.object(dr, "OLD", BUILD), patch.object(dr, "check", check):
        models = dr.rebuild_models()
    for language, model in models.items():
        verify(freeze["models"][language], ROOT / model["path"])

    import wm2068_build as previous
    with (patch.object(previous, "BUILD", BUILD), patch.object(previous, "MODELS", BUILD),
          patch.object(previous, "check", check), patch.object(previous, "END", deadline() - 150),
          patch.object(previous, "command", run)):
        old = previous.build()
        toys = previous.witness_and_toy()

    edge = ROOT / "scripts/wm2068_edges.py"
    original = run(["git", "show", "ad72bc912:scripts/wm2068_edges.py"],
                   capture_output=True).stdout
    assert edge.read_bytes() == original
    import wm2068_edges as edge_module
    packet, answer = opened("B-P-EN1")
    with patch.object(edge_module, "check", check):
        audited = edge_module.audit(answer, packet | {"ties": []}, 16)["schedule_only"]
    archived = read(ARCHIVE / "STAGE1B.json")["rows"]["B-P-EN1"]["conditional_edge_proofs"]
    assert json.loads(json.dumps(audited)) == archived["schedule_only"]

    key = answer["key"]
    data = [[-1, 1, 0, 0, deadline() - 150], key["physical"]]
    data += [[len(body), *body] for body in packet["glyphs"]]
    data += [key["sites"], key["row"]]
    known = "\n".join(" ".join(map(str, line)) for line in data) + "\n"
    receiver = BUILD / "co2012-known.in"
    receiver.write_text(known)
    output = run([str(co), str(BUILD / "en.lm"), str(BUILD / "fi.lm")],
                 input=known, capture_output=True, text=True).stdout
    transcript = BUILD / "co2012-known.out"
    transcript.write_text(output)
    summary, tokens = output.splitlines()
    assert summary.split()[:2] == ["decode", str(CELLS)]
    decoded = split(list(map(int, tokens.split())), packet["glyphs"])
    assert decoded == answer["plain"]
    lengths = replay(key, decoded, packet["glyphs"])

    return checkpoint("BUILD", status="PASS", solver_source=pin(source), binaries=binaries,
                      model_pins=models, archived_build=old, score_controls=toys,
                      edge_source=pin(edge), edge_replay_count=audited["edge_count"],
                      known_key=dict(tag="B-P-EN1", correct=CELLS, lengths=lengths,
                                     space_site=key["sites"][SPACE], input=pin(receiver),
                                     output=pin(transcript)))


if __name__ == "__main__":
    rebuild()
