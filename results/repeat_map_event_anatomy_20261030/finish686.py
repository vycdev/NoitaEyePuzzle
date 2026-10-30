"""Post-census reports, independent rediscovery, physical replay and consumer rebuild."""
import json,pathlib,time,collections,datetime
from reducers686 import compact
from audit686 import discover,physical
from consumer686 import write
from events686 import write as eventwrite
import independent686 as I
import closure686 as C
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';start=time.monotonic()
def clock(stage):
 t=datetime.datetime.now(datetime.timezone.utc)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':t.isoformat(),'elapsed':(t-datetime.datetime.fromisoformat('2026-10-30T11:39:12+00:00')).total_seconds()})+'\n')
 assert t<datetime.datetime.fromisoformat('2026-10-30T12:49:12+00:00'),'delivery reserve'
clock('finish_before');status=json.loads((D/'CENSUS.json').read_text());rows=[json.loads(x) for x in (G/'census_rows.jsonl').read_text().splitlines()];lookup={(r['trial'],r['arm']):r for r in rows}
z=write(rows,D,2000);events=eventwrite(rows,D);closures=C.write(rows,D/'CLOSURE_STATUS.json');clock('finish_primary_consumer')
y=I.run(rows,2000);assert y==z and I.markdown(y)==(D/'TABLES.md').read_text();ev=I.events(rows);assert ev==events and I.events_markdown(ev)==(D/'EVENTS.md').read_text();assert I.closure_counts(rows)==closures;clock('finish_independent_consumer')
plan=json.loads((D/'AUDIT_PLAN.json').read_text());trials=set(plan['trials']['en']+plan['trials']['fi']);packets=[json.loads(x) for x in (G/'audit_packets.jsonl').read_text().splitlines()];assert len({(p['trial'],p['id']) for p in packets})==len(packets)
audits=[];phys=[];by={(p['trial'],p['id']):p for p in packets};E=set((r['trial'],r['arm']) for r in rows if r['E']);assert E<=by.keys()
for t in trials:assert {a for (tt,a) in by if tt==t}==set(('K0','R_6_3','R_8_0','R_6_2','R_4_3'))
for p in packets:
 k=p['trial'],p['id'];physical(p);phys.append(list(k))
 if p['trial'] in trials:
  assert discover(p['S'])==p['H'];v=compact(p);saved=lookup[k]
  for name in saved:assert v[name]==saved[name],(k,name)
  audits.append({'trial':p['trial'],'arm':p['id'],'language':p['language'],'book':p['book']['id'],'R':v['R'],'J':v['J'],'M':v['M'],'C':v['C'],'E':v['E']})
  if len(audits)%10==0:clock('audit_'+str(len(audits)))
assert len(audits)==80 and len(set(x['trial'] for x in audits))==16 and len({(x['language'],x['book']) for x in audits})==9
# Earlier isolated seed regeneration is compared again against own compact rows.
reg=[json.loads(x) for x in (G/'factory_replay/packets.jsonl').read_text().splitlines()];assert len(reg)==40
for p in reg:
 v=compact(p);r=lookup[p['trial'],p['id']]
 for field in r:assert r[field]==v[field],(p['trial'],p['id'],field)
clock('audit_and_regeneration_checkpoint')
result={'status':'PASS' if status['status']=='PASS' else 'DISCREPANCY','audit_packets':audits,'physical_unique_packets':len(phys),'physical_unique_ids':phys,'E_count':len(E),'E_physical_covered':len(E & set(map(tuple,phys))),'overlap_E_with_80':sum(t in trials for t,a in E),'seed_regenerated_objects':40,'seed_compact_summaries_equal':True,'independent_summary_and_markdown_equal':True,'independent_events_and_markdown_equal':True,'seconds':time.monotonic()-start}
(D/'VALIDATION.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('audit_packets','physical_unique_ids')}))
