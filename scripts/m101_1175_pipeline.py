"""Procedurally separated puzzle source, exact calls, seals and grading."""
from m101_1175_decoder import *
from m101_1175_source import construct

def crib_for(rung,answer):
 if rung=='R':return None
 pt=answer['plaintext'];ct=answer['ciphertext'];out=[[None]*len(row) for row in pt]
 for b,row in enumerate(out):
  for t in range(min(24,len(row))):
   if rung in ('C24','NH24') or rung=='C12' and t<12 or rung=='M24' and len({body[t] for body in ct})==1:row[t]=pt[b][t]
 return out

def plant(name,seed,book,tag,seconds=90):
 k=key_draw(name,seed);sig=naming_draw(seed);base=G/f'answers/base_{tag}.json';r=construct(name,book,phase_key(name,k),seed,seconds,str(base))
 if r['verdict']!='WITNESS':return dict(status='SOURCE_CAP',source=r)
 x=read(base);x.update(key=k,sigma=sig,ciphertext=physical(name,k,sig,x['plaintext']));ap=G/f'answers/{tag}.json';ip=G/f'inputs/{tag}.json';write(ap,x);write(ip,dict(name=name,ct=x['ciphertext']))
 # Exact procedural replay on the same book/held key; no seed redraw.
 rp=G/f'answers/replay_{tag}.json';rr=construct(name,book,phase_key(name,k),seed,seconds,str(rp));assert rr['verdict']=='WITNESS';y=read(rp)
 assert x['plaintext']==y['plaintext'] and x['windows']==y['windows'] and k==key_draw(name,seed) and sig==naming_draw(seed)
 return dict(status='PASS',name=name,seed=seed,book=book,answer=pin(ap),input=pin(ip),source=r,seed_replayed=True)

def grade(out,answer):
 if out['status']!='SAT':return dict(success=False,correct=None,status=out['status'])
 ct=answer['ciphertext'];pt=out['plaintext'];assert physical(answer['name'],out['key'],out['sigma'],pt)==ct
 assert physical(answer['name'],answer['key'],answer['sigma'],answer['plaintext'])==ct
 correct=sum(a==b for a,b in zip(sum(pt,[]),sum(answer['plaintext'],[])));diff=[i for i,(a,b) in enumerate(zip(sum(pt,[]),sum(answer['plaintext'],[]))) if a!=b]
 return dict(success=correct>=1007,correct=correct,total=1027,exact_plaintext=correct==1027,residual_differences=len(diff),residual_equivalence_certified=True,equivalence_proof='Both legal complete keys literally emit the identical nine-bodyciphertext. Thus every remaining named-text difference is inside this model ciphertext-equivalence class; if texts differ, this explicitly proves the class nontrivial.',exact_reencryption=True)

def call(spec,cap,tag):
 ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';write(ip,spec|dict(seconds=cap-5));m=child('scripts/m101_1175_decoder.py',[ip,op],cap,tag)
 # Seal before any grading/answer read by the controller.
 seal=dict(input=pin(ip),output=pin(op) if op.exists() else None,monitor=m,utc=dt.datetime.now(dt.timezone.utc).isoformat(),sealed_before_grading=True);write(R/f'SEAL_{tag}_1175.json',seal)
 o=read(op) if op.exists() and m['reason']=='EXIT' else dict(status='CAPPED',solved_horizon=0)
 return dict(status=o['status'],solved_horizon=o.get('solved_horizon',0),first_death_cell=o.get('first_death_cell'),first_death_bracket=o.get('first_death_bracket'),output=seal['output'],monitor=m,seconds=o.get('seconds'),exact_reencryption=o.get('exact_reencryption',False))

if __name__=='__main__':
 if sys.argv[1]=='plant':
  spec=read(sys.argv[2]);write(sys.argv[3],plant(**spec))
