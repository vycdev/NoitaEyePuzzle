"""Audit the reserved source works and obtain disjoint public practice prose."""

import re
import unicodedata

from fm1577_common import ROOT, read
from lf1672_run import WORK, checked, committed
import sr1652_inputs as stock
import sr1652_runtime as runtime

RESERVATIONS = (
    "freshgate960_1605_20261122/SOURCES.json",
    "freshgate960_1605_20261122/SOURCE_ALIAS_CHECK.json",
    "freshgate770b_1609_20261122/SOURCES.json",
    "freshgate770b_1609_20261122/SOURCE_AMENDMENT.json",
    "w4gatepack_1581_20261122/SOURCE_RESERVATION.json",
    "poolselect_1648_20261123/SOURCES.json",
    "lengthstaged31_1649_20261123/FREEZE.json",
    "lengthstaged31_1649_20261123/GENERATION.json",
    "select770_1650_20261123/FRESH_FREEZE.json",
    "cube31_1651_20261123/FREEZE.json",
    "cube31_1651_20261123/EN31_INPUTS.json",
    "singleton770_1652_20261123/DEV_SOURCES.json",
    "singleton770_1652_20261123/TRIAL_SOURCES.json",
    "sealed37_1668_20261123/SOURCES.json",
    "sealed840_1669_20261123/PROTOCOL.json",
    "calib840_1670_20261123/PROTOCOL.json",
)
CANDIDATES = {"en": (290, 3166, 121, 1081), "fi": (13663, 10927, 57053, 50784)}


def reservations():
    return [committed(ROOT / "results" / name) for name in RESERVATIONS]


def normalized_title(title):
    decomposed = unicodedata.normalize("NFKD", title.casefold())
    return " ".join(re.findall("[a-z0-9]+", "".join(
        c for c in decomposed if not unicodedata.combining(c))))


class SourceIdentity:
    def __init__(self):
        self.works = set()
        self.titles = set()
        self.hashes = set()

    def record(self, value, field=""):
        if isinstance(value, dict):
            for key, item in value.items():
                self.record(item, key)
        elif isinstance(value, list):
            for item in value:
                self.record(item, field)
        elif isinstance(value, int) and field in {"work", "id", "gutenberg_id", "ids"}:
            self.works.add(value)
        elif isinstance(value, str):
            self.works.update(map(int, re.findall(
                r"(?:PG[: ]?|gutenberg\.org/ebooks/|/pg)([0-9]+)\b", value, re.I)))
            if field in {"work", "id", "gutenberg_id", "ids"} and value.isdecimal():
                self.works.add(int(value))
            if field in {"title", "titles", "alternate_title", "subtitle"}:
                self.titles.add(normalized_title(value))
                self.titles.add(normalized_title(re.split("[:;]", value, 1)[0]))
            self.hashes.update(re.findall(r"\b[0-9a-f]{64}\b", value))

    def overlap(self, work, meta):
        return (work in self.works
                or normalized_title(meta["title"]) in self.titles
                or normalized_title(re.split("[:;]", meta["title"], 1)[0]) in self.titles
                or bool({meta["raw"]["sha256"], meta["normalized_sha256"]} & self.hashes))


def choose(frozen):
    prior = SourceIdentity()
    for spec in frozen["reservations"]:
        prior.record(read(checked(spec)))
    selected, attempts = {}, []
    for language, ids in frozen["source_candidates"].items():
        for work in ids:
            if work in prior.works:
                attempts.append(dict(work=work, status="reserved ID"))
                continue
            path = WORK / "sources" / f"pg{work}.txt"
            catalog = f"https://www.gutenberg.org/ebooks/{work}"
            directory = "/".join(str(work)[:-1]) + f"/{work}/{work}"
            mirrors = ("https://ftp.gwdg.de/pub/misc/gutenberg",
                       "https://mirrors.xmission.com/gutenberg", "https://gutenberg.pglaf.org")
            variants = ("-8", "-0", "") if language == "fi" else ("-0", "", "-8")
            urls = [f"{host}/{directory}{suffix}.txt" for host in mirrors for suffix in variants]
            urls.append(f"https://www.gutenberg.org/cache/epub/{work}/pg{work}.txt")
            parsed = None
            for index, url in enumerate(urls):
                run = runtime.child(f"source-{work}-{index}",
                                    ["curl", "-fsSL", "--max-time", "25", "--max-filesize",
                                     "5000000", url, "-o", path], 30,
                                    allowed_cap=True, allow_error=True)
                if run["status"] == "EXIT":
                    parsed = stock.parse_text(work, language, path, catalog, url)
                if parsed:
                    break
            if not parsed:
                attempts.append(dict(work=work, status="public text or language metadata unavailable"))
                continue
            text, meta = parsed
            if len(text) < 12000 or prior.overlap(work, meta):
                attempts.append(dict(work=work, status="short or overlapping work"))
                continue
            index = sum(label.startswith(language) for label in selected)
            selected[f"{language}{index}"] = (text, meta)
            prior.record(meta)
            attempts.append(dict(work=work, status="selected"))
            if index == 1:
                break
        else:
            raise RuntimeError(f"Fewer than two disjoint public {language} works: {attempts}")
    return selected, attempts
