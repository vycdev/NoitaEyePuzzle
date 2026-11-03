from cwg956_campaign import *
from cwg956_basesearch import solve as bs,compare as bc
from cwg956_oldgxsearch import solve as xs,compare as xc
OLDIDS=['G1','G2','GXV','GXW','GXR','GXH']
def main():
 clock('inequivalence_before');t=time.monotonic();subprocess.run(['clang++','-std=c++17','-O2','-dynamiclib','scripts/cwg956_oldgxnative.cpp','-o',str(G/'oldgx956.dylib')],check=True);charge('oldgx_native_build',time.monotonic()-t)
 new=[r['model']for r in read(R/'PILOT_RESULTS.json')['rows']if r['label']=='PILOT_RECOVERS'];targets=OLDIDS+new;rows=[]
 for ai,a in enumerate(targets):
  for b in targets[ai+1:]:
   if a in OLDIDS and b in OLDIDS:continue
   witnesses=[]
   for src,target in [(b,a),(a,b)]:
    if src not in new:continue
    for i in range(4):
     name=f'INEQ_{src}_{i}_TO_{target}';inp=dict(model=target,ciphertext=read(G/'inputs'/f'HARD_{src}_{i}.json')['ciphertext']);ss,cc=(bs,bc)if target in['G1','G2']else(xs,xc)if target in OLDIDS else(solve,compare);out=ss(inp);write(G/'inputs'/f'{name}.json',inp);write(G/'outputs'/f'{name}.json',out);audit=cc(inp,out);ans=read(G/'answers'/f'HARD_{src}_{i}.json');assert encode(src,ans['key'],ans['source']['plaintext'])==inp['ciphertext'];witnesses.append(dict(label=name,source=src,target=target,case=i,source_key=ans['key'],ciphertext_sha256=digest(inp['ciphertext']),target_legal=out['legal'],audit=audit))
     if out['legal']==0:break
    if any(w['target_legal']==0 for w in witnesses):break
   ok=any(w['target_legal']==0 for w in witnesses);rows.append(dict(models=[a,b],label='PROVABLY_INEQUIVALENT'if ok else'NOT_PROVED',witnesses=witnesses));write(R/'INEQUIVALENCE.json',dict(rows=rows));clock('pair_checkpoint',models=[a,b],proved=ok)
 eligible=[m for m in new if all(r['label']=='PROVABLY_INEQUIVALENT'for r in rows if m in r['models'])];write(R/'INEQUIVALENCE.json',dict(rows=rows,eligible=eligible,old_models=OLDIDS,scope='Concrete full-size legal synthetic ciphertext has zero preimages over other entire finite key domain. Not a universal family distinction.'))
if __name__=='__main__':account('inequivalence',main)
