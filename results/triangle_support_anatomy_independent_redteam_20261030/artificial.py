import copy,json,pathlib,tempfile
from serialization import make,validate,validate_batch,digest
from anatomy import detect
# A bijective renamed stream with repeated labels and no common opening.
a=[i%27 for i in range(30)];S=[a,[(x+30)%83 for x in a],[(x+55)%83 for x in a]]
base=make('0',S);assert base['body']['passages'] and base['body']['geometry']['triangles']
records=[]
for i in range(64):
 r=copy.deepcopy(base);r['body']['identity']=str(i);r['sha256']=digest(r['body']);records.append(r)
# Full serialization and an empty-directory rebuild of the artificial batch.
with tempfile.TemporaryDirectory(dir=pathlib.Path(__file__).parent/'generated') as d:
 p=pathlib.Path(d)/'batch.json';p.write_text(json.dumps(records,sort_keys=True));loaded=json.loads(p.read_text());validate_batch(loaded,[str(i) for i in range(64)])
 assert loaded==records
faults={}
for fault in ['identity','support','arrows']:
 r=copy.deepcopy(base)
 if fault=='identity':r['body']['identity']='wrong'
 if fault=='support':r['body']['geometry']['max_support']+=1
 if fault=='arrows':r['body']['passages'][0]['arrows'][0][1]+=1
 r['sha256']=digest(r['body'])
 try:validate(r,'0')
 except AssertionError:faults[fault]=True
 else:raise AssertionError(fault)
for mode in ['missing','duplicate']:
 x=copy.deepcopy(records)
 if mode=='missing':x.pop()
 else:x[-1]=x[0]
 try:validate_batch(x,[str(i) for i in range(64)])
 except AssertionError:faults[mode]=True
 else:raise AssertionError(mode)
print(json.dumps(dict(records=64,empty_directory_rebuild=True,rehashed_faults=faults)))
