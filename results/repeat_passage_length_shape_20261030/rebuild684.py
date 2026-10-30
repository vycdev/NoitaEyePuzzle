from shape684 import *
import time
start=time.monotonic();rows=[json.loads(x) for x in (G/'groups.jsonl').open()];tab=tables(rows);boot=bootstrap(rows);markdown=render(tab,boot)
assert tab==json.loads((D/'TABLES.json').read_text()) and boot==json.loads((D/'BOOTSTRAP.json').read_text()) and markdown==(D/'TABLES.md').read_text()
r=G/'empty_rebuild';r.mkdir(exist_ok=False);(r/'TABLES.json').write_text(json.dumps(tab,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n');(r/'BOOTSTRAP.json').write_text(json.dumps(boot,sort_keys=True,indent=2,allow_nan=False)+'\n');(r/'TABLES.md').write_text(markdown)
assert all((r/n).read_bytes()==(D/n).read_bytes() for n in ['TABLES.json','BOOTSTRAP.json','TABLES.md'])
save('REBUILD.json',{'status':'PASS','source':'compact group histograms only','files':['TABLES.json','BOOTSTRAP.json','TABLES.md'],'canonical_json_and_markdown_byte_equal':True,'seconds':time.monotonic()-start})
