import pathlib,json,hashlib
from report651 import report,markdown
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';out=G/'canonical_rebuild';out.mkdir(exist_ok=False);receipt=[]
for stage in ('pilot','main'):
 rows=[json.loads(x) for x in (G/stage/'rows.jsonl').read_text().splitlines()];z=report(rows,len(rows)//7);j=(json.dumps(z,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();m=markdown(z).encode();(out/(stage+'.json')).write_bytes(j);(out/(stage+'.md')).write_bytes(m);assert j==(D/(stage.upper()+'_SUMMARY.json')).read_bytes() and m==(D/(stage.upper()+'_TABLE.md')).read_bytes();receipt.append({'stage':stage,'rows':len(rows),'summary_sha256':hashlib.sha256(j).hexdigest(),'markdown_sha256':hashlib.sha256(m).hexdigest()})
(D/'CANONICAL_REBUILD.json').write_text(json.dumps({'status':'PASS','stages':receipt},indent=2)+'\n')
