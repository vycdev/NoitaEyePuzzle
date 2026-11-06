"""Strict-null audit paired to the additional synthetic controls only."""
from df1107_family import *
def main():
 clock('supplementary_null_audit_before');native=Native();init_null();results=[]
 write(R/'SUPPLEMENTAL_NULL_PROTOCOL1107.json',dict(parent_paths=[f'generated/df1107/supp_uniform{i}.json'for i in range(4)]+[f'generated/df1107/supp_map{i}.json'for i in range(4)],null_seeds=[1107502100+i for i in range(4)]+[1107503100+i for i in range(4)],law=pin(ROOT/'scripts/m86_1084_nulls.py'),before_any_new_null_draw=True,no_Eye_reads=True,post_Eye_synthetic_only=True))
 for kind,seedbase in [('uniform',1107502100),('map',1107503100)]:
  for i in range(4):
   x=read(G/f'supp_{kind}{i}.json');child,cert=strict_null(x['ciphertext'],seedbase+i);p=G/f'supp_{kind}{i}_null.json';write(p,dict(ciphertext=child,certificate=cert));checks=[]
   for arm in(['P','U']if kind=='uniform'else['U']):
    model=dict(x['model'],arm=arm);a=native.check(model,child,1);b=native.check(model,child,2);z=Domains(model,child).solve();assert (b['tier']!=0)==(z['status']=='EMPTY');checks.append(dict(arm=arm,tierA=a['tier'],tierB=b['tier'],independent=z['status']))
   # Strict law is verified internally, then the complete rejection history replays.
   again,replayed=strict_null(x['ciphertext'],seedbase+i);assert again==child and json.dumps(replayed,sort_keys=True)==json.dumps(cert,sort_keys=True)
   results.append(dict(kind=kind,seed=seedbase+i,changes=cert['changes'],input=pin(p),checks=checks,seed_replay=True))
 write(R/'SUPPLEMENTAL_NULLS1107.json',dict(status='PASS',records=results,plant_deaths=0,nulls=8,uniform_P_null_deaths=sum(c['tierB']!=0 for r in results if r['kind']=='uniform'for c in r['checks']if c['arm']=='P'),uniform_U_null_deaths=sum(c['tierB']!=0 for r in results if r['kind']=='uniform'for c in r['checks']if c['arm']=='U'),hidden_map_U_null_deaths=sum(c['tierB']!=0 for r in results if r['kind']=='map'for c in r['checks']),no_Eye_input_read=True))
 manifest=read(R/'GENERATED_MANIFEST1107.json');files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and '/cache/'not in str(p)and '/tmp/'not in str(p)];manifest.update(files=files,total_bytes=sum(f['bytes']for f in files));write(R/'GENERATED_MANIFEST1107.json',manifest)
 clock('supplementary_null_audit_complete',nulls=len(results));checkpoint('supplementary strict nulls and seed replay')
if __name__=='__main__':main()
