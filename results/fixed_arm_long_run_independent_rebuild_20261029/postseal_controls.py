"""Additional post-closure report-route checks; do not imply pre-main controls."""
import json,copy,pathlib,time
import rebuild as b
qs=b.load_packets(); ids=json.loads((b.ROOT/'PILOT.json').read_text())['ids']; qs=[q for q in qs if q['trial'] in ids];out={}
for length in (13,17):
 altered=copy.deepcopy(qs);q=altered[0];a,c=q['S'][0],q['S'][1];d=24
 for t in range(d):c[t]=a[t]
 for t in range(d,d+40):c[t]=(a[t]+1)%83
 for t in range(d+4,d+8):c[t]=a[t]
 for t in range(d+12,d+12+length):c[t]=a[t]
 rr=[b.row(v,i,j) for v in altered for i in range(9) for j in range(i+1,9)];b.check_rows(altered,rr);p=b.GEN/f'postseal_instrument_{length}.jsonl';b.write_jsonl(p,rr);reload=[json.loads(x) for x in p.read_text().splitlines()];b.check_rows(altered,reload);z=reload[0];assert z['d']==24 and z['mask'] and [12,length] in z['runs']; summary=b.aggregate(reload);assert summary[q['id']]['all']['mask_groups']>=1
 c[d+18]=(a[d+18]+1)%83;broken=b.row(q,0,1);assert not broken['mask'] and [12,length] not in broken['runs'];out[str(length)]={'mask':z['mask'],'planted_run':[12,length],'mask_groups':summary[q['id']]['all']['mask_groups'],'broken_mask':broken['mask']}
clean=b.ROOT/'generated/clean';original=b.ROOT/'generated';names=['pairs.jsonl','witnesses.jsonl','negative.jsonl','packets.jsonl'];same={n:b.sha(original/n)==b.sha(clean/'generated'/n) for n in names};assert all(same.values());assert json.loads((clean/'AGGREGATE.json').read_text())==json.loads((b.ROOT/'AGGREGATE.json').read_text());assert json.loads((clean/'DISCORDANCE.json').read_text())==json.loads((b.ROOT/'DISCORDANCE.json').read_text())
b.dump(b.ROOT/'POSTSEAL_CONTROLS.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'instrumentation_not_legal_packets':out,'clean_full_regeneration':same,'clean_tables':'exact','timing_limitation':'These full instrument/export/report checks were added after main closure and historical comparison; they do not count as pre-main pilot controls.'});print(out,same)
