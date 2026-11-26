"""Prepare two new public-book W6 draws only after the all-used practice gate."""

from unittest.mock import patch

from ft1578_runtime import pin, read, write
from pf1855_preflight import WORK, checkpoint, clock


def prepare():
    import sn1801_sources as audit
    import sw1791_floor as fetcher
    from wd1806_data import draw

    shortlist = read(WORK / "pf1855_fresh_catalogue.json")
    if not shortlist:
        raise FileNotFoundError("The Stage 4 public-book catalogue shortlist is missing.")
    tags = ("fresh-en", "fresh-fi")
    candidates = {str(book[0]): dict(id=book[0], title=book[1]) for tag in tags for book in shortlist[tag]}
    (WORK / "sources").mkdir(exist_ok=True)
    record = lambda label, **data: checkpoint(f"stage4_{label.lower()}", **data)
    with patch.object(audit, "WORK", WORK), patch.object(audit.panel, "checkpoint", record):
        conflicts = audit.audit(candidates, "candidates", require_clear=False)
        books = {}
        for tag in tags:
            for book in shortlist[tag]:
                if conflicts[str(book[0])]:
                    continue
                if clock()["remaining_awake_seconds"] <= 180:
                    raise TimeoutError("The stage reached the closeout reserve during the book audit.")
                try:
                    with patch.object(fetcher, "WORK", WORK):
                        books[tag] = fetcher.fetch_book(book)
                except OSError:
                    continue
                break
            if tag not in books:
                raise RuntimeError(f"No accessible provenance-clear public edition for {tag}.")
        audit.audit(books, "selected")

    details = {}
    for tag, seed in zip(tags, (18554001, 18554002), strict=True):
        packet, key, draw_details = draw(books[tag], seed)
        used = sorted({x for text in packet["crib"] for x in text[:-1] if x})
        identity = list(range(packet["n"]))
        packet["moves"] = [[x, identity] for x in range(packet["a"]) if x not in used]
        request = WORK / f"pf1855_{tag}_source_request.json"
        answer = WORK / f"pf1855_{tag}_key.json"
        write(request, dict(packet=packet, q=key["q"], unknown=used))
        write(answer, key)
        details[tag] = dict(book=books[tag], draw=draw_details, request=pin(request), key=pin(answer))
    checkpoint("stage4_inputs", cases=details)
    return tags
