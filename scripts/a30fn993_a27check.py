"""Additional A27 compiled-build compatibility without historical writes."""
from a30fn993_common import *
from a30fn993_models import *
from a30fn993_search import call,hits

def main():
 clock('stage1_A27_build_compatibility_before');rows=[]
 ns=globals().copy();exec((ROOT/'scripts/fpm991_models.py').read_text().replace('from fpm991_common import *',''),ns)
 for j,model in enumerate(ORDER):
  spec=next(s for s in catalog(27)if s['id']==model);rec=dict(model=model)
  if model!='CL':
   p=G/'tables'/(model+'_A27.actions');rec['table']=write_table(model,p,27)
   old=bytearray()
   for w in itertools.product(*spec['domains']):
    for a in range(27):old.extend(ns['pull'](model,w,a))
   assert bytes(old)==p.read_bytes();rec['all_A27_adapter_table_bytes_equal']=True
  rng=random.Random(993030000+j);calls=[]
  for i in range(2):
   w=[rng.choice(d)for d in spec['domains']];q=list(range(83));rng.shuffle(q);pt=[[rng.randrange(27)for _ in range(n)]for n in L]
   ct=encode(model,w,q,pt,27)
   s=call(f'control_A27_build_{model}_{i}',model,ct,pt,cap=30,A=27,domains=[[v]for v in w],fixedq=q)
   hh=hits(s['name']);assert s['exhaustive']and any(h['w']==w and h['q']==q and h['text']==pt for h in hh)
   calls.append(dict(name=s['name'],ciphertext_bytes_sha256=hashlib.sha256(canon(ct).encode()).hexdigest(),plaintext_exact=True))
  rec.update(status='PASS',compiled_calls=calls);rows.append(rec)
 write(R/'A27_BUILD_CONTROLS993.json',dict(rows=rows,source='Original991adapter definition, currentA27parameterizedbuild; no originalwrites'))
 clock('stage1_A27_build_compatibility_checkpoint')
if __name__=='__main__':main()
