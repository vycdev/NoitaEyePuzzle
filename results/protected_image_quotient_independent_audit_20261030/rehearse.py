import copy, json, hashlib, tempfile
from pathlib import Path
from fractions import Fraction as F
import audit
R=audit.ROOT
# Fixed literal graphs, distinct from the census; all consumer comparisons are identity-keyed.
h=lambda i,j,a,b,n:dict(i=i,j=j,start=a,other_start=b,length=n)
specs=[dict(name='literal3',N=3,S=[[1,0,1,2]]*3,OPEN=[-1]*3,H=[h(0,1,0,0,1)]),dict(name='literal4',N=4,S=[[0,1,0,1],[0,2,0,2],[2,1,2,1]],OPEN=[-1]*3,H=[h(0,2,2,1,1),h(0,1,0,3,1)]),dict(name='empty',N=4,S=[[1,0,1,2]]*2,OPEN=[-1]*2,H=[]),dict(name='zero',N=3,S=[[1,0,1]]*3,OPEN=[-1]*3,H=[h(0,1,0,0,1)])]
def verify(s,record):
 expected=audit.run(s)
 if record!=expected: raise ValueError('semantic mismatch: '+s['name'])
def compare(specs, records):
 byid={x['name']:x for x in records}
 if len(byid)!=len(records) or set(byid)!={s['name'] for s in specs}: raise ValueError('identity mismatch')
 for s in specs: verify(s,byid[s['name']])
def numerical(records):
 return '\n'.join(f"{r['name']} feasible={len(r['states'])} components={r['components']} h0_tv={r['horizons']['0']['tv_component']}" for r in sorted(records,key=lambda x:x['name']))+'\n'
def check_report(records,text):
 if numerical(records)!=text: raise ValueError('numerical prose mismatch')
def consume_tv(row): return F(row['horizons']['0']['tv_component'])
audit.stamp('rehearsal_start')
records=[audit.run(s) for s in specs]; compare(specs,records)
assert consume_tv(records[0])==F(5,6) # full component of six permutations
assert records[1]['components']==[1,1] and records[2]['U']==[]
assert any(any(c==0 for d,c in row[1]) for row in records[3]['completion'])
# rehashing merely authenticates corrupted bytes; semantic oracle must still reject each.
faults={}
for name in ('transition','state_lift','original_H','saved_H','annotation_dedup','success_normalization','cap_order','one_tick'):
 bad=copy.deepcopy(records); s=copy.deepcopy(specs)
 if name=='transition': bad[0]['horizons']['1']['q'][0][1]='7/9'
 if name=='state_lift': bad[0]['fibers'][0][1]+=1
 if name=='original_H': s[0]['H']=[]
 if name=='saved_H': s[0]['H']=[h(0,1,1,1,1)]
 if name=='annotation_dedup': bad[0]['stationary']['1']['annotation'].pop()
 if name=='success_normalization': bad[0]['stationary']['1']['success']='1'
 if name=='cap_order': bad[0]['horizons']['0']['caps']['1']['success']='0'
 if name=='one_tick': s[0]['OPEN']=[0,-1,-1]
 digest=hashlib.sha256(json.dumps(bad,sort_keys=True).encode()).hexdigest()
 try: compare(s,bad); raise AssertionError(name+' survived')
 except ValueError: faults[name]={'rehashed_sha256':digest,'rejected':True}
try: check_report(records,numerical(records).replace('feasible=6','feasible=7',1)); raise AssertionError('report survived')
except ValueError: faults['numerical_prose']={'rejected':True}
with tempfile.TemporaryDirectory(dir=R/'generated') as d:
 p=Path(d)/'records.json'; audit.jsonwrite(p,records); rebuilt=[audit.run(s) for s in specs]
 assert json.loads(p.read_text())==rebuilt; compare(specs,json.loads(p.read_text()))
check_report(records,numerical(records))
audit.jsonwrite(R/'REHEARSAL.json',{'fixtures':[s['name'] for s in specs],'faults':faults,'empty_reconstruction':True,'h0_component_tv':str(consume_tv(records[0])),'report':numerical(records),'scope':'Independent identity-keyed consumer; producer EXACT schema unavailable before own seal and not rehearsed.'})
audit.stamp('rehearsal_end')
