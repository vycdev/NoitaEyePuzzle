"""Read only named, graded puzzle archives from the shared research lanes."""
import json

from pf1474_common import ROOT, LANE2, LANE3, SG, archive_pin, digest, load
from fg1389_run import model_source
from lf1458_family import make_context

REPOS = (ROOT, LANE2, LANE3)


def json_hash(value):
    return digest(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


def struct_archive(tag):
    assert tag in ("en0", "fi1")
    seal = load(SG / "SEALED_INPUTS.json")
    protocol = load(SG / "PROTOCOL.json")
    source = seal["cases"][tag]
    path = archive_pin(source["input"], *REPOS)
    assert load(SG / "STAGE2.json")["cases"][tag]["C1"] is None
    original = load(SG / "OUTPUT_SEAL.json")["cases"][tag]
    native = archive_pin(original["output"], *REPOS)
    root = archive_pin(original["root_output"], *REPOS)
    book = next(book for book in load(SG / "SOURCES.json")["books"] if book["case"] == tag)
    row = next(row for row in protocol["cases"] if row["case"] == tag)
    model = model_source(protocol["framing"])
    text, _ = model["source"](archive_pin(book["body"], *REPOS).read_text(), row["source_seed"])
    context = make_context(row["readers"])
    key, _ = context["keygen"](row["key_seed"], 29)
    answer = dict(key, plaintext=text)
    assert json_hash(answer) == source["answer_sha256"]
    return path, native, root, answer, original["timing"]["cap_seconds"]
