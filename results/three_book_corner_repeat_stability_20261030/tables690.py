#!/Users/vycdev/eyeloop/venv/bin/python
import json,time
import measure690 as m,consumer690 as c,pilot690 as p
for study in ('644','661'):
 p.clock('tables_'+study+'_before');t=time.monotonic();rows=[json.loads(l) for l in (m.G/('rows_'+study+'.jsonl')).open()];out=m.G/('tables_'+study)
 data=c.write(rows,p.ARMS[study],out);assert c.audit(rows,p.ARMS[study],data)
 loaded=json.loads((out/'TABLES.json').read_text());assert loaded==data
 # Repeat actual serialized renderer into a separate directory for byte comparison.
 again=m.G/('tables_rebuild_'+study);recreated=c.write(json.loads(json.dumps(rows)),p.ARMS[study],again)
 assert recreated==data and (out/'TABLES.md').read_bytes()==(again/'TABLES.md').read_bytes()
 receipt={'study':study,'status':'PASS','masks':84,'scopes':3,'saved_rows':len(rows),'literal_filters_rational_weights_and_transitions':True,'canonical_json_and_markdown_rebuilt':True,'seconds':time.monotonic()-t}
 (m.D/('TABLE_VALIDATION_'+study+'.json')).write_text(json.dumps(receipt,indent=2)+'\n');p.clock('tables_'+study+'_checkpoint');print(json.dumps(receipt),flush=True)
