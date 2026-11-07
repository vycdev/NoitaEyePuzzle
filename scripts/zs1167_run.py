"""Timed calls, output sealing and independent key verification."""
from zs1167_solver import *
def call(spec,cap,tag):
 if spec is None:return dict(status='CAPPED',complete=False,reason='Frozenparentnullconstructioncap'),None,{}
 tag=os.environ.get('ZS1167_CALL_PREFIX','')+tag
 spec=spec|dict(seconds=max(.01,cap-2));ip=G/f'inputs/{tag}.json';write(ip,spec)
 op=G/f'outputs/{tag}.raw.json';script='scripts/zs1167_sat.py' if spec.get('backend')=='successor_sat' else 'scripts/zs1167_solver.py'
 mon=child(script,[ip,tag],cap,tag)
 if mon['reason']=='EXIT' and op.exists():
  raw=read(op);o=decode(raw,spec)
 elif mon['reason'] in ('TIME','MEMORY'):raw={};o=dict(status='CAPPED',reason=mon['reason'],seconds=mon['seconds'])
 else:raise RuntimeError(('Child implementation error',tag,mon))
 wp=G/f'outputs/{tag}.trace.jsonl.witness.json'
 if wp.exists() and not spec.get('mutant'):
  w=read(wp);k=w['prefix'];w.update(status='SAT',seconds=0);small=spec|dict(ciphertext=prefix(spec['ciphertext'],k));wo=decode(w,small);verify(wo['key'],wo['plaintext'],small['ciphertext']);o['certified_prefix']=k;o['prefix_exact_reencryption']=True;o['prefix_witness']=pin(wp)
 if o['status']=='SAT':o['certified_prefix']=sum(map(len,spec['ciphertext']));o['prefix_exact_reencryption']=True
 seal=dict(input=pin(ip),raw_output=pin(op) if op.exists() else None,monitor=mon,utc=dt.datetime.now(dt.timezone.utc).isoformat(),sealed_before_grading=True)
 write(G/f'outputs/{tag}.seal.json',seal);write(G/f'outputs/{tag}.json',o)
 return o,seal,raw

def control_call(spec,tag):
 o,s,r=call(spec,120,tag)
 if o['status']=='CAPPED':o,s,r=call(spec,600,tag+'_rerun')
 return o,s,r

def compact(o):return {k:v for k,v in o.items() if k not in ('key','plaintext','key_rows','trace')}
