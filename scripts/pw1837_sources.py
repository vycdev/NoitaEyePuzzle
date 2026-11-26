"""Audit the public-book draws against the shared prior provenance inventory."""

from unittest.mock import patch

from ft1578_runtime import ROOT, environment, read, write
import sn1801_sources as history
import sw1791_floor as downloader
import sw1791_panel as panel

WORK = ROOT / "generated/prefixw4_1837"
OUT = ROOT / "results/prefixw4_1837_20261126"
ENGLISH = (
    (79959, "The girl in scarlet", "Émile Zola", "English"),
    (79942, "The Fearsome Island", "Albert Kinross", "English"),
    (79932, "Prince of peril", "Otis Adelbert Kline", "English"),
    (79925, "The Ship of Ishtar", "Abraham Merritt", "English"),
    (79939, "My fair lady", "Louis Hémon", "English"),
    (79931, "It all begins again", "Helen Rose Hull", "English"),
    (79937, "Miss Lavender's boy", "Amy Le Feuvre", "English"),
)
FINNISH = (
    (75495, "Dolores parka", "Fernan Caballero and Selma Anttila", "Finnish"),
    (24511, "Helenan perhe", "Elizabeth Charles", "Finnish"),
    (48764, "Herra Oblomov", "I. A. Gontsharov", "Finnish"),
    (43890, "Erämaan nuijamiehet", "Santeri Ivalo", "Finnish"),
    (61095, "Ruotsalainen uhkapurjehtija", "Henrik af Trolle", "Finnish"),
    (52497, "Työn kourissa", "Selma Anttila", "Finnish"),
    (73263, "Suontaan Heikin koti", "Juho Koskimaa", "Finnish"),
    (71288, "Ikuinen arvoitus", "Gustaf af Geijerstam", "Finnish"),
    (72879, "Synnin mitta", "Arvi Järventaus", "Finnish"),
    (65911, "Antonio Bröijer", "J. V. Ronimus", "Finnish"),
    (71520, "Veikaten vihille", "Kaarlo Terhi", "Finnish"),
    (50019, "Mestari Olavin häät", "Carl Georg Starbäck", "Finnish"),
    (50947, "Harmaja linna", "Juho Koskimaa", "Finnish"),
    (56131, "Punakaartin päällikön tytär", "Lauri Soini", "Finnish"),
    (71076, "Seetrien alla", "Henry Bordeaux", "Finnish"),
)
CANDIDATES = {"en0": ENGLISH, "en1": ENGLISH, "fi0": FINNISH, "fi1": FINNISH}


def main():
    environment(WORK / "tmp")
    panel.OUT = OUT
    original_allowed = history.allowed

    def allowed(path):
        if path.startswith(("results/prefixw4_1837_20261126/", "scripts/pw1837_")):
            return False
        # Include the earlier 1801 provenance and protocols in the inherited audit.
        if path.startswith("results/sealw4na720_1801_20261126/"):
            return path.rsplit("/", 1)[-1] in {
                "PILOT_SOURCES.json", "PILOT_PROTOCOL.json", "CANDIDATES_SOURCES.json",
                "REPLACEMENT_CANDIDATES_SOURCES.json",
            }
        return original_allowed(path)

    candidates = {str(book[0]): dict(id=book[0], title=book[1])
                  for group in CANDIDATES.values() for book in group}
    with patch.multiple(history, WORK=WORK, allowed=allowed), patch.object(downloader, "WORK", WORK):
        conflicts = history.audit(candidates, "CANDIDATE", require_clear=False)
        selected, used = {}, set()
        for tag, group in CANDIDATES.items():
            errors = []
            for book in group:
                if book[0] in used or conflicts[str(book[0])]:
                    continue
                try:
                    spec = downloader.fetch_book(book)
                except OSError as exc:
                    errors.append(str(exc))
                    continue
                selected[tag] = spec
                used.add(book[0])
                break
            else:
                raise RuntimeError((tag, conflicts, errors))
        assert len({spec["normalized_sha256"] for spec in selected.values()}) == 4
        history.audit(selected, "SELECTED")
    write(OUT / "BOOKS.json", selected)


if __name__ == "__main__":
    main()
