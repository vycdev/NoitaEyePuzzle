"""Generate and reserve fresh arc-shaped practice decks, without reading Eye glyphs."""

from dataclasses import replace
from shutil import copyfile
from unittest.mock import patch

import ab1904_model as arc
import ab1904_run as prior
from ab1904_score import cuts_for
from as1905_clock import OUT, WORK, awake, check, event, write
import cc1886_run
import ce1888_practice
from cp1876_allocate import allocate
from es1884_load import LENGTHS, digest, pin, read
from es1884_practice import merged
from fm1577_common import encrypt
from fs1883_geometry import forks

SEED = "as1905/v1"
CAP = 1200
CASES = (("dev-English", "FORM"), ("dev-Finnish", "QUOTE"),
         ("test-English", "QUOTE"), ("test-Finnish", "FORM"))


def guard():
    check()
    if awake() >= CAP:
        raise TimeoutError("Intake awake cap")


def source_guard(pairs):
    """Replay step 1903 and every step 1904 draw, including rejected passages."""
    historical = prior.old_reservations(pairs)
    old = read(prior.PILOT_GUARD)
    closeout = read(prior.artifact("CLOSEOUT"))
    assert pin(prior.PILOT_GUARD) in closeout["retained_ignored"]
    expected = read(prior.artifact("STAGE0"))
    assert expected["reservations"] == pin(prior.GUARD)
    books = dict(English=prior.english_source()[0], Finnish=historical["Finnish"]["book"])
    audits = dict(English=prior.english_source()[1], Finnish=historical["Finnish"]["audit"])
    for lang, info in historical.items():
        inherited = old["inherited"][lang]
        assert digest(info["replayed_intervals"]) == digest(inherited["replayed_intervals"])
        assert digest(info["book"].forbidden) == digest(inherited["blocked_union"])
    assert audits == old["sources"]
    for attempt in old["attempts"]:
        guard()
        lang = attempt["seed"].split("/")[3]
        _, used, _ = prior.prior.source_with_split(books[lang], attempt["seed"], pairs)
        assert digest(used) == digest(attempt["ranges"])
        books[lang] = reserve(books[lang], used)
    return books, audits, historical, old


def reserve(book, used):
    assert all(b <= c or d <= a for a, b in used for c, d in book.forbidden)
    assert sum(b-a for a, b in used) == sum(b-a for a, b in merged(used))
    return replace(book, forbidden=tuple(merged([*book.forbidden, *used])))


def physical(law, text, label, shape):
    for attempt in range(prior.prior.KEY_ATTEMPTS):
        guard()
        seed = f"{label}/{law}/key/{attempt}"
        if law == prior.PLANT:
            key, anchor = arc.arc_key(prior.rng(seed), len(prior.ALPHABET))
        else:
            key, anchor = prior.candidate_key(law, seed), None
        reset, rows, readers = key
        assert len(set(map(tuple, rows))) == len(prior.ALPHABET)
        glyphs = encrypt(text, *key)
        prior.assert_roundtrip(text, glyphs, key)
        if prior.prior.matches_geometry(glyphs, *shape):
            if anchor is not None:
                assert all({i for i, x in enumerate(row) if i != x}
                           <= set(arc.sites(arc.CARDS, anchor, arc.ARC)) for row in rows)
            return dict(glyphs=glyphs, readers=readers), dict(
                anchor=anchor, reset=reset, readers=readers, moves=rows, seed=seed), attempt + 1
    return None, None, prior.prior.KEY_ATTEMPTS


