#!/Users/vycdev/eyeloop/venv/bin/python
import json
import rebuild656 as m
m.clock('continuation_before_consumer')
rows=json.loads((m.G/'continuation_rows.json').read_text());m.writer(rows,m.G/'continuation_consumer')
for name in ('tables.json','report.md'):
 assert (m.G/'continuation_consumer'/name).read_bytes()==(m.G/'continuation_census'/name).read_bytes(),name
m.dump(m.P/'CONTINUATION_CONSUMER.json',{'status':'PASS','rows':len(rows),'canonical_byte_equality':['tables.json','report.md']});m.clock('continuation_consumer_checkpoint')
