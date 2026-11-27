"""Verify the separator pilot receipts or regenerate their synthetic inputs."""

import argparse
from urllib.request import urlopen

from se1944_practice import PRACTICE, build_generator, generate, known_native
from se1944_run import FREEZE, PILOT_PATH, rates
from se1944_runtime import LAWS, OUT, ROOT, WORK, pin, read, setup, write
from se1944_stat import F_NAMES, build_fit, ratios, toy_tests


def verify(spec):
    actual = pin(ROOT / spec["path"])
    assert actual == spec, (actual, spec)


def verify_receipts():
    frozen, pilot = read(FREEZE), read(PILOT_PATH)
    assert frozen["status"] == "UNPOWERED_STOP" and not frozen["metric"]
    assert not (OUT / "EYE_ACCESS.json").exists()
    for spec in [*frozen["code"], frozen["pilot"], frozen["public_sources"], pilot["counts"]]:
        verify(spec)
    lines = read(ROOT / pilot["counts"]["path"])
    for metric in F_NAMES:
        law = {name: [ratios(r["planted"]) for r in lines if r["law"] == name] for name in LAWS}
        null = {name: [ratios(x) for r in lines if r["law"] == name for x in r["null"]]
                for name in LAWS}
        assert all(len(law[name]) == 20 and len(null[name]) == 800 for name in LAWS)
        assert rates(law, null, metric) == pilot["stats"][metric]
    print("Verified the sealed metrics, 80 pilot decks and 3,200 matched nulls.")


def regenerate():
    sources = read(OUT / "SOURCES.json")
    catalogue = ROOT / sources["catalogue"]["path"]
    if not catalogue.is_file():
        with urlopen(sources["catalogue_url"], timeout=45) as stream:
            catalogue.write_bytes(stream.read(sources["catalogue"]["bytes"] + 1))
    verify(sources["catalogue"])
    (WORK / "catalogue-url.txt").write_text(sources["catalogue_url"] + "\n")
    panels, native, expected = generate(float("inf"), sources["selected"],
                                        specs=read(FREEZE)["deck_seeds"])
    write(PRACTICE, panels)
    stage0 = read(OUT / "STAGE0.json")
    verify(stage0["practice_untracked"])
    assert stage0["archived_geometry"] == expected
    build_generator(float("inf"))
    assert known_native(native, float("inf")) == stage0["known_key_checks"]
    build_fit(float("inf"))
    observed = toy_tests()
    old = read(OUT / "TOYS.json")
    assert all(old[k] == v for k, v in observed.items())
    print("Regenerated the 160 matching practice panels and rebuilt both native controls.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipts-only", action="store_true")
    args = parser.parse_args()
    setup()
    verify_receipts()
    if not args.receipts_only:
        regenerate()


if __name__ == "__main__":
    main()