def intake():
    event("stage0_start", awake_cap_seconds=CAP)
    with (patch.object(prior, "check", guard),
          patch.object(ce1888_practice, "ALPHABET", prior.ALPHABET),
          patch.object(cc1886_run, "ALPHABET", prior.ALPHABET)):
        pairs, raw, windows, released, _ = prior.prior.geometry()
        shape = pairs, raw, windows, released
        books, audits, inherited, old = source_guard(pairs)
        # Reuse the exact deterministic 1904 verification. Redirect all writes
        # and clock events to this experiment's generated directory.
        copyfile(prior.artifact("STAGE0"), WORK / "ab1904_STAGE0.json")
        with (patch.object(prior, "OUT", WORK), patch.object(prior, "WORK", WORK),
              patch.object(prior, "event", lambda *a, **kw: None)):
            prior.stage1()
        old_checks = read(prior.OUT / "ab1904_STAGE1.json")
        rerun = read(WORK / "ab1904_STAGE1.json")
        assert rerun == old_checks
        inherited_union = {lang: book.forbidden for lang, book in books.items()}

        plan = {}
        coords = [tuple(w[k] for k in ("i", "s", "j", "t", "n")) for w in windows]
        for quota in (600, 150):
            plan[str(quota)] = allocate(LENGTHS, coords, quota)[1]
        # Include the differentiating glyph at the last fork (the number
        # stored in the geometry is the length of the shared prefix).
        plan["opening"] = tuple(cuts_for(pairs, len(LENGTHS)))
        plan["zero"] = (0,) * len(LENGTHS)
        assert sum(plan["opening"]) == sum(max(t for a, b, t in pairs if i in (a, b)) + 1
                                           for i in range(len(LENGTHS)))

        reservations, manifest = [], {}
        for case, form in CASES:
            phase, lang = case.split("-")
            laws = (prior.PLANT, "W4") if phase == "test" else (prior.PLANT,)
            for source_index in range(prior.prior.SOURCE_ATTEMPTS):
                guard()
                label = f"{SEED}/{phase}/{lang}/source/{source_index}"
                forms, used, passage = prior.prior.source_with_split(books[lang], label, pairs)
                books[lang] = reserve(books[lang], used)
                attempt = dict(case=case, source_seed=label, ranges=used, tries={}, accepted=False)
                reservations.append(attempt)
                text, _, _, _ = ce1888_practice.project(forms[form][0], passage, label, raw)
                assert forks(text) == pairs and tuple(map(len, text)) == LENGTHS
                plain = [[prior.ALPHABET.index(letter) for letter in row] for row in text]
                arms, keys = {}, {}
                for law in laws:
                    packet, key, count = physical(law, plain, label, shape)
                    attempt["tries"][law] = count
                    if packet is None:
                        break
                    arms[law], keys[law] = packet, key
                else:
                    attempt["accepted"] = True
                    break
            else:
                raise RuntimeError(f"Source/physical geometry admission exhausted for {case}")

            if phase == "test":
                null_seed = f"{label}/relabel"
                glyphs, moved = prior.matched(arms[prior.PLANT]["glyphs"], null_seed, shape)
                assert sum(moved) > 0 and glyphs != arms[prior.PLANT]["glyphs"]
                arms["shuffle"] = dict(glyphs=glyphs, readers=arms[prior.PLANT]["readers"])
                keys["shuffle"] = dict(seed=null_seed, moved=moved)
            folder = WORK / phase
            folder.mkdir(exist_ok=True)
            public, answer = folder / f"{case}_input.json", folder / f"{case}_answer.json"
            write(public, arms)
            write(answer, dict(plain=plain, keys=keys))
            manifest[case] = dict(form=form, draws=attempt["tries"], source_seed=label,
                                  entropy_seeds={law: key["seed"] for law, key in keys.items()},
                                  input=pin(public), answer=pin(answer))

    write(OUT / "as1905_RESERVATIONS.json", dict(
        sources=audits, prior_guard=pin(prior.PILOT_GUARD), inherited_union=inherited_union,
        attempts=reservations, final_union={lang: book.forbidden for lang, book in books.items()}))
    write(OUT / "as1905_STAGE0.json", dict(
        inherited_1903_draws={name: item["replayed_draws"] for name, item in inherited.items()},
        replayed_1904_draws=len(old["attempts"]), roundtrip_messages=rerun["roundtrip_messages"],
        tested_toy_scores=rerun["toy_score_agreements"], geometry=pin(prior.prior.BUNDLE),
        admitted_cases=manifest, physical_candidates=sum(sum(a["tries"].values()) for a in reservations),
        supply_cuts=plan, lengths=LENGTHS, distinct_local_rows=len(arc.local_menu(6)),
        opening_pairs=len(pairs), raw_windows=len(raw), trimmed_windows=len(windows), eye_reads=0))
    event("stage0_complete", complete=True, admitted_cases=len(manifest), early_roundtrips=rerun["roundtrip_messages"],
          physical_messages=9 * sum(sum(a["tries"].values()) for a in reservations), eye_reads=0)


if __name__ == "__main__":
    try:
        intake()
    except BaseException as exc:
        event("stage0_stopped", complete=True, error=str(exc))
        raise
