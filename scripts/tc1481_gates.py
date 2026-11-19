"""Conditional fresh literature panel and verdict-only Eye runner."""

from hashlib import sha256
from html import unescape
import random
import re
from urllib.parse import quote, unquote

from cl1479_pilot import rank_bank, shapes
from cl1479_sources import FI_CATEGORIES, archive, fetch, norm, normalize_prose, pg_ids
from tc1481_packets import OLD, REPEAT, geometry, positions, prose_draw
from tc1481_run import CLOSEOUT, OUT, ROOT, WORK, batch, clock, pin, read, remaining, write
from tc1481_stages import plan_panel, payload, summarize

EYE_INPUT = "data/derived/messages.json"
FRESH_WINDOWS = (0, 3, 9, 17)
ENGLISH = (
    "Life's Handicap/Without Benefit of Clergy",
    "Life's Handicap/The Incarnation of Krishna Mulvaney",
    "Life's Handicap/The Man Who Was",
    "Many Inventions/An Error in the Fourth Dimension",
    "Many Inventions/Brugglesmith",
    "The Happy Prince and Other Tales/The Remarkable Rocket",
    "The Happy Prince and Other Tales/The Devoted Friend",
    "In a German Pension/Germans at Meat",
    "The Garden Party, and Other Stories/At the Bay",
    "The Garden Party, and Other Stories/The Daughters of the Late Colonel",
    "Dubliners/Clay", "Dubliners/The Boarding House", "Dubliners/Counterparts",
    "The Yellow Wall Paper", "The Lady, or the Tiger?", "The Open Boat",
    "The £1,000,000 Bank-Note and Other New Stories/The Million Pound Bank Note",
)


def source_paragraphs(html):
    text = re.sub(r"<(style|script)\b[^>]*>.*?</\1>", "", html, flags=re.S)
    text = re.sub(r'<span[^>]*class="[^"]*pagenum[^"]*"[^>]*>.*?</span>', "", text, flags=re.S)
    paragraphs = [unescape(re.sub(r"<[^>]*>", "", p)).strip()
                  for p in re.findall(r"<p\b[^>]*>(.*?)</p>", text, re.S)]
    return normalize_prose(" ".join(p for p in paragraphs if len(p) >= 95 and len(p.split()) >= 15
                                     and not p.startswith(("This work", "Please see", "Tämä teos on"))))


def confirm_sources():
    """Reserve two unused English and two unused Finnish works."""
    if (OUT/"CONFIRM_SOURCES.json").is_file():
        return read(OUT/"CONFIRM_SOURCES.json")["books"]
    from tc1481_packets import old_source_text

    known, ebooks, revision, metadata = archive()
    previous = read(f"{OLD}/SOURCES.json")["books"]
    for book in previous:
        known.update(norm(book[key]) for key in ("title", "page", "canonical", "url"))
        ebooks.update(book["PG_aliases"])
    previous_texts = [old_source_text(book) for book in previous]
    directory = WORK/"fresh_books"
    directory.mkdir(exist_ok=True)
    fi_pages, books, attempts = [], [], []
    for i, url in enumerate(FI_CATEGORIES):
        try:
            _, html = fetch(url, directory, f"category_fi{i}.html")
            group = html.split('id="mw-pages"', 1)[-1]
            fi_pages.extend(unescape(unquote(p)).replace("_", " ")
                            for p in re.findall(r'href="/wiki/([^"#]+)"', group))
        except OSError as error:
            attempts.append(dict(url=url, reason=str(error)))
    menus = {"en": ENGLISH, "fi": list(dict.fromkeys(p for p in fi_pages if p and p[0].isalpha()
                                                     and ":" not in p and "/" not in p))}
    for lang, pages in menus.items():
        count = 0
        for page in pages:
            if count == 2 or remaining() < CLOSEOUT+90:
                break
            candidate = page.rsplit("/", 1)[-1]
            aliases = {norm(candidate), norm(page)}
            if aliases & known:
                continue
            suffix = sha256(page.encode()).hexdigest()[:12]
            url = f"https://{lang}.wikisource.org/wiki/" + quote(page.replace(" ", "_"))
            try:
                path, html = fetch(url, directory, f"{lang}_{suffix}.html")
                found = re.search(r'<link rel="canonical" href="([^"]+)"', html)
                canonical = unescape(found[1]) if found else url
                aliases.update((norm(canonical), norm(canonical.rsplit("/", 1)[-1])))
                pg = pg_ids(html)
                links = sorted({unescape(v) for v in re.findall(r'href="([^"]+)"', html)
                                if "gutenberg.org" in v or "runeberg.org" in v})
                aliases.update(map(norm, links))
                assert not aliases & known and not pg & ebooks, "prior canonical or provider alias"
                prose = source_paragraphs(html)
                tokens = prose.split()
                assert len(prose) >= 4200, "short prose"
                if lang == "en":
                    assert tokens.count("the") >= 16 and tokens.count("and") >= 8, "English check"
                else:
                    assert tokens.count("ja") >= 12 and tokens.count("ja") >= 4*tokens.count("och"), "Finnish check"
                assert not any(a[i:i+128] in b for prior in previous_texts
                               for a, b in ((prior, prose), (prose, prior))
                               for i in range(0, len(a)-128, 521)), "sampled body alias"
                text = directory/f"{lang}{count}.txt"
                text.write_text(prose)
                books.append(dict(title=candidate, language=lang, canonical=canonical, url=url,
                                  raw=pin(path), normalized=pin(text), PG_aliases=sorted(pg),
                                  provider_links=links))
                known.update(aliases)
                ebooks.update(pg)
                previous_texts.append(prose)
                count += 1
            except (AssertionError, OSError, UnicodeError) as error:
                attempts.append(dict(url=url, reason=str(error)))
    write(OUT/"CONFIRM_SOURCES.json", dict(books=books, attempts=attempts, metadata=metadata,
                                       alias_archive_revision=revision))
    return books


