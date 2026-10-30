import json,time,subprocess
from rebuild676 import D,G,clock,save,load_packets
from census676 import measure
from core652 import floors
from consumer676 import aggregations,boot,markdown,anatomy
import run652
clock('continuation_validation_before');assert json.loads((D/'CONTINUATION_CENSUS.json').read_text())['status']=='PASS_VALIDATION_PENDING';design=json.loads((D/'DESIGN.json').read_text());dest=G/'continuation';audit={};allrows=[]
for s,d in design.items():
 clock('continuation_validation_'+s+'_before');ts=d['trials'];sel=set([t for t in ts if t%9<3][:8]+[t for t in ts if t%9>=3][:8]);qs=[q for q in load_packets(s) if q['trial'] in sel];assert len(qs)==16*len(d['arms']);books=sorted({q['book']['id'] for q in qs});assert books==d['books'];rr=json.loads((dest/f'rows_{s}.json').read_text());allrows+=rr;lookup={(r['trial'],r['id']):r for r in rr};t=time.monotonic()
 for q in qs:assert measure(q,s)==lookup[q['trial'],q['id']] and floors(q['S'],q['H'],True)==lookup[q['trial'],q['id']]['floors']
 inp=dest/f'validation_{s}_input.jsonl';out=dest/f'validation_{s}_discovery.jsonl';inp.write_text(''.join(json.dumps({'study':s,'id':q['id'],'trial':q['trial'],'S':q['S']})+'\n' for q in qs));subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'discover676.cjs'),str(inp),str(out)],check=True)
 detected=[json.loads(line) for line in out.open()];assert len(detected)==len(qs) and all(q['H']==z['H'] for q,z in zip(qs,detected));slow=time.monotonic()-t;t=time.monotonic();reg=run652.replay(s,8,'continuation_validation')
 for q in reg:assert measure(q,s)==lookup[q['trial'],q['id']]
 audit[s]={'trials':sorted(sel),'books':books,'arms':d['arms'],'slow_carriers':len(qs),'slow_seconds':slow,'regenerated_packets':len(reg),'regeneration_seconds':time.monotonic()-t,'seed_trials':run652.balanced_trials(s,8),'status':'PASS'};clock('continuation_validation_'+s+'_checkpoint')
# Rebuild every consumer from own persisted rows into an empty destination.
tables=json.loads(json.dumps(aggregations(allrows,design)));bootstrap=boot(allrows,design);assert tables==json.loads((dest/'independent_tables.json').read_text()) and bootstrap==json.loads((dest/'independent_bootstrap.json').read_text()) and markdown(tables)==(dest/'independent_table.md').read_text();rebuild=dest/'empty_consumer_rebuild';rebuild.mkdir();(rebuild/'tables.json').write_text(json.dumps(tables,sort_keys=True,indent=2)+'\n');(rebuild/'bootstrap.json').write_text(json.dumps(bootstrap,sort_keys=True,indent=2)+'\n');(rebuild/'table.md').write_text(markdown(tables))
assert sum(x['slow_carriers'] for x in audit.values())==224 and sum(x['regenerated_packets'] for x in audit.values())==112
save('CONTINUATION_VALIDATION.json',{'status':'PASS','studies':audit,'independent_consumer_from_saved_rows':'PASS','slow_carriers':224,'regenerated_packets':112,'shared_source_and_detector':True});clock('continuation_validation_checkpoint')
