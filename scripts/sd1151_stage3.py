"""Frozen-order exact source decisions; no Eye packet or target key fitting."""
from sd1151_backtrack import *
from sd1151_free import subkey,free_random,free_local
from sd1151_reference import verify

def receipt(path,grammar):
 z=read(path);verify(z);assert validate_source(z['name'],z['plaintext'],grammar,[book_pool()[0]] if grammar=='G_NAT' else [])
 return dict(verdict='WITNESS',grammar=grammar,artifact=pin(path),metrics=z['metrics'],proof='Literal encoder, exact full1149contract and grammar validated; NAT witness also certifies FREE existence.')
def natural(name,index):
 path=G/f'witnesses/{name}_G_NAT.json'
 if path.exists():return receipt(path,'G_NAT')
 if name=='T_POLY':
  z=read(G/'witnesses/T_LINEAR_G_NAT.json');z['name']=name;z['key']['coefficients']=[1,0,0];verify(z);write(path,z);return receipt(path,'G_NAT')
 tick=time.monotonic();attempts=[];frontcap=40
 for case in range(8):
  left=frontcap-(time.monotonic()-tick)
  if left<=0:break
  key=subkey(name) if case==0 else None
  if key is None:key=draw(name,1151070000+100*index+case)
  z,r=construct(name,key,[book_pool()[0]],seconds=min(15,left),seed=1151070000+100*index+case,leaf_limit=4);attempts.append(r)
  if z:verify(z);write(path,z);ans=receipt(path,'G_NAT');ans['front_attempts']=attempts;return ans
 # This is the unstrengthened exact joint-key CP query, not a greedy rejection.
 ans=solve(name,'G_NAT',seconds=20,book_ids=[book_pool()[0]],guide=False);ans['front_attempts']=attempts;return ans

def free(name,nat):
 if nat['verdict']=='WITNESS':
  r=dict(nat);r['grammar']='G_FREE';r['proof']='G_NAT is a subset of G_FREE; the exact same physical witness certifies existence.';return r
 path=G/f'witnesses/{name}_G_FREE.json'
 if path.exists():return receipt(path,'G_FREE')
 tick=time.monotonic();front=None
 if name in ('H_CYCLE','H_IID','B_ADDRESS','N_WORD','N_BIGRAM'):front=free_random(name,seconds=10)
 elif subkey(name) is not None:front=free_local(name,seconds=10)
 if front and front['verdict']=='WITNESS':return front
 left=max(.1,30-(time.monotonic()-tick));ans=solve(name,'G_FREE',seconds=left,guide=False)
 if front:ans['front']=front
 return ans

def main():
 (G/'stage3.pid').write_text(str(os.getpid()));clock('stage3_before');training();names=read(R/'SOURCESAT_SPEC1151.json')['scope_order'];rows=read(R/'SOURCESAT1151.json')['rows'] if (R/'SOURCESAT1151.json').exists() else []
 for index,name in enumerate(names):
  if any(r['id']==name for r in rows):continue
  clock('stage3_design_before',id=name,index=index);nat=natural(name,index);ff=free(name,nat);rows.append(dict(id=name,G_FREE=ff,G_NAT=nat));write(R/'SOURCESAT1151.json',dict(status='IN_PROGRESS',rows=rows,scope_order=names,Eye_imports=0));print('SRCDEC',name,ff['verdict'],nat['verdict'],flush=True)
 write(R/'SOURCESAT1151.json',dict(status='COMPLETE',rows=rows,scope_order=names,Eye_imports=0,cap_rule='Every cap is UNKNOWN, never rejection. Exact UNSAT is grammar-specific. Prototype and sufficient-subkey failures earn zero exclusion credit.'))
 clock('stage3_sources_complete',natural_witnesses=sum(r['G_NAT']['verdict']=='WITNESS' for r in rows))
if __name__=='__main__':main()
