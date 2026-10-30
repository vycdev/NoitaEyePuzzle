"""Real report/placement path on serialized 4096-block schema fixtures."""
import json,pathlib,time,copy
from depth673 import H
from report673 import write,placement
from reconstruct673 import rebuild,render,placement2
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';t=time.monotonic()
prep=[json.loads(x) for x in (G/'prep/rows.jsonl').open()];templates={(r['language'],r['book']['id'],r['id']):r for r in prep};jobs=json.loads((G/'main_proposed_jobs.json').read_text())
expected={'blocks':4096,'packets':8192,'corners_per_arm':256,'paired_corners':256,'identical':{'n_reference':256,'count':0,'p':.5},'shifted':{'n_reference':256,'count':16,'p':0},'exceptional_missing_target_count':16}
(D/'TABLE_EXPECTED.json').write_text(json.dumps(expected,sort_keys=True,indent=2)+'\n')
rows=[]
for ix,q in enumerate(jobs):
 r=copy.deepcopy(templates[q['language'],q['book'],q['id']]);r.update(trial=q['trial'],stage='schema',joint=ix//2<256,group_corner=ix//2<256)
 r['hits']={k:ix//2<256 for k in r['hits']}
 for f in H:r[f]=0
 rows.append(r)
p=G/'table4096.jsonl';p.write_text(''.join(json.dumps(r,sort_keys=True,allow_nan=False)+'\n' for r in rows));rows=[json.loads(x) for x in p.open()]
out=G/'table4096_report';out.mkdir(exist_ok=False);z=write(rows,out);idx=json.loads((out/'bootstrap_indices.json').read_text());z2=rebuild(rows,idx);assert z==z2 and render(z2)==(out/'TABLES.md').read_text()
assert all(z['scopes']['all'][a]['n']==4096 and z['scopes']['all'][a]['corners']==256 for a in ('R_8_0','K0'))
for x,want in [(0,'identical'),(1,'shifted'),(None,'exceptional_missing_target_count')]:
 target={f:x for f in H};a=placement(target,rows);b=placement2(target,rows);assert a==b
 for arm in ('R_8_0','K0'):
  v=a['all'][arm];assert v['n_reference']==256 and v['count']==(0 if x==0 else 16) and v['p']==(.5 if x==0 else 0)
(D/'TABLE_INSTRUMENT.json').write_text(json.dumps({'status':'PASS','expected':expected,'actual':'all expected exact','separate_json_markdown_and_depth':'PASS','scope':'duplicated schema fixtures, not independent physical plants','seconds':time.monotonic()-t},sort_keys=True,indent=2)+'\n');print('PASS table instrument',time.monotonic()-t,flush=True)
