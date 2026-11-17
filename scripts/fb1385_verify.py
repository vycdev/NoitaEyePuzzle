#!/Users/vycdev/eyeloop/venv/bin/python
"""Timed independent finite text/key checks; no solver changes or fresh inputs."""
import os,sys
sys.dont_write_bytecode=True
from fb1385_run import *
beg=awake();op=Path(sys.argv[1]);spec=read(sys.argv[2]);checked=0;messages=0;chars=0
if spec.get('brute'):
 texts,keys,total=brute_toy(Path(spec['source']))
 expected={bytes.fromhex(s) for s in spec['expected']};assert texts==expected
 result=dict(brute_texts=len(texts),brute_keys=keys,total_keys=total,all_four_modes_equal=True)
else:
 for c in spec['runs']:
  p=parse_input(ROOT/c['source']);p['language']=c.get('language','en');allowed=[set(b) for b in bankread(ROOT/c['bank'])] if c.get('bank') else None;rows=[]
  def process(rows):
   global checked,messages,chars
   assert resource.getrusage(resource.RUSAGE_SELF).ru_maxrss<=3*1024**3
   for i in range(0,len(rows),128):auditbatch([r['witness'] for r in rows[i:i+128]],p,allowed)
   for r in rows:
    w=r['witness'];assert physical(w['plaintext'],dict(T=w['T'],q=w['q']),p['n'])==p['ciphertext']
    if len(p['ciphertext'])==9:assert abs(score(w['plaintext'],p)-w['S_unknown_mean'])<1e-9
    checked+=1;messages+=len(p['ciphertext']);chars+=sum(map(len,p['ciphertext']))
  with gzip.open(c['stream'],'rt') as f:
   for line in f:
    rows.append(json.loads(line))
    if len(rows)==128:process(rows);rows=[]
  if rows:process(rows)
 result=dict(witnesses=checked,messages=messages,characters=chars,legal_keys=True,all_nine_exact_reencrypt=True,S_recount=True)
write(op,dict(status='PASS',elapsed_seconds=awake()-beg,peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,**result))
