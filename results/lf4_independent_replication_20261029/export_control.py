"""Disk roundtrip and semantic corruption control for return measurements."""
import json,hashlib, pathlib
from counts import check
O=pathlib.Path(__file__).resolve().parent

def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def pack(i,S):
 row={'id':i,'S':S,'measurement':check(S)}
 # JSON object keys are strings on disk.
 row=json.loads(json.dumps(row))
 return {'row':row,'sha256':hashlib.sha256(canonical(row)).hexdigest()}
def validate(records, ids):
 seen=set()
 for r in records:
  row=r['row']; i=row['id']
  if i in seen:raise ValueError('duplicate row')
  seen.add(i)
  if hashlib.sha256(canonical(row)).hexdigest()!=r['sha256']:raise ValueError('hash')
  if json.loads(json.dumps(check(row['S'])))!=row['measurement']:raise ValueError('semantic corruption')
 if seen!=set(ids):raise ValueError('missing or unexpected row')
 return {'rows':len(seen),'sum_S2':sum(r['row']['measurement']['S2'] for r in records)}
def test():
 p=O/'generated/tmp/export_fixtures.json';S=[[0]*49,[0]*24+[1]*4+[0]*4+[1]*4+[0]*13]
 x=[pack(305000000,S),pack(305000001,[[0,0,1],[0,1,0]])]
 p.write_bytes(canonical(x));loaded=json.loads(p.read_bytes());assert validate(loaded,[305000000,305000001])['sum_S2']>0
 bad=json.loads(json.dumps(loaded));bad[0]['row']['measurement']['S2']+=1;bad[0]['sha256']=hashlib.sha256(canonical(bad[0]['row'])).hexdigest()
 for records in [bad,loaded[:-1],loaded+[loaded[0]]]:
  try:validate(records,[305000000,305000001])
  except ValueError:pass
  else:raise AssertionError('corruption escaped')
 return {'disk_reload':True,'valid_hash_semantic_corruption_rejected':True,'missing_rejected':True,'duplicate_rejected':True,'note':'Control report is limited to return counts, not the unbuilt final scientific report.'}
if __name__=='__main__':print(json.dumps(test()))
