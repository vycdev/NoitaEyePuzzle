import json,pathlib,sys,datetime,hashlib
import report642 as R
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';C=G/'continuation';stage=sys.argv[1]
qs=R.read(C/stage/'packets.jsonl');original=R.read(G/('main' if stage=='validation' else stage)/'packets.jsonl');by={(q['trial'],q['id']):q for q in original};expected=json.loads((G/('main' if stage=='validation' else stage)/'scores.json').read_text());scores={(q['trial'],q['id']):q for q in expected};out=[]
for q in qs:
 key=(q['trial'],q['id']);assert q==by[key];R.verify(q);r=R.score(q,True);assert r==scores[key];out.append(r)
assert len(qs)=={'pilot':48,'main':96,'validation':24}[stage]
if stage!='validation':
 R.writers(out,C/stage/'tables')
 for f in ('summary.json','paired.json','status.json','report.md'):assert (C/stage/'tables'/f).read_bytes()==(G/stage/'tables'/f).read_bytes()
print(json.dumps({'stage':stage,'packets_equal':len(qs),'inverse_state_and_slow_recount':len(qs),'baseline_decodes':sum(q['id']=='K0' for q in qs),'canonical_reports':4 if stage!='validation' else 0,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}))
