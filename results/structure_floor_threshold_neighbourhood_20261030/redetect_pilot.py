#!/usr/bin/env python3
import hashlib,json,subprocess,os
from pathlib import Path
from pilot_partial import SRC,EXPECTED,IDS
P=Path(__file__).resolve().parent
assert hashlib.sha256((SRC/'main_closed.jsonl').read_bytes()).hexdigest()==EXPECTED['main_closed.jsonl']
rows=[json.loads(line)['row'] for line in (SRC/'main_closed.jsonl').read_text().splitlines()]
rows=[q for q in rows if q['trial'] in IDS and q['arm'] in ('LF4','K0')]
assert len(rows)==16
p=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'detect_pilot.cjs')],input=json.dumps([q['S'] for q in rows]),capture_output=True,text=True,check=True,env={**os.environ,'UV_THREADPOOL_SIZE':'1'})
h=json.loads(p.stdout);assert len(h)==16
assert all(x==q['H'] for x,q in zip(h,rows))
print(json.dumps({'observations':len(rows),'span_lists_equal':True,'original_spans':sum(len(x) for x,q in zip(h,rows) if not q['control']),'redetected_null_spans':sum(len(x) for x,q in zip(h,rows) if q['control']),'no_corpus_reads':'wrapper allowlists only three pinned code files'}))
