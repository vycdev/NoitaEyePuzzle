import copy,json,time,datetime
from pathlib import Path
from study import packet,score,write_stream,finalize,tb
from structures import passages,summarize
from metrics import scalar
P=Path(__file__).parent;g=P/'generated';bases=[json.loads(x) for x in (g/'saved8.jsonl').read_text().splitlines()]
out=g/'development';out.mkdir(exist_ok=True);start=time.monotonic()
write_stream(bases,out)
packets=[json.loads(x) for x in (out/'packets.jsonl').read_text().splitlines()];scores=[json.loads(x) for x in (out/'scores.jsonl').read_text().splitlines()];ids=[q['trial'] for q in bases]
# Historical saved TB3 structure must agree with independent passage detector.
for q in bases:
 assert passages(q['S'])==q['H'];s=scalar(q['S']);assert s['S2']==q['values']['S2'] and abs(s['b']-q['values']['b'])<1e-9 and abs(s['C6']-q['values']['C6'])<1e-9
checks=[]
def must_fail(label,call):
 try:call()
 except (ValueError,KeyError,IndexError,AssertionError):checks.append(label)
 else:raise AssertionError('accepted '+label)
must_fail('missing',lambda:finalize(packets[:-1],scores,ids))
must_fail('duplicate',lambda:finalize(packets[:-1]+packets[:1],scores,ids))
a=copy.deepcopy(packets);a[0]['model']='wrong';must_fail('wrong arm',lambda:finalize(a,scores,ids))
a=copy.deepcopy(scores);a[0]['scalars']['S2']+=1;must_fail('corrupt scalar',lambda:finalize(packets,a,ids))
a=copy.deepcopy(scores);a[0]['structure']['values']['passages']+=1;must_fail('corrupt structure',lambda:finalize(packets,a,ids))
must_fail('unfinished stream',lambda:finalize(packets,scores,ids,complete=False))
a=copy.deepcopy(scores);a[0]['H'][0]['arrows'][0][1]=(a[0]['H'][0]['arrows'][0][1]+1)%83;must_fail('witness discrepancy',lambda:finalize(packets,a,ids))
a=copy.deepcopy(bases[0]['key']);u=a['actions'][bases[0]['pt'][0][0]];u[0]=u[1];must_fail('corrupt action',lambda:tb(a,bases[0]['pt'][0]))
a=copy.deepcopy(bases[0]['key']);a['read'][0]=a['read'][1];must_fail('corrupt key',lambda:tb(a,bases[0]['pt'][0]))
receipt={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','saved_groups':8,'packets':48,'historical_TB3_passages':8,'negative_routes':checks,'seconds':time.monotonic()-start}
(P/'DEVELOPMENT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
