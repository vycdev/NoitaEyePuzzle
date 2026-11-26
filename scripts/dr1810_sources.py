"""Reserve fresh public Gutenberg prose before step 1810's frozen draw."""

import sys

from dr1810_data import OUT, WORK, book_intervals, git, read_book, record, tick
from fb1804_sources import select

CANDIDATES = {
    "en": ((77483, "Nelly's Dark Days"), (37405, "A Maid at King Alfred’s Court"),
           (2358, "The After House"), (434, "The Circular Staircase"),
           (1601, "The Breaking Point"), (1970, "A Poor Wise Man"),
           (2019, "The Bat")),
    "fi": ((34631, "Hovin Roosa"), (34241, "Kenelm Chillingly"),
           (31058, "Reihensteinin perillinen"), (30928, "Olli Akselinpoika ja hänen perheensä"),
           (29974, "Talismani"), (29182, "Lähetyssaarnaajan tytär"),
           (28759, "Neiti Klairon"), (28685, "Kuuriruhtinas ja Raharuhtinas"),
           (28343, "Rahvaan tytär, miljoonain hallitsija"), (26343, "Taistelu Roomasta II"),
           (26055, "Naomi eli Jerusalemin viimeiset paivat")),
}


def reserve(label):
    if (OUT / f"{label}.json").exists():
        raise FileExistsError(OUT / f"{label}.json")
    revision = git("ls-remote", "origin", "refs/heads/main").split()[0]
    git("fetch", "--no-tags", "origin", "main")
    git("cat-file", "-e", revision + "^{commit}")
    audit = select(WORK, revision, tick, CANDIDATES)
    for lang, specs in audit["selected"].items():
        for spec in specs:
            body = read_book(spec, WORK)
            _, encoded, third = book_intervals(body, 4)
            spec["audited_catalogue_title"] = dict(CANDIDATES[lang])[spec["id"]]
            spec["held_out_range"] = dict(word_third=3, interval="first fifth of words",
                                          depth_encoded=encoded, encoded_third_size=third)
            assert encoded > 2 * 1027, (lang, spec["id"], encoded)
    record(label, "AUDITED_BEFORE_DRAW", **audit, power_range_part=4, raw_eye_reads=0)


if __name__ == "__main__":
    reserve("SOURCES_FINAL" if sys.argv[1:] == ["refresh"] else "SOURCES")
