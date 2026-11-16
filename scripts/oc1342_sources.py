#!/usr/bin/env python3
"""Cached serial public GETs and source receipts for OUTSIDECRIB."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import time
import urllib.request
import urllib.error

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / 'generated/oc1342/cache'
OUT = ROOT / 'results/outside_crib_1342_20261116'
START = dt.datetime(2026, 11, 16, 22, 39, 14, tzinfo=dt.timezone.utc).timestamp()

def checkpoint(stage, **kw):
    now = time.time()
    if now - START > 10800:
        raise TimeoutError('three-hour task limit')
    row = dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(), elapsed_seconds=round(now-START,3), monotonic=time.monotonic(), stage=stage, **kw)
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT/'checkpoints.jsonl').open('a') as f: f.write(json.dumps(row)+'\n')
    return row

def get(url, label, maximum=8*1024*1024):
    CACHE.mkdir(parents=True, exist_ok=True)
    stem = CACHE/(label+'_'+hashlib.sha256(url.encode()).hexdigest()[:16])
    meta = Path(str(stem)+'.json'); body = Path(str(stem)+'.body')
    if meta.exists(): return json.loads(meta.read_text()), body.read_bytes() if body.exists() else b''
    last = CACHE/'last_request.txt'
    if last.exists(): time.sleep(max(0, float(last.read_text())+2.1-time.time()))
    checkpoint('stage1_request', url=url)
    last.write_text(str(time.time()))
    row = dict(url=url, requested_utc=dt.datetime.now(dt.timezone.utc).isoformat(), maximum=maximum)
    data=b''
    try:
        req=urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0 (compatible; NoitaPublicSourceResearch/1342)', 'Accept-Encoding':'identity'})
        try: response=urllib.request.urlopen(req,timeout=35)
        except urllib.error.HTTPError as e: response=e
        with response:
            row.update(status=response.status, final_url=response.url, headers=dict(response.headers))
            data=response.read(maximum+1)
            if len(data)>maximum: raise ValueError('size cap')
        body.write_bytes(data)
        row.update(path=str(body.relative_to(ROOT)), bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    except Exception as e: row['error']=repr(e)
    meta.write_text(json.dumps(row,indent=2)+'\n')
    return row,data

def youtube(data):
    s=data.decode('utf8','replace')
    m=re.search(r'(?:var\s+)?ytInitialPlayerResponse\s*=\s*',s)
    if not m: return {'player_found':False}
    p=json.JSONDecoder().raw_decode(s[m.end():])[0]
    v=p.get('videoDetails',{})
    return {'videoDetails':{k:v.get(k) for k in ['videoId','title','lengthSeconds','author','shortDescription']},'microformat':p.get('microformat',{}),'captions':p.get('captions',{}),'playabilityStatus':p.get('playabilityStatus',{})}

if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('url'); a.add_argument('label'); a.add_argument('--youtube',action='store_true'); args=a.parse_args()
    m,b=get(args.url,args.label)
    print(json.dumps(m,indent=2))
    if args.youtube:
        y=youtube(b); (OUT/(args.label+'_player.json')).write_text(json.dumps(y,indent=2,ensure_ascii=False)+'\n'); print(json.dumps(y,indent=2,ensure_ascii=False))
