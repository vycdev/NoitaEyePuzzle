import json,pathlib,time,datetime,sys
from census626 import packets,lines,measure,render,save,P,G
from oracle626 import oracle
from instrument626 import decisions
from physical626 import verify
from reduce626 import aggregate,rankings,bootstrap
from rebuild626 import compare
start=time.monotonic();dest=G/'empty_rebuild';dest.mkdir(exist_ok=False);rows=[];lf={x['trial']:x for x in lines(G/'lf_physical_replay.jsonl')};chars=0
for (s,f),ps in packets().items():
 for p in ps:
  q=lf[p['trial']] if (s,f)==('570','LF4_TC6') else p;assert q['S']==p['S'] and q['language']==p['language'] and q['book']['id']==p['book']['id'];chars+=verify(q)
  o=oracle(p['S'],p['H']);g=o['graph'];hits=o['lag_counts'];op=o['opportunities'];total=sum(hits[:32]);occ=[sum(hits[a:b])/sum(op[a:b]) if sum(op[a:b]) else None for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]];l={'S2':total,'E8':sum(hits[:8])/total if total else None,'occupancy':occ};d=decisions(g,l)
  rows.append({'study':s,'family':f,'trial':p['trial'],'language':p['language'],'book':str(p['book']['id']),**{k:l[k] for k in ('S2','E8')},**{'occ'+str(i+1):v for i,v in enumerate(occ)},**{k:g[k] for k in ('passages','extras','offsets','closures','noncommuting','triangles')},'closure_status':g['closure_status'],'conflicts':g['conflicts'],**d})
assert rows==json.load(open(G/'rows.json'));out=aggregate(rows);rank=rankings(out);boot=bootstrap(rows,1000);checks=compare(rows,json.load(open(P/'TABLES.json')),json.load(open(P/'RANKS.json')))
for name,obj in [('TABLES.json',out),('RANKS.json',rank),('BOOTSTRAP.json',boot)]:
 save(dest/name,obj);assert obj==json.load(open(P/name))
text=render(out);(dest/'TABLES.md').write_text(text);assert text==(P/'TABLES.md').read_text()
save(P/'REBUILD.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','packets':len(rows),'characters':chars,'independent_lag_graph':len(rows),'identity_weight_deletion_contrast_ranking_checks':checks,'canonical_comparison':['rows','TABLES.json','RANKS.json','BOOTSTRAP.json','TABLES.md'],'seconds':time.monotonic()-start,'qualification':'Aggregation and bootstrap rendering also replay the original implementation; independent weight/deletion/rank and paired contrast checks use a separate implementation.'})
