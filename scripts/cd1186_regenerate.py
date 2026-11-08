"""Recreate owned synthetic inputs only; never reads Eye or relaunches gates."""
from cd1186_common import *
from cd1186_model import draw,encode,replay
from cd1186_sources import source_packet

def main():
 out=G/'regenerated';out.mkdir(exist_ok=True);rows=[]
 for p in sorted((G/'answers').glob('*.json')):
  a=read(p)
  if not all(k in a for k in('config','key','seed','language','ciphertext','plaintext')):continue
  key,sig=draw(a['seed'],a['config']);pt,prov=source_packet(a['language'],a['seed']);ct=encode(a['config'],key,sig,pt);assert key==a['key']and sig==a['sigma']and pt==a['plaintext']and ct==a['ciphertext']and prov==a['provenance'];assert replay(a['config'],key,sig,pt)==ct
  q=out/p.name;write(q,dict(seed=a['seed'],key=key,sigma=sig,plaintext=pt,ciphertext=ct,provenance=prov));rows.append(dict(answer=pin(p),regenerated=pin(q),exact_input_replay=True))
 write(R/'INPUT_REGENERATION1186.json',dict(status='PASS',plants=len(rows),rows=rows,command=PY+' scripts/cd1186_regenerate.py',scope='Owned synthetic answer files only; no Eye/cache access, decoder call, gate rerun or historical-result alteration. Public books regenerated from SOURCES1186URLs with pinned body hashes if absent. Timing/memory logs not byte-reproducible.'))
 print('INPUT_REGENERATION',len(rows),flush=True)
if __name__=='__main__':main()
