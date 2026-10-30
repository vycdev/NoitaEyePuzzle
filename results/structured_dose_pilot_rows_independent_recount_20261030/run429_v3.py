#!/usr/bin/env python3
"""Frozen selector, own measurement and deterministic reconstruction."""
import argparse, hashlib, json, os, pathlib, time
import recount429_v3 as r
ROOT=pathlib.Path(__file__).resolve().parent
SOURCE=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/structured_key_dose_frontier_20261030/generated/pilot_packets.jsonl')
SHA='73033bafb3927d08bc59f44b60c35fc99de13692d8d09fb9529bd5dd561848d2'
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def dump(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def export(dest):
    assert digest(SOURCE)==SHA
    rows=[]
    with SOURCE.open() as f:
        for line in f:
            q=json.loads(line);rows.append({k:q[k] for k in ('id','trial','control','language','S','H')})
    r.validate(rows);dest.mkdir(parents=True,exist_ok=True)
    (dest/'export.jsonl').write_text(''.join(json.dumps(q,sort_keys=True,separators=(',',':'))+'\n' for q in rows))
    return rows

def calc(rows):
    result=[]
    for row in rows:
        q=dict(row);q['measurement']=r.measure(row);result.append(q)
    return result

def store(dest,measured):
    dest.mkdir(parents=True,exist_ok=True)
    (dest/'measurements.jsonl').write_text(''.join(json.dumps({k:q[k] for k in ('id','trial','control','language','measurement')},sort_keys=True,separators=(',',':'))+'\n' for q in measured))
    dump(dest/'rows.json',r.summarize(measured));(dest/'report.txt').write_text(r.prose(r.summarize(measured)))
    dump(dest/'language_rows.json',{lang:r.summarize([q for q in measured if q['language']==lang]) for lang in ('en','fi')})

def select(rows):
    selected=[]
    for arm in ('K0','OR0','AP0','R8'):
        for lang in ('en','fi'):
            q=next(q for q in rows if q['id']==arm and q['language']==lang)
            for name in (arm,arm+'_NULL'):
                selected.append(next(x for x in rows if x['id']==name and x['language']==lang and x['trial']==q['trial']))
    assert len(selected)==16
    return selected

def main():
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['export','pilot','full','rebuild']);ap.add_argument('dest');a=ap.parse_args();dest=pathlib.Path(a.dest)
    if a.stage in ('export','rebuild'): rows=export(dest)
    else:
        rows=[json.loads(x) for x in (ROOT/'generated/v3/export/export.jsonl').read_text().splitlines()];r.validate(rows)
    if a.stage=='export':return
    if a.stage=='pilot':rows=select(rows)
    start=time.monotonic();measured=calc(rows);store(dest,measured)
    dump(dest/'timing.json',{'seconds':time.monotonic()-start,'records':len(rows)})
if __name__=='__main__':main()