def fresh_confirm(protocol, arm):
    clock("stage2_before", authorized=True, chosen_arm=arm, raw_eye_reads=0)
    books = confirm_sources()
    if [b["language"] for b in books] != ["en", "en", "fi", "fi"]:
        write(OUT/"STAGE2.json", dict(ran=False, pass_gate=False,
                                     reason="Four distinct alias-cleared public editions unavailable."))
        clock("stage2_after", plants=0, authorized_eye=False)
        return False
    windows, _ = shapes()
    banks = rank_bank(set(FRESH_WINDOWS), windows)
    clock("stage2_frozen", seeds=protocol["confirm_seeds"], windows=FRESH_WINDOWS)
    rng, shuffle = map(random.Random, protocol["confirm_seeds"])
    cases = []
    for i, (w, book) in enumerate(zip(FRESH_WINDOWS, books, strict=True)):
        text = (ROOT/book["normalized"]["path"]).read_text()
        row = prose_draw(windows[w], text, rng, shuffle)
        row.update(case=f"{book['language']}{i%2}", language=book["language"], book=book["title"],
                   wrong=[c for c in banks[w] if c["phrase"] != row["true"]][:10])
        cases.append(row)
    inputs = WORK/"CONFIRM_INPUTS.json"
    write(inputs, cases)
    jobs, info = plan_panel(cases, (arm,), protocol, ("true", "wrong"), "confirm")
    done = {}
    finished = False

    def checkpoint():
        totals, curves = summarize(info, done, (arm,))
        arm_totals = totals[arm]
        passed = (finished and arm_totals["true"]["NOT REFUTED"] == 4 and
                  arm_totals["wrong"]["REFUTED"] >= 20 and arm_totals["wrong"]["UNRUN"] == 0)
        write(OUT/"STAGE2.json", dict(
            ran=True, pass_gate=passed, arm=arm, totals=totals, curves=curves, inputs=pin(inputs),
            rows=[info[label] | row for label, row in done.items()], raw_eye_reads=0,
            completed=finished,
        ))
        return passed

    try:
        for label, row in batch(jobs, protocol["cap_seconds"]):
            done[label] = row
            checkpoint()
        finished = True
    except TimeoutError:
        pass
    passed = checkpoint()
    clock("stage2_after", plants=len(cases), verdicts=len(done), authorized_eye=passed)
    return passed


