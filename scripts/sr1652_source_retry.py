"""Supply missing catalog headers while retaining the committed trial editions."""

import sys
from pathlib import Path
from unittest.mock import patch

from fm1577_common import read, write
import sr1652_inputs
import sr1652_trial
from sr1652_runtime import OUT, ROOT, WORK, checked, child, pin, stage

REPAIR = OUT / "SOURCE_METADATA_RECOVERY.json"


def prepare():
    frozen = sr1652_trial.committed_freeze()
    assert not sr1652_trial.INPUTS.exists() and not sr1652_trial.DECISIONS.exists()
    present = [pin(path) for name in frozen["trial"]["order"]
               if (path := WORK / "packets" / (name + ".json")).exists()]
    write(REPAIR, dict(
        freeze=pin(sr1652_trial.FREEZE), script=pin(Path(__file__).resolve()),
        trigger="The pinned Gutenberg 75611 archive has body delimiters and no title or language header.",
        method="Prepend catalog fields only to the parser's temporary copy after verifying the frozen raw hash.",
        validation="The original archive file and its normalization body are preserved.",
        already_packed_public=present))


def retry():
    receipt = read(REPAIR)
    child("verify-source-recovery-commit", ["git", "show", f"HEAD:{REPAIR.relative_to(ROOT)}"], 30)
    committed = WORK / "tmp" / "verify-source-recovery-commit.log"
    assert committed.read_bytes() == REPAIR.read_bytes()
    checked(receipt["freeze"], sr1652_trial.FREEZE)
    checked(receipt["script"], Path(__file__).resolve())
    frozen = read(sr1652_trial.FREEZE)
    specs = frozen["trial"]["public_source_hashes"]
    metadata = {row["work"]: (row["language"], specs[row["label"]]) for row in frozen["trial"]["plants"]}
    original = sr1652_inputs.parse_text
    used = {}

    def parse(work, language, path, catalog, url):
        found = original(work, language, path, catalog, url)
        if found is not None:
            return found
        declared, source = metadata[work]
        assert declared == language and source["catalog_url"] == catalog
        checked(source["raw"], path)
        raw = path.read_bytes().decode("utf-8-sig")
        words = {"en": "English", "fi": "Finnish"}[language]
        header = f"Title: {source['title']}\nAuthor: {source['author']}\nLanguage: {words}\n\n"
        parser_copy = WORK / "tmp" / f"pg{work}-catalog-header.txt"
        parser_copy.write_bytes((header+raw).encode("utf8"))
        corpus, found = original(work, language, parser_copy, catalog, url)
        used[str(work)] = dict(edition=pin(path), normalized_sha256=found["normalized_sha256"],
                               catalog=catalog, language=words)
        return corpus, found | dict(raw=pin(path))

    # The original input phase still verifies its committed freeze and source hashes.
    with patch.object(sr1652_inputs, "parse_text", parse):
        sr1652_trial.inputs()
    for spec in receipt["already_packed_public"]:
        checked(spec)
    write(OUT / "SOURCE_HEADER_REPAIRS.json", dict(metadata_recovery=pin(REPAIR), editions=used,
                                                   earlier_public_packets_reproduced=True))


if __name__ == "__main__":
    command, = sys.argv[1:]
    routine = {"prepare": prepare, "retry": retry}[command]
    with stage("Stage 3 catalog header recovery " + command):
        routine()
