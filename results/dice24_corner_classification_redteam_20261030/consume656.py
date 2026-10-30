#!/Users/vycdev/eyeloop/venv/bin/python
"""Separate consumer of retained measured rows, with byte-for-byte output checks."""
import json,pathlib,sys
sys.dont_write_bytecode=True
import rebuild656 as r
p=pathlib.Path(__file__).resolve().parent;g=p/'generated';rows=json.loads((g/'rows.json').read_text());r.writer(rows,g/'consumer')
for f in ('tables.json','report.md'):
 assert (g/'consumer'/f).read_bytes()==(g/'census'/f).read_bytes(),f
r.dump(p/'CONSUMER.json',{'status':'PASS','rows':len(rows),'canonical_byte_equality':['tables.json','report.md']})
