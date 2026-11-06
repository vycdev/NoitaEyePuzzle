"""Post-freeze synthetic audit: eight uniform geometries plus four edge cases.

Does not alter frozen tiers, Eye conclusions, or gate eligibility.
"""
from df1107_family import *
def prepare():
 members=allmembers();ids=random.Random(1107500000).sample(range(len(members)),4)
 write(R/'SUPPLEMENTAL_CONTROL_FREEZE1107.json',dict(status='FROZEN_POST_EYE_SYNTHETIC_AUDIT',reason='The original8controls contained4fixedextremes and4uniformgeometries. Add4uniformgeometries to obtain8uniformdraws plus4fixedextremes; separatelyexercise hiddenrandomlettermapsonthese4members. No Eye conditioning or retroactive pre-Eye admission claim.',uniform_geometry_seed=1107500000,member_ids=ids,members=[members[i]for i in ids],source_key_seeds=[1107500100+i for i in range(4)],map_seeds=[1107501000+i for i in range(4)],map_source_seeds=[1107501100+i for i in range(4)],implementation=pin(ROOT/'scripts/df1107_supplement.py'),frozen_checker_unchanged=True))
 checkpoint('freeze supplementary uniform-member and random-map controls')
def main():
 clock('supplementary_synthetic_audit_before');native=Native();init_null();freeze=read(R/'SUPPLEMENTAL_CONTROL_FREEZE1107.json');assert sha(ROOT/freeze['implementation']['path'])==freeze['implementation']['sha256']
 node=next(n for n in ast.parse((ROOT/'scripts/df1107_family.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='synthetic')
 src=ast.unparse(node).replace('def synthetic(model, seed):','def map_synthetic(model, seed, h):').replace('a % 2 != parity','h[a] != parity').replace('if a % 2:','if h[a]:').replace('physical_encrypt(model, texts, deck)','physical_encrypt(model, texts, deck, h)')
 ns=dict(globals());exec(compile(src,'own_synthetic_source_map_extension1107','exec'),ns);map_synthetic=ns['map_synthetic'];rows=[];nullrows=[]
 for i,(m,s,k)in enumerate(freeze['members']):
  model=member(m,s,k,'P');x=synthetic(model,freeze['source_key_seeds'][i]);p=G/f'supp_uniform{i}.json';write(p,x);rr=[]
  for arm in['P','U']:
   mm=member(m,s,k,arm);a=native.check(mm,x['ciphertext'],1);b=native.check(mm,x['ciphertext'],2);z=Domains(mm,x['ciphertext']).solve();assert a['tier']==b['tier']==0 and z['status']=='OPEN'
   rr.append(dict(arm=arm,tierA=a['tier'],tierB=b['tier'],independent=z['status']))
  rows.append(dict(kind='uniform_public_parity',input=pin(p),checks=rr))
  rng=random.Random(freeze['map_seeds'][i]);attempt=0
  while True:
   h=[rng.randrange(2)for _ in range(27)]
   if min(h.count(0),h.count(1))>=5:break
   attempt+=1
  mm=member(m,s,k,'U');y=map_synthetic(mm,freeze['map_source_seeds'][i],h);y['action_map']=h;y['map_seed']=freeze['map_seeds'][i];y['map_draw_rejections']=attempt;p=G/f'supp_map{i}.json';write(p,y)
  assert physical_encrypt(mm,y['plaintext'],y['naming'],h)==y['ciphertext'];a=native.check(mm,y['ciphertext'],1);b=native.check(mm,y['ciphertext'],2);z=Domains(mm,y['ciphertext']).solve();assert a['tier']==b['tier']==0 and z['status']=='OPEN'
  rows.append(dict(kind='uniform_geometry_hidden_random_map',input=pin(p),checks=[dict(arm='U',tierA=a['tier'],tierB=b['tier'],independent=z['status'])]))
  # Replay the source/key/map inputs independently of checker outcomes.
  assert x==synthetic(model,freeze['source_key_seeds'][i]);again=map_synthetic(mm,freeze['map_source_seeds'][i],h);assert all(y[k]==v for k,v in again.items())
 write(R/'SUPPLEMENTAL_CONTROLS1107.json',dict(status='PASS',post_Eye=True,no_Eye_input_read=True,uniform_geometries_total=8,fixed_extreme_geometries=4,random_map_cases=4,records=rows,extra_plant_characters=8*1027,source_seed_replay=True,independent_physical_reencryption=True,scientific_conclusion_unchanged=True))
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and '/cache/'not in str(p)and '/tmp/'not in str(p)];manifest=read(R/'GENERATED_MANIFEST1107.json');manifest.update(files=files,total_bytes=sum(f['bytes']for f in files));write(R/'GENERATED_MANIFEST1107.json',manifest)
 clock('supplementary_synthetic_audit_complete',cases=len(rows));checkpoint('supplementary uniform-member and hidden-map controls pass')
if __name__=='__main__':prepare()if '--prepare'in sys.argv else main()
