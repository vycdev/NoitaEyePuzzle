#!/usr/bin/env python3
"""Paginate a public Mastodon account's statuses (read-only, anonymous).

Used by gather step 2299 to reach the 2023-12-19 diary-cipher post on
@Hempuli@mastodon.gamedev.place and to enumerate its thread.

No login, no token: the public statuses API only. Writes raw JSON pages under
generated/gather_2299/ (ignored) and prints a one-line-per-status index.
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request

HOST = "https://mastodon.gamedev.place"
ACCT = "Hempuli"
UA = "eyeloop-research/1.0 (read-only art-project research)"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "generated", "gather_2299")


def get(url: str) -> object:
    req = urllib.request.Request(url, headers={"User-Agent": UA,
                                              "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=45) as r:
        return json.loads(r.read().decode("utf-8"))


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    acct = get(f"{HOST}/api/v1/accounts/lookup?acct={ACCT}")
    aid = acct["id"]
    print(f"account id={aid} statuses={acct['statuses_count']} "
          f"last_status_at={acct['last_status_at']}", flush=True)
    url = f"{HOST}/api/v1/accounts/{aid}/statuses?limit=40"
    page = 0
    seen = 0
    index = []
    while url and page < 40:
        batch = get(url)
        page += 1
        if not batch:
            break
        with open(os.path.join(OUT, f"statuses_p{page:02d}.json"), "w") as fh:
            json.dump(batch, fh)
        for s in batch:
            seen += 1
            index.append((s["created_at"], s["id"], s["url"],
                          len(s.get("replies_count", 0) or 0) if False else s.get("replies_count"),
                          s.get("in_reply_to_id"),
                          (s.get("content") or "")[:90].replace("\n", " ")))
        oldest = batch[-1]["created_at"]
        print(f"page {page}: {len(batch)} items, oldest {oldest}", flush=True)
        if "2023-12-01" > oldest[:10]:
            break
        url = f"{HOST}/api/v1/accounts/{aid}/statuses?limit=40&max_id={batch[-1]['id']}"
        time.sleep(1.0)
    with open(os.path.join(OUT, "status_index.tsv"), "w") as fh:
        for row in index:
            fh.write("\t".join("" if c is None else str(c) for c in row) + "\n")
    print(f"total {seen} statuses over {page} pages -> {OUT}/status_index.tsv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
