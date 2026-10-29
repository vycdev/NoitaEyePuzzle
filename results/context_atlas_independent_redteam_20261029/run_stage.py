"""Run the independent saved-packet pipeline, one process at a time."""
import datetime,json,pathlib,sys,time
from pipeline import process
root=pathlib.Path(__file__).resolve().parent;stage=sys.argv[1];destination=pathlib.Path(sys.argv[2]);assert stage in ('pilot','main')
sel=json.loads((root/'generated/inputs/SELECTOR.json').read_text());expected=sel[stage]
gen=root/'generated/inputs/generated';sources=[json.loads(x) for x in (gen/(stage+'_source.jsonl')).open()];assert all(x['language']==('en' if x['trial']%9<3 else 'fi') for x in sources);assert sum(x['language']=='en' for x in sources)==len(expected)//2
start=time.monotonic();utc=datetime.datetime.now(datetime.timezone.utc).isoformat()
rows=process(gen/stage/'packets.jsonl',gen/(stage+'_source.jsonl'),expected,destination)
print(json.dumps({'stage':stage,'start_utc':utc,'end_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'seconds':time.monotonic()-start,'groups':len(expected),'packets':len(rows),'characters':sum(x['characters'] for x in rows),'residuals':sum(x['residuals'] for x in rows),'doubles':sum(x['doubles'] for x in rows),'witnesses':sum(len(x['passages']) for x in rows),'witness_characters':sum(x['witness_characters'] for x in rows),'closure_status':{k:sum(x['structure']['closure_status']==k for x in rows) for k in ('EXACT','AT_LEAST','UNKNOWN')}},indent=2))
