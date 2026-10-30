import json,pathlib,copy,shutil
from scorer import edges,indexed,oracle,summary
from run import dump,read,report
P=pathlib.Path(__file__).parent/'generated'/'controls'; raw=read(P/'instruments.json')
def validate(rows,expected_ids,physical=True):
 assert len(rows)==len(expected_ids) and {r['id'] for r in rows}==set(expected_ids)
 for r in rows:
  E=edges(r['S'],r['H'],physical and r['id']!=387000099); a=indexed(r['S'],E);assert a==oracle(r['S'],E);assert summary(a)==r['expected']
def reject(rows,ids):
 try:validate(rows,ids)
 except (AssertionError,ValueError,KeyError):return
 raise AssertionError('corruption accepted')
ids=[r['id'] for r in raw];validate(raw,ids)
reject(raw[:-1],ids);reject(raw+[raw[0]],ids)
for change in ('support','map','offset','interval','certificate'):
 rows=copy.deepcopy(raw);r=rows[0]
 if change=='support':r['expected']['support']+=1
 if change=='map':r['H'][0]['arrows'][0][1]=1
 if change=='offset':r['H'][0]['offset']=500
 if change=='interval':r['H'][0]['end']=181
 if change=='certificate':r['H'][0].update(other_start=9,other_end=180,length=180)
 dump(P/'corrupt_rehashed.json',rows);reject(read(P/'corrupt_rehashed.json'),ids)
# Reconstruct all four instruments through serialized input, independent scoring and report.
for dirname in ('route','route_rebuild'):
 out=P/dirname;shutil.rmtree(out,ignore_errors=True);out.mkdir();dump(out/'input.json',raw); inp=read(out/'input.json');validate(inp,ids)
 scores=[]
 for r in inp:
  E=edges(r['S'],r['H'],r['id']!=387000099);T=indexed(r['S'],E);scores.append({'identity':[r['id'],'instrument','test',False],**summary(T)})
 dump(out/'scores.json',scores)
 for status in ('FINITE_AGREEMENT','DISCREPANCY','INCOMPLETE'):
  report(out,status); (out/(status+'.md')).write_bytes((out/'REPORT.md').read_bytes())
for name in ('input.json','scores.json','tables.json','FINITE_AGREEMENT.md','DISCREPANCY.md','INCOMPLETE.md'):
 assert (P/'route'/name).read_bytes()==(P/'route_rebuild'/name).read_bytes()
batch=[]
for k in range(384):
 r=copy.deepcopy(raw[k%4]);r['id']=387001000+k;batch.append(r)
# Preserve which abstract records are deliberately nonphysical during batch verification.
for k,r in enumerate(batch):
 E=edges(r['S'],r['H'],k%4!=3);assert indexed(r['S'],E)==oracle(r['S'],E);assert summary(indexed(r['S'],E))==r['expected']
dump(P/'batch.json',batch);assert len(read(P/'batch.json'))==384
dump(P/'route_receipt.json',{'instruments':len(raw),'batch_records':len(batch),'rejections':['missing','duplicate','rehashed support','map','offset','interval','certificate'],'branches':['FINITE_AGREEMENT','DISCREPANCY','INCOMPLETE'],'rebuild':'byte identical'})
print('route controls passed')
