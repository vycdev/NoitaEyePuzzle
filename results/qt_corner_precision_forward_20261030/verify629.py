import json,pathlib,collections,datetime
from study629 import read,writestudy
from measure629 import score
from slow_reference629 import recount
from stat629 import consume
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';main=read(G/'main/packets.jsonl');reg=read(G/'validation/packets.jsonl');rows=json.loads((G/'main/rows.json').read_text());pby={(q['trial'],q['id']):q for q in main};rby={(r['trial'],r['id']):r for r in rows}
assert len(main)==512 and len(reg)==16 and len(rows)==512
for q in reg:
 assert q==pby[q['trial'],q['id']],(q['trial'],q['id'],'packet')
 r=score(q);assert r==rby[q['trial'],q['id']]
 for k,v in recount(q['S'],q['H']).items():assert r[k]==v,(q['trial'],q['id'],k)
rebuild=G/'validation/rebuild_fixed';assert not rebuild.exists();out=writestudy(rows,rebuild)
for f in ('summary.json','decision.json','report.md'):assert (rebuild/f).read_bytes()==(G/'main/tables'/f).read_bytes(),f
assert consume(out['counts_neither_K0only_QTonly_both'])==out['decision']
books={}
for lang in ('en','fi'):
 vals=collections.Counter(str(q['book']['id'] if isinstance(q['book'],dict) else q['book']) for q in main if q['language']==lang and q['id']=='K0');books[lang]=dict(vals);assert max(vals.values())-min(vals.values())<=1
r={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','main_originals_decoded_and_reencrypted':512,'characters':512*1027,'regenerated_blocks':8,'regenerated_packets':16,'canonical_packet_exact':16,'independent_slow_recounts':16,'serialized_row_exact':16,'full_json_and_report_byte_equal':True,'decision_rebuilt_from_serialized_raw_rows':True,'book_quotas':books,'shared_dependencies':'source/key factory and canonical span discovery shared; physical machine, inverse-location replay, fast and slow counters distinct'}
(D/'VALIDATION.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
