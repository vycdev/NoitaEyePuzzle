"""Apply the frozen source route with exclusions for the intervening 43-card panel."""

from bk1726_runtime import OUT, WORK, pin, read, write
import ld1719_sources as frozen


def choose(cohort):
    archived_path = frozen.EVALUATOR / "ld1719_opened_sources.json"
    frozen.WORK, frozen.EVALUATOR = WORK, WORK / "evaluator"
    public = frozen.source_route.public
    catalogue = frozen.source_route.catalogue
    prior = frozen.records(cohort)

    # These are the retained 1719 sealed edition directory identifiers. Resolve
    # their aliases from the public catalogue without opening sealed receipts.
    public.CATALOG = frozen.CATALOG / "GUTINDEX.ALL"
    public.FI_ARCHIVE = frozen.CATALOG / "nlfcl-fi-vrt.zip"
    public.FI_MARKER = frozen.CATALOG / "nlfcl-fi-vrt.zip.md5"
    english = public.catalog()
    en = [english[number] | {"edition_id": f"PG:{number}"} for number in (75222, 77315)]
    fi = [row | {"aliases": public.finnish_aliases(row, catalogue.defaultdict(set))["title"]}
          for row, _ in catalogue.finnish_records() if row["id"] in ("597", "70")]
    assert len(fi) == 2
    exclusions = OUT / "PRIOR_SEALED_EDITIONS.json"
    entry = dict(en=en, fi=fi)
    if exclusions.exists():
        assert read(exclusions) == entry
    else:
        write(exclusions, entry)

    # Reference only the named opened receipt and public metadata.
    frozen.records = lambda _: [*prior, *((pin(p), p.read_text()) for p in (archived_path, exclusions))]
    frozen.choose(cohort)
