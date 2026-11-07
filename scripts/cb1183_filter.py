"""Owned wrappers around unchanged sound puzzle prefilters."""
from cb1183_harness import *
import struct

def crib(e,n):return [[ABC.index(c)for c in s[:min(n,OPEN[b])]]for b,s in enumerate(e['prefixes'])]
def toff_filter(ct,entries,tag):
 ip=G/f'inputs/{tag}.filter.json';op=G/f'outputs/{tag}.filter.json';write(ip,dict(ct=ct,entries=entries))
 if not op.exists():
  mon=child(['scripts/cb1183_worker.py','toff_filter',ip,op],120,tag+'_filter')
  assert mon['reason']=='EXIT',mon
 return read(op)['rows']

def pole_prepare(ct,tag):
 base=G/f'menu/{tag}.base.bin';ip=G/f'inputs/{tag}.prep.json';op=G/f'outputs/{tag}.prep.json'
 if not op.exists():
  write(ip,dict(ct=ct,binary=str(base)));mon=child(['scripts/cb1183_worker.py','pole_prepare',ip,op],120,tag+'_prep');assert mon['reason']=='EXIT',mon
 return base

def pole_filter(ct,entries,tag,base=None):
 base=base or pole_prepare(ct,tag);rp=G/f'menu/{tag}.requests.bin';op=G/f'outputs/{tag}.filter.jsonl'
 if not op.exists():
  with rp.open('wb')as f:
   f.write(struct.pack('<i',len(entries)))
   for e in entries:
    constraints=[((t if t<49 else t-ALIGN[b])%17,ct[b][t],-1 if t<49 else b,a)for b,row in enumerate(crib(e,8))for t,a in enumerate(row)]
    f.write(struct.pack('<i',len(constraints)))
    for x in constraints:f.write(struct.pack('<iiii',*x))
  mon=child([G/'cb1183_prefilter',base,G/'menu/forward.bin',rp,op,'15','0'],15*len(entries)+20,tag+'_filter',native=True)
  # An outer cap never invalidates the unprocessed suffix.
  if not op.exists():return [dict(status='CAPPED',reason=mon['reason'])for _ in entries]
 rows=[json.loads(x)for x in op.read_text().splitlines()]
 rows += [dict(status='CAPPED',reason='OUTER_LIMIT_UNPROCESSED')for _ in range(len(entries)-len(rows))]
 assert len(rows)==len(entries)
 return rows
