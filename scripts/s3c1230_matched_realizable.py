"""Fresh realizable null correction: keep opening/mask, untie copy text only."""
from s3c1230_release import *
from s3c1230_data import source
from s3c1230_root import root

def run():
 clock('matched_realizable_corrective_control',True);ds=[next(d for d in hosts()if d['index']==i and d['transport_round']==1)for i in [13,2,6,15]]
 dump('MATCHED_REALIZABLE_FREEZE1230',dict(utc=utc(),models=ds,seed_base=1230000700000,per_law=50,languages='25EN+25FI',source=pin(R/'SOURCES1230.json'),rule='Freshhost-encryptedtext, with only the original126rankopening/mask equalities projected. Copycoordinates are unchanged but textthere is unrelated except implications of retainedopening/mask. No root-conditioned selection.',amendment='The initial50realizable nulls/law used fullyuntiedsource, so they are diagnostic and not claimed to matchtheopening/mask sourceframing. This freshpanel replaces their scientificmatched-controlrole; originaloutputsare preserved.',code=pin(ROOT/'scripts/s3c1230_matched_realizable.py'),root=pin(ROOT/'scripts/s3c1230_root.py'),caps=300,no_Eye_or_parent_read=True));checkpoint('matched realizable null corrective freeze');pushed('MATCHED_REALIZABLE_FREEZE1230');uf=DSU()
 for e in PROV:
  if e['kind']!='copy':uf.join(e['source'],e['target'])
 rows=[]
 for d in ds:
  rr=[]
  for j in range(50):
   if (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<435:
    rr.extend(dict(case=z,status='UNRUN_HARD_TIME_GUARD')for z in range(j,50));break
   clock('prefix_matched_null:'+d['name'],True);lang=('EN','FI')[j%2];seed=1230000700000+d['index']*10000+j;pt,prov=source(lang,seed,tied=False)
   for b,n in enumerate(L):
    for t in range(n):uf.find((b,t))
   old=[r.copy()for r in pt]
   for b,n in enumerate(L):
    for t in range(n):a,u=uf.find((b,t));pt[b][t]=old[a][u]
   k,s=draw(seed+900000,d);ct=encode(d,k,s,pt);assert physical(d,k,s,pt)==ct;res=root(d,ct,300,all_keys=False);tag='matched_realizable_'+d['name']+'_'+str(j);write(G/'inputs'/(tag+'.json'),dict(host=d,ct=ct));write(G/'answers'/(tag+'.json'),dict(key=k,sigma=s,plaintext=pt,source=prov));write(G/'outputs'/(tag+'.json'),res);rr.append(dict(case=j,language=lang,status=res['status'],seconds=res['seconds'],opening_mask_retained=True,physical_reencryption=True))
  rows.append(dict(name=d['name'],counts=dict(collections.Counter(x['status']for x in rr)),cases=rr));print('MATCHED_REALIZABLE',d['name'],rows[-1]['counts'],flush=True);body_atlases.cache_clear();atlas.cache_clear()
 dump('MATCHED_REALIZABLE1230',dict(utc=utc(),status='COMPLETE'if all(sum(x['counts'].get(y,0)for y in ['REJECTS','SURVIVES','UNKNOWN'])==50 for x in rows)else'PARTIAL_HARD_TIME_GUARD',rows=rows,total=sum(sum(x['counts'].get(y,0)for y in ['REJECTS','SURVIVES','UNKNOWN'])for x in rows),no_recovery_gate_credit=True));checkpoint('fresh200 opening-mask-matched realizable nulls completed')
if __name__=='__main__':run()
