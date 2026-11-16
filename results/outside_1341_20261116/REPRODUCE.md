# Step 1341 reproduction and scope

Use Python 3.12 standard library and existing Pillow for the two PNG checks. The actual Mac interpreter is `/Users/vycdev/eyeloop/venv/bin/python`; the login shell did not expose `python` despite the environment description. No package was installed. Invoke with `-B` to suppress bytecode caches. All generated files live under `generated/os1341/`, whose local `.gitignore` excludes everything; the survey driver creates it.

Logical replay order (the brief inventory renderer originally ran while CDX network requests were in flight; no second numerical worker ran). The ranking command was repeated once to split compact TSV receipts, with an exact unchanged-plan assertion:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/os1341_inventory.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/os1341_survey.py cdx
/Users/vycdev/eyeloop/venv/bin/python -B scripts/os1341_rank.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/os1341_survey.py snapshots
/Users/vycdev/eyeloop/venv/bin/python -B scripts/os1341_review.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/os1341_survey.py stage4
/Users/vycdev/eyeloop/venv/bin/python -B scripts/os1341_verify.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/os1341_survey.py offline
```

The committed drivers retain this run's three-hour deadline. A later network acquisition needs new owner direction, a newly named run/window/cache and preservation of these receipts. Cached offline summary logic is available as `parse_cdx`/`summary` in the survey module; importing it performs no request. `offline_replay.json` records the executed in-window replay. `verification.json` independently counts raw JSON column positions without calling the production parser/summary and checks all successful snapshot payloads against SHA-1/base32 CDX digests and Memento timestamps. Full queries have an explicit 150,000-row guard; none reached it, and their URL-key counts equal their independent collapsed queries.

Every exact request URL has one metadata/body pair, including error/empty bodies. `requests.jsonl` records request-unit start times. No cached URL was re-requested. Redirects, where a public HTTP client follows them, are part of a request unit, not separately counted network exchanges. CDX failures back off before a different scheme; failed snapshot requests back off and receive no replacements. Public documentation was also read through the web reader at the linked Internet Archive repository; its internal network exchanges are not included in the 74 scripted GET units.

The first cached HTTP response was a real 503 maintenance page. The initial writer used `Path.with_suffix`, which treated the domain's dot as a suffix and caused a cache-key assertion before a second request. The corrected writer appends suffixes and reuses the preserved legacy metadata by exact URL. No response or source result was lost or re-queried. Gzip decoding is accepted explicitly. The initial 2,577-flag JSON remains byte-preserved under ignored storage; the expanded 4,400-flag table adds other non-HTML MIME types, while the selected 60-URL menu remains fixed. Per-domain TSVs keep the largest committed result below 1 MiB.

`snapshot_plan.json` ranks source relevance before body retrieval; it downweights feed/trackback duplicates and executable downloads, selects adjacent different-digest captures, and skips three WARC records already >=2 MiB. WARC size is compressed and is only a conservative skip criterion: every actual response also has a strict body cap below 2 MiB. Fifty-three payloads succeeded; seven exact URLs failed with connection-refused errors. No guessed alternative captures or extra archived snapshots were fetched. The rank and incomplete coverage are exploratory, not a statistical selection test or absence proof.

`os1341_review.py` writes source/comment/hidden/meta/link packets, exact raw and visible/comment diffs, and 510 verbatim long-or-keyword source strings under ignored storage. Those strings include routine release prose, templates and marketing; they are not 510 alleged plaintexts. No linked scripts/media outside the fixed menu were fetched during source inspection. The two PNGs were viewed; the white engine logo additionally needed an alpha-channel inspection image, with the raw payload unchanged. `manual_review.json` records specific source interpretations separately from automatic checks.

The sole retained handoff candidate is the 55-word hidden source letter. `os1341_verify.py` extracts its raw byte span directly from the three pinned archived HTML responses, checks exact equality with the current page, and writes `generated/os1341/candidates/seeker_comment_verbatim.txt`. It preserves CRLFs, outer whitespace and the source typos. The 345-byte SHA-256 is in `candidate_manifest.json`; no normalisation, position alignment, cipher/key rule or Eye value is read. The raw source/complete prose is kept ignored instead of redistributed in the report.

All input discovery was restricted to Git-listed allowed notes, named source records, `research-map.html` and public read-only URLs. Forbidden concurrent-job names were removed before note-content reads. No broad scratch/results/raw/truth search, private fixture read/hash/search, game execution, login, contact, external research post, unrelated-process intervention, system/power change or power/event-log audit occurred. The initial `git ls-files data` was filename-only; no cipher/raw data content was opened. The side lane edits only task-specific files and its one pending handoff.
