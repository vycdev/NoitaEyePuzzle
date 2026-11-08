"""Regenerate owned synthetic inputs and native requests without a new search.

Run with the original generated inputs present. Reconstructed files go into
generated/mg1189/regenerated; original scientific artifacts are never replaced.
Native solver outputs and resource/timing logs are historical measurements.
"""
from mg1189_run import *
from mg1189_driver import vec,rows

def main():
 out=G/'regenerated';out.mkdir(exist_ok=True);checked=[]
 for ap in sorted((G/'answers').glob('*.json')):
  a=read(ap);cfg=a['config'];key,sig=draw(a['seed'],cfg)
  # Exposed r4/r5 pilots deliberately reuse1186plaintext, not1189corpora.
  if'provenance'in a:
   pt,prov=source_packet(a['language'],a['seed']);b=dict(config=cfg,key=key,sigma=sig,plaintext=pt,ciphertext=encode(cfg,key,sig,pt),provenance=prov,seed=a['seed'],language=a['language'])
  else:
   pt=a['plaintext'];b=dict(config=cfg,key=key,sigma=sig,plaintext=pt,ciphertext=encode(cfg,key,sig,pt),seed=a['seed'])
  assert b==a;dst=out/'answers'/ap.name;write(dst,b);assert pin(dst)['sha256']==pin(ap)['sha256'];checked.append(dict(original=pin(ap),reconstructed=pin(dst)))
 native=[]
 for ip in sorted((G/'inputs').glob('*.json')):
  x=read(ip)
  if not isinstance(x,dict)or'config'not in x or'ct'not in x:continue
  cfg=x['config'];key=x.get('supplied');tau=x.get('tau');fd=2 if x.get('first_death_mode')=='DIRECT'else int(x.get('first_death',False))
  text=f"{x['seconds']} {fd} {cfg['r']}\n"+''.join(vec(cfg[k])for k in ('periods','ranks','multipliers','powers','shifts'))+''.join(vec(v)for v in cfg['body_offsets'])+rows(x['ct'])+rows(x.get('crib',[]))+vec(x.get('sigma',[]))+str(int(key is not None))+'\n'
  if key:text+=' '.join(map(str,[key['period'],key['rank'],key['multiplier'],key['power'],key['shift'],*key['offsets']]))+'\n'
  text+=str(int(tau is not None))+'\n'
  if tau is not None:text+=' '.join(map(str,tau))+'\n'
  src=G/'tmp'/('solver_'+ip.stem+'.txt');dst=out/'native'/src.name;dst.parent.mkdir(exist_ok=True);dst.write_text(text)
  assert pin(dst)['sha256']==pin(src)['sha256'];native.append(dict(input=pin(ip),native=pin(dst)))
 receipt=dict(status='PASS',synthetic_answers=checked,native_requests=native,searches_run=0,originals_preserved=True,native_search_recipe='generated/mg1189/mg1189_solver generated/mg1189/regenerated/native/solver_TAG.txt generated/mg1189/regenerated/TAG.output.json',note='A native replay uses the frozen per-request cap. Output from a capped search and timing/resource logs can vary with machine load; input bytes, legal-key replay and sealed historical hashes are independently checkable.')
 write(R/'INPUT_REGENERATION1189.json',receipt);print(json.dumps(dict(status='PASS',answers=len(checked),native_requests=len(native),searches_run=0)),flush=True)

if __name__=='__main__':main()
