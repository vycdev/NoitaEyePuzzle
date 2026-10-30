from census729 import *
import subprocess
checkpoint('post_census_fixture_rebuild_before');dest=G/'control_rebuild';dest.mkdir(exist_ok=False);(dest/'generated').mkdir();by={};tr=list(range(8192));matched=tr[:512]
for t in tr:
 for a in (ROLES if t<512 else ROLES[::2]):
  r=dict(id=a,trial=t,language='en' if t%2==0 else 'fi',book={'id':t%9},control=a.endswith('_NULL'),lag_counts=[0]*64,opportunities=[36]*64,doubles=0,passages=18,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,R=363,J=111,M=252,b=111,C6=33)
  early=7 if a=='PAIR_CAGE_NULL' or (a in ('K0','K0_NULL') and t%2) else 6;r['lag_counts'][0]=early;r['lag_counts'][4]=8;r['lag_counts'][8]=45-early-8;coherent(r);by[t,a]=r
with (dest/'generated/primitives.jsonl').open('w') as f:
 for r in by.values():f.write(json.dumps(r,sort_keys=True)+'\n')
z=report(by,tr,matched);assert z['transitions']['all']['PAIR_CAGE']['corner']['10']==512 and z['bootstrap']['all']['PAIR_CAGE']['corner']['percentile95']==[1,1] and z['bootstrap']['all']['K0']['corner']['percentile95']==[0,0]
(dest/'CENSUS.json').write_text(json.dumps(z,sort_keys=True,indent=2,allow_nan=False)+'\n');env=os.environ.copy();env['CENSUS729_REBUILD_ROOT']=str(dest);env['PYTHONDONTWRITEBYTECODE']='1'
for script in ('render729.py','rebuild729.py'):subprocess.run([sys.executable,str(D/script)],env=env,check=True)
save('POST_CENSUS_FIXTURE_REBUILD.json',dict(status='PASS',timing='post-census; does not satisfy pre-census ordering',matched_blocks=512,full_blocks=8192,identical_varying_effect=0,planted_shift=1,canonical_json_and_markdown_rebuilt=True));checkpoint('post_census_fixture_rebuild_after')
