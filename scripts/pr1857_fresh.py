"""Opened whole-text W6 feasibility controls, after the all-used gate."""

import csv
from io import StringIO
from urllib.request import urlopen
from unittest.mock import patch

from pr1857_runtime import WORK, begin, checkpoint, panel, pin, timing, write

CATALOGUE = "https://www.gutenberg.org/cache/epub/feeds/pg_catalog.csv"
FRESH = WORK / "pr1857_fresh"
SEEDS = {"en": 18574001, "fi": 18574002}


def stage4(size):
    import sn1801_sources as audit
    import sw1791_floor as fetcher
    from wd1806_data import draw
    from pr1857_stages import BUDGET, graded_replay

    begin("stage4")
    (FRESH / "sources").mkdir(parents=True, exist_ok=True)
    with urlopen(CATALOGUE, timeout=25) as stream:
        raw = stream.read(16000001)
    assert len(raw) <= 16000000
    catalogue = FRESH / "pr1857_catalogue.csv"
    catalogue.write_bytes(raw)
    entries = list(csv.DictReader(StringIO(raw.decode("utf-8-sig"))))
    choices = {}
    for lang, language in (("en", "English"), ("fi", "Finnish")):
        prose = ("fiction", "novel", "short stories", "romaani", "kertomus", "novell")
        books = [(int(row["Text#"]), row["Title"], row["Authors"], language) for row in entries
                 if row["Language"] == lang and row["Type"] == "Text"
                 and any(word in (row["Subjects"] + " " + row["Title"]).lower() for word in prose)]
        choices[lang] = sorted(books, reverse=True)[:80]
    candidates = {str(book[0]): dict(id=book[0], title=book[1]) for books in choices.values() for book in books}
    record = lambda label, **row: checkpoint(f"stage4_{label.lower()}", **row)
    books, failures = {}, []
    with patch.object(audit, "WORK", FRESH), patch.object(audit.panel, "checkpoint", record):
        conflicts = audit.audit(candidates, "candidates", require_clear=False)
        for lang, options in choices.items():
            for book in options:
                if timing()["remaining_awake_seconds"] <= 180:
                    break
                if conflicts[str(book[0])]:
                    continue
                try:
                    with patch.object(fetcher, "WORK", FRESH):
                        books[lang] = fetcher.fetch_book(book)
                except OSError as error:
                    failures.append(dict(book=book[0], reason=str(error)[:600]))
                    continue
                if not any(audit.audit({lang: books[lang]}, f"selected_{lang}", require_clear=False).values()):
                    break
                del books[lang]
    inputs, keys, details = {}, {}, {}
    for lang, book in books.items():
        packet, key, draw_info = draw(book, SEEDS[lang])
        hidden = sorted({row for text in packet["crib"] for row in text[:-1] if row})
        packet["moves"] = [[x, list(range(packet["n"]))] for x in range(packet["a"]) if x not in hidden]
        inputs[lang] = dict(packet=packet, q=key["q"], unknown=hidden, window=size)
        keys[lang] = key
        path = FRESH / f"pr1857_{lang}_key.json"
        write(path, key)
        details[lang] = dict(book=book, draw=draw_info, evaluator=pin(path))
    checkpoint("stage4_inputs", trials=details, catalogue=pin(catalogue), access_failures=failures)
    result = panel([(f"fresh-{lang}", "peel", inp, BUDGET["fresh"]) for lang, inp in inputs.items()])
    graded = {lang: result[f"fresh-{lang}"] | graded_replay(result[f"fresh-{lang}"], inp, keys[lang])
              for lang, inp in inputs.items() if f"fresh-{lang}" in result}
    checkpoint("stage4", status="COMPLETE" if len(graded) == 2 else "INCOMPLETE", trials=graded,
               exact=sum(r.get("replay", {}).get("messages") == 9 for r in graded.values()),
               reason=None if len(graded) == 2 else "Time reserve or no downloadable provenance-clear book.")
