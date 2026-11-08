"""Regenerate fresh synthetic packets after seals; never reads Eye data."""
from pfx1209_models import *
from pfx1209_sources import source_packet
from pfx1209_parent import parent_null
def main():
 import argparse
 ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);args=ap.parse_args();out=args.out.resolve();assert out.is_relative_to(G.resolve())and not out.exists();out.mkdir(parents=True);rows=[]
 assert(R/'PILOT_OUTPUT_SEAL1209.json').exists()
 pf=read(R/'PILOT_FREEZE1209.json')
 plans=[dict(model=c,language=l,book=pf['books'][l],seed=s,tag=f'pilot_{c["name"]}_{l}',null_seed=None)for c in pf['models']for l,s in zip(('EN','FI'),pf['seeds'][c['name']])]
 for name in ('PFXWORD7','PFXCOUNT7'):
  gp=R/f'GATE_FREEZE1209_{name}.json'
  if not gp.exists():continue
  assert(R/f'GATE_OUTPUT_SEAL_{name}.json').exists();f=read(gp)
  plans += [dict(model=f['model'],language=l,book=b,seed=s,tag=f'gate_{name}_{i}',null_seed=ns)for i,(l,b,s,ns)in enumerate(zip(f['languages'],f['books'],f['seeds'],f['null_seeds']))]
 for p in plans:
  cfg=p['model'];pt,prov=source_packet(p['language'],p['seed'],book=p['book']);key,sigma=draw(p['seed']+9000000,cfg);ct=encode(cfg,key,sigma,pt);assert replay(cfg,key,sigma,pt)==ct
  a=dict(plaintext=pt,key=key,sigma=sigma,ciphertext=ct,language=p['language'],book=p['book'],source_seed=p['seed'],key_seed=p['seed']+9000000,provenance=prov);dest=out/(p['tag']+'_answer.json');write(dest,a);original=G/f'answers/{p["tag"]}.json';assert pin(dest)['sha256']==pin(original)['sha256'];spec=dict(config=cfg,ct=ct);ip=out/(p['tag']+'_export.json');write(ip,spec);original_ip=G/f'inputs/{p["tag"]}_export.json';assert pin(ip)['sha256']==pin(original_ip)['sha256'];row=dict(tag=p['tag'],answer_sha256=pin(dest)['sha256'],input_sha256=pin(ip)['sha256'],cells=sum(map(len,ct)),physical_replay=True)
  if p['null_seed']is not None:
   null=parent_null(ct,p['null_seed']);np=out/(p['tag']+'_parent.json');write(np,null);assert pin(np)['sha256']==pin(G/f'inputs/{p["tag"]}_parent.json')['sha256'];row['parent_seed_replayed']=True
  rows.append(row)
 dump('REGENERATION1209',dict(utc=utc(),rows=rows,all_match=True,Eye_bytes_read=False,output=str(out.relative_to(ROOT))));print(json.dumps(dict(regenerated=len(rows),cells=sum(x['cells']for x in rows),all_match=True)))
if __name__=='__main__':main()
