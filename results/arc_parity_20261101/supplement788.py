print('788_SUPPLEMENT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import importlib,adapter788,decision788
importlib.reload(adapter788);importlib.reload(decision788)
from adapter788 import *
from decision788 import *
def run():
 checkpoint('precohort_supplement_before');rr=[json.loads(l)for slot in [0,1]for l in(G/'rehearsal'/f'part{slot}'/'rows.jsonl').open()];before=digest(rr);counts=dict(Counter(r['id']for r in rr));validate(rr,counts,'rehearsal',read(D/'PLAN_EXPECTATIONS.json'))
 faults=[]
 def caught(name,fn):
  try:fn();ok=False
  except(AssertionError,KeyError,ValueError):ok=True
  assert ok,name;faults.append(dict(name=name,rejected=True))
 # Actual wrong source builder, then actual key/encoder/row path, not just a
 # primitive boolean. The plan hash guard must reject its masquerade as K0_F1L.
 p=next(json.loads(l)for l in(G/'rehearsal/part0/packets.jsonl').open()if json.loads(l)['id']=='K0_F1L')
 wrongsource=source(p['trial'],p['index'],'I_SB3L');wrongpacket=packet(wrongsource,p['key'],'K0_F1L','rehearsal');wrongrow=measure(wrongpacket);bad=copy.deepcopy(rr);bad[next(i for i,r in enumerate(bad)if(r['id'],r['trial'])==('K0_F1L',p['trial']))]=wrongrow
 caught('K0 actually encoded on SB3L/BACK source',lambda:validate(bad,counts,'rehearsal',read(D/'PLAN_EXPECTATIONS.json')))
 k=dict(dial=dict(sizes=[14,13],WF=list(range(14)),WN=list(range(14,27)),crosses=[[False]*8]),read=[0],d=0,guard=True,tapes=[[[0,1]for _ in range(8)]],actions=[[(p+1)%83 for p in range(83)]])
 auditkey('K0A_F1L',k)
 k['tapes'][0][0]=[0,14];caught('K0A real wrong cross-pool consumer with unchanged false cross flag',lambda:auditkey('K0A_F1L',k))
 assert digest(rr)==before
 r=read(D/'REPAIRS.json');r['precohort'].append(dict(event='NO_VALUE_PRECHECK_ADAPTERS',details='Early import locator/clock and public corpus-root errors; cap NOT_BUILT handling; empty-graph largest convention in validation observer. All before first pilot; successful112 rehearsal rows are unchanged.',job_errors=[p.name for p in sorted((G/'jobs').glob('*.done.json'))if not read(p)['ok']],drawn_row_hash=before,values_changed=0));write(D/'REPAIRS.json',r)
 s=state()if False else read(D/'CONTROL_LEDGER.json');seal(s)
 write(D/'PRECOHORT_SUPPLEMENT.json',dict(faults=faults,all112_rehearsal_rows_identical=True,row_hash=before,before_first_pilot=True))
 c=read(D/'CONTROL_CHECKLIST.json');c['entries'] +=[dict(name='key/K0A_cross_pool',kind='VERDICT',status='DONE',receipt='PRECOHORT_SUPPLEMENT.json'),dict(name='source/K0_actual_wrong_builder',kind='VERDICT',status='DONE',receipt='PRECOHORT_SUPPLEMENT.json')];write(D/'CONTROL_CHECKLIST.json',c)
 write(D/'PRECOHORT_SEAL.json',dict(utc=utc(),ledger_hash=filehash(D/'CONTROL_LEDGER.json'),checklist_hash=filehash(D/'CONTROL_CHECKLIST.json'),code={p.name:filehash(p)for p in D.iterdir()if p.suffix in ['.py','.cjs','.cpp']},rehearsal_retired=True))
 checkpoint('precohort_supplement_complete')
if __name__=='__main__':run()
