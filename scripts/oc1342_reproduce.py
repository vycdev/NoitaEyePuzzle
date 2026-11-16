#!/usr/bin/env python3
"""Rebuild this puzzle pilot in a fresh owned directory; never loads Eyes.

Use --run to execute the original correctness and feasibility calls. Public
sources are retrieved serially only when unavailable in the existing cache.
This is a reproduction, not fresh owner-gate evidence or historical regrading.
"""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
import time
import urllib.parse
sys.dont_write_bytecode=True
import oc1342_sources as source
import oc1342_books as books
import oc1342_run as runner

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--run',action='store_true');args=ap.parse_args()
    original=source.ROOT;receipt=source.OUT
    stamp=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    fresh=original/'generated/oc1342'/('reproduction_'+stamp)
    assert not fresh.exists();fresh.mkdir()
    runner.ROOT=fresh;runner.G=fresh/'generated/oc1342';runner.OUT=fresh/'results/outside_crib_1342_20261116'
    source.ROOT=fresh;source.CACHE=runner.G/'cache';source.OUT=runner.OUT;source.START=time.time()
    books.ROOT=fresh;books.CACHE=source.CACHE;books.OUT=runner.OUT
    for p in [runner.OUT,runner.G/'tmp',source.CACHE,fresh/'scripts']:p.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(original/'scripts/oc1342_model.py',fresh/'scripts/oc1342_model.py')
    controls=json.loads((receipt/'control_source_pins.json').read_text())
    cached_books=json.loads((receipt/'control_books.json').read_text())
    if all((original/b['body_path']).exists() for b in cached_books):
        for b in cached_books:
            dst=fresh/b['body_path'];dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(original/b['body_path'],dst)
        (runner.OUT/'control_books.json').write_text(json.dumps(cached_books,indent=2)+'\n')
    else:
        # Ask for the recorded revisions, then verify the actually used crib
        # fragments; template rendering itself is not guaranteed immutable.
        revisions={r['page']:r['revision'] for r in controls}
        def pinned_get(url,label):
            parsed=urllib.parse.urlsplit(url);q=urllib.parse.parse_qs(parsed.query)
            page=q.get('page',[None])[0]
            if page in revisions and revisions[page]:
                del q['page'];q['oldid']=[str(revisions[page])]
                url=urllib.parse.urlunsplit(parsed._replace(query=urllib.parse.urlencode(q,doseq=True)))
            return source.get(url,label)
        books.get=pinned_get;books.main()
    new_books=json.loads((runner.OUT/'control_books.json').read_text())
    for b,pin in zip(new_books,controls):
        text=(fresh/b['body_path']).read_text()
        for spaces,label in [(False,'letters'),(True,'space')]:
            value=runner.norm(text,spaces)[:248].encode()
            assert hashlib.sha256(value).hexdigest()==pin[label+'_248_sha256'],('Source fragment changed',b['title'],label)
    candidate=original/'generated/os1341/candidates/seeker_comment_verbatim.txt'
    if candidate.exists():raw=candidate.read_bytes()
    else:
        _,body=source.get('https://web.archive.org/web/20201002182150id_/https://noitagame.com/release_notes/','letter_pinned')
        matches=[m[1] for m in re.finditer(rb'<!--(.*?)-->',body,re.S) if b'Welcome fellow seeker of knowledge' in m[1]]
        assert len(matches)==1;raw=matches[0]
    assert hashlib.sha256(raw).hexdigest()=='f370ddaed1541f64d4c74f2d934b46091fb1d7acc3716375b94aee72d82467a4'
    dst=fresh/'generated/os1341/candidates/seeker_comment_verbatim.txt';dst.parent.mkdir(parents=True);dst.write_bytes(raw)
    protocol=json.loads((receipt/'protocol.json').read_text())
    protocol.update(stage2_deadline_epoch=time.time()+3600,reproduction_utc=dt.datetime.now(dt.timezone.utc).isoformat(),historical_regrading=False)
    (runner.OUT/'protocol.json').write_text(json.dumps(protocol,indent=2)+'\n')
    shutil.copyfile(receipt/'actual_pair_protocol.json',runner.OUT/'actual_pair_protocol.json')
    print('Prepared reproduction:',fresh,flush=True)
    if args.run:
        runner.correctness();runner.pilot()
        import oc1342_actual_pair
        oc1342_actual_pair.main()
    else:print('No solver executed. Add --run for a new immutable reproduction directory.')

if __name__=='__main__':main()
