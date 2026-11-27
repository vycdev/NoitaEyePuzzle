"""Reproduce the five-glyph rule's archived practice counts before new draws."""

from unittest.mock import patch

import rt1948_run as old
from ft1578_runtime import read, verify
from rh1951_runtime import HISTORY, ROOT, WORK, begin, checkpoint, git, remaining, setup


REVISION = "c3a934809"
REPLAY_LAWS = ("L1249", "Shared2-875")
ATLAS = ROOT / "results/recoveratlas_1946_20261127/FREEZE.json"
FACTS = (44, 109, 110, 111, 123, 124, 129, 130, 131, 132, 144, 145, 146, 147)


def frozen_rule():
    rule_path = HISTORY / "rt1948_RULE.json"
    digest_path = HISTORY / "rt1948_RULE_SHA256.json"
    rule = read(rule_path)
    digest = read(digest_path)
    for spec in (digest, rule["seeds"], rule["protocol"], *rule["scripts"]):
        verify(spec)
        old.assert_pin(spec, git("show", f"{REVISION}:{spec['path']}"))
    assert git("show", f"{REVISION}:{digest_path.relative_to(ROOT)}") == digest_path.read_bytes()
    assert rule["rule"] == [["return_length", ">=", 5]]
    return rule, digest


def replay():
    freeze, digest = frozen_rule()
    registry = read(ATLAS)
    assert registry["version"] == "rx1946-v1"
    for spec in [*registry["code"], *registry["inherited_input_pins"]]:
        verify(spec)
    from rx1946_detector import tests

    detector = tests()
    archived = read(HISTORY / "rt1948_STAGE1.json")
    assert detector["controls"] == read(ATLAS.with_name("TOYS.json"))["controls"]
    with patch.multiple(old, WORK=WORK, check_time=remaining):
        sources = old.Sources()
        seeds = read(ROOT / freeze["seeds"]["path"])["holdout"]
        assert seeds == list(sources.specs("holdout", old.N_PER_RECIPE_HALF))
        with patch.object(old, "LAWS", REPLAY_LAWS):
            tables, decks, summaries, _ = old.sample(sources, seeds, freeze["rule"])
            scores = old.rule_results(tables, freeze["rule"])
            for recipe in old.RECIPES:
                recipe_scores = old.rule_results(tables, freeze["rule"], (recipe,))
                assert recipe_scores == {law: archived["by_recipe"][recipe][law]
                                         for law in REPLAY_LAWS}
    assert scores == {law: archived["scores"][law] for law in REPLAY_LAWS}
    for group, count in decks.items():
        assert count == archived["deck_counts"]["/".join(group)]
    for group, counts in summaries.items():
        assert counts == archived["by_deck"]["/".join(group)]
    class_receipt = old.class_receipt(tables)
    classes = read(HISTORY / "rt1948_HOLDOUT_CLASSES.json")["classes"]
    assert class_receipt == {name: classes[name] for name in class_receipt}
    return dict(rule=digest, revision=REVISION, scores=scores,
                historical_decks={"/".join(group): count for group, count in decks.items()},
                exact_class_tables=len(class_receipt), detector=detector,
                cell_tests=old.cell_tests())


def check_ledger():
    fact_lines = (ROOT / "notes/EYE_FACTS.md").read_text().splitlines()
    by_number = {line.split(".", 1)[0]: line for line in fact_lines}
    assert all(str(number) in by_number for number in FACTS)
    ledger = (ROOT / "notes/IDEAS.md").read_text()
    assert "Step750" in ledger and "Step747" in ledger
    assert "minimum deletion" in ledger and "every fork inequality" in ledger
    return dict(facts=list(FACTS), exact_duplicate=False,
                prior_fork_checks=[747, 750],
                distinction="1948 already selected, tested and failed the same rule. "
                            "This declared correction tests fresh decks with false-control ties "
                            "and deck-level uncertainty. Opening and passage versus fork checks "
                            "receive no novelty credit.")


if __name__ == "__main__":
    setup()
    begin("STAGE0")
    try:
        ledger = check_ledger()
        replayed = replay()
    except Exception as error:
        checkpoint("STAGE0", "FAILED", error=repr(error), eye_glyph_reads=0)
        raise
    checkpoint("STAGE0", "PASS", ledger=ledger, eye_glyph_reads=0, **replayed)
