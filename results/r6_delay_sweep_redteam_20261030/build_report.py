import datetime,json,pathlib,time
from audit import OLD,loadlines
from exporter import ARMS,summary,paired,supplemental,markdown
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';rows=loadlines(G/'main_rows.jsonl');t=time.monotonic();s=summary(rows);c=paired(rows);d=supplemental(rows);md=markdown(s)
for name,obj in [('SUMMARY.json',s),('CONTRASTS.json',c),('DETAILS.json',d)]: (D/name).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
(D/'TABLE.md').write_text(md)
exception={}
for arm in ARMS:
 exception[arm]={}
 for lang in ('all','en','fi'):
  rs=[r for r in rows if r['id']==arm and (lang=='all' or r['language']==lang)];exception[arm][lang]={'S2_below_45':sum(r['S2']<45 for r in rs),'S2_above_95':sum(r['S2']>95 for r in rs),'S2_zero':sum(r['S2']==0 for r in rs),'E8_undefined':sum(r['E8'] is None for r in rs)}
(D/'EXCEPTIONS.json').write_text(json.dumps(exception,indent=2,sort_keys=True)+'\n')
compare={}
for ours,old in [('SUMMARY.json','MAIN_SUMMARY.json'),('CONTRASTS.json','MAIN_CONTRASTS.json'),('DETAILS.json','MAIN_DETAILS.json')]:compare[ours]=json.loads((D/ours).read_text())==json.loads((OLD/old).read_text())
compare['TABLE.md']=(D/'TABLE.md').read_bytes()==(OLD/'MAIN_TABLE.md').read_bytes()
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS' if all(compare.values()) else 'DISAGREES','canonical_comparisons':compare,'scientific_rows':len(rows),'elapsed_seconds':time.monotonic()-t,'qualification':'Canonical JSON scientific comparison; Markdown byte comparison. No cap or serialization difference found if all comparisons true.'};(D/'REPORT_CHECKPOINT.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out),flush=True)
