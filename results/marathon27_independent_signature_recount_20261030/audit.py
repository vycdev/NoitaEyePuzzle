import json,math,sys,hashlib
from pathlib import Path
import recount as R
D=Path(__file__).resolve().parent;G=D/'generated';SRC=R.SRC
def load(p):return json.loads(Path(p).read_text())
def audit(stage):
 rows=load(G/(stage+'_measurements.json'));ids={(r['trial'],r['id']) for r in rows}
 p=SRC/'generated/main/scores.jsonl';assert R.sha(p)=='95deca18d4622c53e07a176e2c39967a165233c3a246f9795fe49b642adf4459'
 producer={}
 with p.open() as f:
  for line in f:
   q=json.loads(line)
   if (q['trial'],q['id']) in ids:producer[q['trial'],q['id']]=q
 assert len(producer)==len(rows);errors=[]
 for r in rows:
  q=producer[r['trial'],r['id']]
  for k in ('aligned_iso_length','S2','E8','mask49','mask_agreement','mask_exact'):
   a,b=r[k],q[k]
   if isinstance(a,(int,float)) and not isinstance(a,bool) and b is not None:
    if abs(a-b)>1e-9:errors.append([r['trial'],r['id'],k,a,b])
   elif a!=b:errors.append([r['trial'],r['id'],k,a,b])
  for k in ('depths','clades','tree_distance','binary_fraction','root_depth','internal_nodes','largest_fanout'):
   a,b=r['tree'][k],q['tree'][k]
   if isinstance(a,(int,float)) and not isinstance(a,bool):
    if abs(a-b)>1e-9:errors.append([r['trial'],r['id'],'tree.'+k,a,b])
   elif a!=b:errors.append([r['trial'],r['id'],'tree.'+k,a,b])
  a=sorted((x['members'],x['depth'],x['arity']) for x in r['tree']['nodes']);b=sorted((x['members'],x['depth'],x['arity']) for x in q['tree']['nodes'])
  if a!=b:errors.append([r['trial'],r['id'],'nodes',a,b])
 result={'rows':len(rows),'disagreements':errors,'scope':'trees, node depths/arities, 36 LCPs, saved maps and passages, aligned count, S2/E8 and mask; 1e-9 tolerance'}
 R.dump(D/(stage.upper()+'_AUDIT.json'),result)
 assert not errors
 if stage=='main':
  shared=[]
  for r in rows:
   q=producer[r['trial'],r['id']];z={k:q[k] for k in ('trial','id','language','closure_status','triangle_failures',*R.FIELDS)}
   z['hits']={k:z[k]>=n and not(k=='closures' and z['closure_status']=='UNKNOWN') and not(k=='triangle_agreements' and z['triangle_failures']>0) for k,n in zip(R.FIELDS,R.THRESH)}
   z['joint']=all(z['hits'].values());assert z['hits']==q['hits'] and z['joint']==q['joint'];shared.append(z)
  out={}
  for a in R.ARMS:
   for s in ('','_NULL'):
    v=[x for x in shared if x['id']==a+s];out[a+s]={'marginals':[sum(x['hits'][k] for x in v) for k in R.FIELDS],'joint':sum(x['joint'] for x in v),'unknown_closure':sum(x['closure_status']=='UNKNOWN' for x in v),'triangle_conflicts':sum(x['triangle_failures']>0 for x in v)}
  R.dump(D/'SHARED_FLOOR_ARITHMETIC.json',out);R.dump(G/'shared_metadata.json',shared)
if __name__=='__main__':audit(sys.argv[1])
