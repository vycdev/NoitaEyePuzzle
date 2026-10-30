import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import json,time,pathlib,datetime,hashlib
import analysis689 as a
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';src=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030/generated/main');start=datetime.datetime.fromisoformat('2026-10-30T11:45:04+00:00')
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-start).total_seconds();assert elapsed<9600,stage
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':now.isoformat(),'elapsed_seconds':elapsed})+'\n')
 assert elapsed<9600
 return elapsed
def main():
 assert json.load(open(D/'PILOT.json'))['status']=='PASS';clock('census_before');t=time.monotonic();counts={};discrep=[];path=G/'compact_rows.jsonl';assert not path.exists()
 with open(src/'packets.jsonl') as pf,open(src/'rows.jsonl') as rf,path.open('x') as out:
  for i,(pl,rl) in enumerate(zip(pf,rf)):
   p=json.loads(pl);r=json.loads(rl);assert (p['trial'],p['id'])==(r['trial'],r['id']);es=a.edges(p['H']);u=a.uf(es);v=a.bfs(es)
   if u!=v:discrep.append({'trial':p['trial'],'id':p['id'],'uf':u,'bfs':v})
   C=a.corner(r);Q={str(t):all(x>=y for x,y in zip(u,a.T[t])) for t in a.P};E={k:C and z for k,z in Q.items()};assert all(E[str(a.P[j])]<=E[str(a.P[j+1])] for j in range(4))
   z={'trial':p['trial'],'id':p['id'],'language':p['language'],'book':p['book']['id'],'R':u[0],'J':u[1],'M':u[2],'C':C,'Q':Q,'E':E};out.write(json.dumps(z,sort_keys=True,separators=(',',':'))+'\n');counts[p['id']]=counts.get(p['id'],0)+1
   if (i+1)%8192==0:clock('census_'+str(i+1))
  assert not pf.readline() and not rf.readline()
 assert sum(counts.values())==45056
 h=hashlib.sha256()
 with path.open('rb') as f:
  for c in iter(lambda:f.read(1048576),b''):h.update(c)
 v={'status':'SEALED' if not discrep else 'DISCREPANCY','rows':sum(counts.values()),'arms':counts,'uf_bfs_discrepancies':discrep,'seconds':time.monotonic()-t,'compact_rows':{'path':str(path.relative_to(D)),'bytes':path.stat().st_size,'sha256':h.hexdigest()},'archived_graph_corner_comparison_before_seal':False}
 (D/'CENSUS_SEAL.json').write_text(json.dumps(v,sort_keys=True,indent=2)+'\n');clock('census_sealed');print(json.dumps(v),flush=True)
if __name__=='__main__':main()
