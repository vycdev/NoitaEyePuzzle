import json,pathlib,sys,time
import numpy as np
from instrument694 import terms,oracle,match,counts,OPEN
from report694 import report
from rebuild694 import reconstruct,compare
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'/'consumer_controls';G.mkdir(parents=True,exist_ok=True)
base=np.zeros((9,83),dtype=int)
for i in range(9):
 for j in range((74,78,93,96,127,118,98,99,93)[i]):base[i,(j*7+i*11)%83]+=1
local=base.copy();local[0,0]+=1;local[0,7]-=1
aligned=base.copy();aligned[1]=np.roll(aligned[1],17)
values=[terms(c) for c in (base,local,aligned)]
assert all(match(v,oracle(c)) for v,c in zip(values,(base,local,aligned)))
rows=[{'trial':i,'arm':a,'corner':i%7==0 if a=='R' else i%11==0,'language':'en' if i%2==0 else 'fi','book':i%9,'value':values[(i+(a=='K'))%3], 'counts':(base,local,aligned)[(i+(a=='K'))%3].tolist()} for i in range(4096) for a in ('R','K')]
t=time.monotonic();out=report(rows,G/'baseline',2000);assert out['all/all']['arms']['R']['n']==4096;assert (G/'baseline'/'tables.md').exists();assert json.loads((G/'baseline'/'summary.json').read_text())==out
independent=reconstruct(rows,G/'baseline_rebuild',2000);compare(out,independent);assert (G/'baseline_rebuild'/'tables.md').exists(); assert (G/'baseline_rebuild'/'details.md').read_bytes()==(G/'baseline'/'details.md').read_bytes()
# A serialized independent rational reference for all vector coordinates.
expect=oracle(base); ordinary=terms(base);assert match(expect,ordinary)
observed={}
for m in ('zeros','cross','denominator'):
 fixture=np.eye(9,83,dtype=int)*3 if m=='zeros' else base; expect=oracle(fixture);bad=terms(fixture,m);rr=[dict(r,value=bad) for r in rows[:2]];res=report(rr,G/m,10);got=res['all/all']['arms']['R']; ok=(not match(bad,expect) and (got['b']!=expect['b'] or not np.allclose(got['self'],expect['self']) or not np.allclose(got['pairs'],expect['pairs'])));observed[m]=bool(ok)
assert all(observed.values())
small=rows[:12];ref=report(small,G/'small',20);bad=report(small,G/'median',20,mutation='median')
independent_mean=sum(oracle(r['counts'])['b'] for r in small if r['arm']=='R')/6
bad_b=bad['all/all']['arms']['R']['b']; good_b=ref['all/all']['arms']['R']['b']
assert abs(good_b-independent_mean)<1e-9
observed['median']=abs(bad_b-independent_mean)>1e-9 and abs(bad_b-(sum(bad['all/all']['arms']['R']['self'])+sum(bad['all/all']['arms']['R']['pairs'])))<1e-9
bodies=[[0]*o+[i%83 for i in range(20)] for o in OPEN];bodies[0][23]=70
valid=oracle(counts(bodies));bad=terms(counts(bodies,'opening')); rr=[dict(rows[i],value=bad) for i in range(2)];v=report(rr,G/'opening',10);observed['opening']=not match(valid,bad) and abs(v['all/all']['arms']['R']['b']-valid['b'])>1e-10
for name,broken in [('missing',rows[:1]),('duplicate',rows[:2]+[rows[0]]),('role',rows[:2]+[dict(rows[0],arm='X')])]:
 try:report(broken,G/name,2);observed[name]=False
 except ValueError:observed[name]=True
assert all(observed.values());
# Opening-only edits and complete vector covariance are tested before pilot.
bodies=[[(i*7+j)%83 for j in range(o+16)] for i,o in enumerate(OPEN)]; changed=[x[:] for x in bodies]
for i,o in enumerate(OPEN):
 for j in range(o):changed[i][j]=(changed[i][j]+31)%83
assert np.array_equal(counts(bodies),counts(changed)); c=counts(bodies); v=terms(c); permutation=[8,6,4,2,0,1,3,5,7];w=terms(c[permutation]);assert abs(v['b']-w['b'])<1e-10 and np.allclose(np.array(v['self'])[permutation],w['self']) and np.allclose(np.array(v['alloc'])[permutation],w['alloc']); rev=terms(c[:,::-1]);assert np.allclose(np.array(v['labels'])[::-1],rev['labels']) and np.allclose(v['pairs'],rev['pairs']);assert match(v,oracle(c))
(D/'CONSUMER_CONTROLS.json').write_text(json.dumps({'status':'PASS','mutants':observed,'full_shape_4096_blocks':True,'bootstrap_resamples':2000,'opening_only_and_permutation_covariance':'PASS','full_detailed_markdown_rebuilt_byte_equal':'PASS','seconds':time.monotonic()-t},indent=2)+'\n')