def eye_run(protocol, arm, new_batch_limit=None):
    pilot = read(OUT/"PILOT.json")
    confirm = read(OUT/"STAGE2.json")
    assert pilot["pass_gate"] and confirm["pass_gate"] and arm == pilot["arm_selected"] == confirm["arm"]
    for stamp in protocol["scripts"] + protocol["predecessors"]:
        assert pin(stamp["path"]) == stamp
    clock("stage3_before", authorized=True, arm=arm)
    old_rank = read(f"{REPEAT}/EYE_VERDICTS.json")["proposed_crib_receipt"]
    assert pin(old_rank["path"]) == old_rank
    ranked = read(old_rank["path"])
    assert len(ranked) == 200
    freeze_path = OUT/"EYE_FREEZE.json"
    config = dict(candidate_list=old_rank, cap_seconds=protocol["cap_seconds"], arm=arm,
                  geometry=pin(f"{REPEAT}/STAGE0.json"), checker=pin("scripts/tc1481_model.py"),
                  runner=pin("scripts/tc1481_gates.py"), protocol=pin(OUT/"PROTOCOL.json"),
                  pilot=pin(OUT/"PILOT.json"), confirm=pin(OUT/"STAGE2.json"),
                  ranking="Identical 1478 file order; rank is one-based.",
                  input=EYE_INPUT, first_glyph_included=True)
    if freeze_path.is_file():
        assert config == read(freeze_path)
    else:
        write(freeze_path, config)
    raw = read(EYE_INPUT)["messages"]
    messages = sorted(raw.values(), key=lambda row: row["engine_id"])
    assert [m["engine_id"] for m in messages] == list(range(9))
    cipher = [row["values"] for row in messages]
    windows, _ = shapes()
    jobs, info = [], {}
    for rank, row in enumerate(ranked, 1):
        w, phrase = windows[row["window"]], row["phrase"]
        assert len(phrase) == w["n"]
        label = f"eye_{rank:03}"
        info[label] = dict(rank=rank, window=row["window"], crib_sha256=sha256(phrase.encode()).hexdigest())
        jobs.append((label, payload(cipher, positions(w, 1), phrase, arm, protocol["bystanders_eyes"],
                                    eye=True, profile=protocol["cp_profile"])))
    output = OUT/"STAGE3.json"
    done = {}
    if output.is_file():
        previous = read(output)
        assert previous["freeze"] == pin(freeze_path)
        done = {f"eye_{row['rank']:03}": row for row in previous["rows"]}
    pending = [(label, job) for label, job in jobs if label not in done]
    if new_batch_limit is None:
        # Leave all selected children their entire frozen cap.
        new_batch_limit = 2*max(0, int((remaining()-CLOSEOUT-15) // config["cap_seconds"]))
    todo = pending[:new_batch_limit]

    def save():
        rows = sorted(done.values(), key=lambda row: row["rank"])
        write(output, dict(ran=True, freeze=pin(freeze_path), rows=rows,
                           counts={status: sum(r["verdict"] == status for r in rows)
                                   for status in ("REFUTED", "NOT REFUTED", "TIMEOUT")},
                           outstanding=len(ranked)-len(rows),
                           survivor_ranks=[r["rank"] for r in rows if r["verdict"] == "NOT REFUTED"],
                           readable_texts=0, key_or_continuation_returned=False, raw_eye_reads=1))

    for label, result in batch(todo, config["cap_seconds"]):
        done[label] = info[label] | {"verdict": result["verdict"]}
        save()
    save()
    clock("stage3_after", verdicts=len(done), outstanding=len(ranked)-len(done), raw_eye_reads=1)
    return len(ranked)-len(done)


def confirmed_run():
    pilot = read(OUT/"PILOT.json")
    protocol = read(OUT/"PROTOCOL.json")
    arm = pilot["arm_selected"]
    assert pilot["pass_gate"] and arm in ("T2", "T9")
    if fresh_confirm(protocol, arm):
        eye_run(protocol, arm)
    else:
        clock("stage3_before", authorized=False)
        write(OUT/"STAGE3.json", dict(ran=False, reason="Fresh confirmation gate closed.",
                                     verdicts=0, raw_eye_reads=0, readable_texts=0))
        clock("stage3_after", verdicts=0, raw_eye_reads=0)
