import json,math,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from routes495 import *
from finite495 import run as finite,gather
from verify_cont495 import reduce,text_report
C=Path(__file__).resolve().parent;P=G/'pilot';D=G/'continuation_rebuild';D.mkdir(exist_ok=True)
with (C/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':'rebuild start','utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())})+'\n')
seals=json.loads((R/'PILOT_INPUT_SEAL.json').read_text());output_seal=json.loads((C/'PILOT_OUTPUT_SEAL.json').read_text());specs=[(8,3,False),(20,6,True),(20,6,False),(20,6,False)];rows=[];cnfs=0;witnesses=0
for i,(n,a,supplied) in enumerate(specs):
 f=P/str(i);o=D/str(i);s=generate(495010000+i,n,a,o);assert s==seals[i]
 p=json.loads((o/'packet.json').read_text());answer=unpack(json.loads((o/'answer.json').read_text()));pair=[]
 for j,arm in enumerate(('baseline','variant')):
  op=f/(arm+'.json');assert sha(op)==output_seal['outputs'][i][j];x=json.loads(op.read_text());e=Encoding(p,arm=='variant',answer if supplied else None);writecnf(e,o/(arm+'.cnf'))
  if x['status']=='SAT':
   assert sha(o/(arm+'.cnf'))==x['cnf_sha'];assert audit(p,unpack(x['key']));assert unpack(x['key'])==answer;cnfs+=1;witnesses+=1
  else:assert x['status']=='UNKNOWN'
  pair.append(x)
 rows.append(pair)
old=json.loads((G/'finite.json').read_text());assert [finite(4,[[0,1],[1,0]]),finite(4,[[0],[0]],False,(0,0))]==old
for n in (5,6):
 p,k=make(495000050+n,n,2);p['words']=[[0,1],[1,0]];p['cipher']=gather(p,k);flat=tuple(c for body in p['cipher'] for c in body);v=finite(n,p['words'],False,flat);expected=json.loads((C/'PREPARATION.json').read_text())['n'+str(n)];assert v['total_keys']==expected['keys'] and p['cipher']==expected['packet']
# Explicit charge for interrupted UNKNOWN, not an observed duration.
normal=[]
for i,(b,v) in enumerate(rows):
 pair=[]
 for x in (b,v):
  x=dict(x)
  if x['status']=='UNKNOWN':x['total']=180
  pair.append(x)
 normal.append({'seed':495010000+i,'baseline':pair[0],'variant':pair[1]})
summary=reduce(normal);prose=text_report(summary);dump(D/'numerical.json',summary);(D/'report.txt').write_text(prose+'\n');assert json.loads((D/'numerical.json').read_text())==reduce(normal) and (D/'report.txt').read_text()==text_report(summary)+'\n'
dump(C/'REBUILD.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'pilot_packets_and_answers':4,'cnfs_built':8,'matching_sealed_cnf_hashes':cnfs,'physical_witnesses':witnesses,'finite_N4_packets':256,'additional_N4_N5_N6_fibres':3,'numerical_report':summary,'unknown_capped_charge_seconds':180,'timed_searches_repeated':0,'main_cases':0})
with (C/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':'rebuild complete','utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())})+'\n')
print(json.dumps(summary,indent=2))
