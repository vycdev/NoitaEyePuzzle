from common881 import *
import copy
from studyA881 import key,packet
from checkA881 import normalize,oldcodec
from reuse881 import source,RECOUNT,SITES as S,IARC
from decision881 import *
from plans881 import verify,classify,CELLS
from observer881 import measure
from rebuild881 import encode
from inverse881 import decode

def audit(p,expected=None,decoder=decode):
 errors=[];k=p['key'];r=p['row'];Sout=p['S']
 if expected is not None:
  for plain,c in zip(p['pt'],Sout):
   try:
    if oldcodec(dict(expected,kind='IRREG'if expected.get('irreg')else'K0'),plain)[0]!=c:errors.append('PHYSICAL_EXPECTATION')
   except Exception:errors.append('PHYSICAL_EXPECTATION')
 for body,c in zip(p['pt'],Sout):
  try:
   if decoder(c,k)!=body:errors.append('SEPARATE_DECODE')
  except Exception:errors.append('SEPARATE_DECODE')
 rr,HH=RECOUNT.recount(Sout)
 for f in rr:
  if f in r and r[f]!=rr[f]:errors.append('COUNTER_'+f)
 if HH!=p['H']:errors.append('WINDOW_RECOUNT')
 if k.get('WF'):
  R=set(k['read']);P={p for p in R if k['S'][p]in R}
  if not P<=set(k['WF']):errors.append('SUPPORT_P')
 return sorted(set(errors))
def failed(part,errors,rows,plans=None,**state):
 if part=='A':return finalA(rows,dict(complete=True,powered=True,faults=errors,**state))['label']
 return finalB(rows,plans,dict(complete=True,powered=True,faults=errors,**state))['label']
def caught(fn,tag):
 try:fn()
 except AssertionError as e:return [str(e)or tag]
 return []
def controlsA():
 clock('A_controls_before');tic=time.monotonic();rows=[];ps=[]
 for i in range(2):
  t=881550000+i
  for c in A_OLD:
   model,d,reader,kind=c.split('_');s=source(kind,t,i);k=key(t,s['A'],model,reader);k['d']=int(d[1:]);p=packet(s,k,c,i,'controls');assert not audit(p);ps.append(p);rows.append(p['row'])
 mutants=[];fixed=next(p for p in ps if p['row']['cell']=='K0P_D0_FIXED_FSL');delay=next(p for p in ps if p['row']['cell']=='K0P_D3_FIXED_FSL');rot=next(p for p in ps if p['row']['cell']=='K0P_D3_IRREG_FSL')
 def add(name,p,expected=None,decoder=decode,extra=[]):
  errors=audit(p,expected,decoder)+extra;label=failed('A',errors,rows);mutants.append(dict(fault=name,errors=errors,label=label,pass_=bool(errors)and label=='FAILED_CONTROL'))
 # Forward-image legality is exercised by the complete1024 control cohort below.
 fp=read(D/'A_FAULT_POWER4.json');mutants.append(dict(fault='legality_composed_on_wrong_side',label=fp['label'],events=fp['groups'],pass_=fp['label']=='REBUILD_DISAGREES'))
 p=copy.deepcopy(fixed);R=set(p['key']['read']);mandatory=next(x for x in p['key']['WF']if x in R and p['key']['S'][x]in R);p['key']['WF'].remove(mandatory);add('padding_omits_mandatory_support',p)
 p=copy.deepcopy(delay);p['key']['d']=2;p['S']=[encode(b,p['key'])[0]for b in p['pt']];p['row'],p['H']=measure(p['S']);add('delay_off_by_one',p,delay['key'])
 p=copy.deepcopy(rot);p['key']['irreg']=False;p['S']=[encode(b,p['key'])[0]for b in p['pt']];p['row'],p['H']=measure(p['S']);add('IRREG_d3_not_rotating',p,rot['key'])
 # Swapping laws must not silently condition a generic P frame into a Q frame.
 from rebuild881 import supports
 errors=caught(lambda:supports(fixed['key']['S'],fixed['key']['read'],set(fixed['key']['F']),True),'P_Q_SWAP');mutants.append(dict(fault='K0P_K0Q_swapped',errors=errors,label=failed('A',errors,rows),pass_=bool(errors)))
 p=copy.deepcopy(max(ps,key=lambda p:p['row']['closures']));p['row']['closures']=min(3,p['row']['closures']);add('capped_closure_counter',p)
 add('decoder_reads_encoder_plaintext_state',fixed,decoder=lambda c,k:fixed['pt'][0])
 errors=caught(lambda:compare_counts(26,1024,26,method='one_sample'),'ONE_SAMPLE_RATE');mutants.append(dict(fault='shared_reference_one_sample_rate',errors=errors,label=failed('A',errors,rows),pass_=bool(errors)))
 clean=finalA(rows,dict(complete=True,powered=True));passed=all(x['pass_']for x in mutants)
 with(G/'A_control_packets.jsonl').open('w')as f:
  for p in ps:f.write(canon(p)+'\n')
 write(D/'A_CONTROLS.json',dict(passed=passed,clean_packets=len(ps),mutants=mutants,clean_label=clean['label'],seconds=time.monotonic()-tic));checkpoint('A_controls_complete',passed=passed,seconds=time.monotonic()-tic)
 assert passed

def controlsB():
 clock('B_controls_before');tic=time.monotonic();plans=read(D/'B_PLANS.json')['cells'];rows=[];packets=[]
 from plans881 import build
 clean_pretext={c:build(c,881566000)for c in ['BIN_F','RUN_F','PAIR_F','SUM_F']}
 for pp in clean_pretext.values():verify(pp)
 for i in range(8):
  t=881564000+i
  for cell in CELLS:
   pplan=read(G/'plans'/f'{cell}_{i}.json');verify(pplan);s=source('B',t,i,pplan);k=dict(IARC.make_key(t,s['A']),kind='IRREG',irreg=True,guard=False);p=packet(s,k,cell,i,'B_controls');assert not audit(p);rows.append(p['row']);packets.append(p)
 mutants=[]
 def add(name,errors,rr=rows,pp=plans,expected='FAILED_CONTROL'):
  label=failed('B',errors,rr,pp);mutants.append(dict(fault=name,errors=errors,label=label,pass_=bool(errors)and label==expected))
 # Off-dose interventions are physically generated, then withheld from grading.
 offrows=[r for r in rows if r['cell']not in ['SUM_F','RUN_F']];offplans=copy.deepcopy(plans)
 for cell in ['SUM_F','RUN_F']:
  pplan=read(G/'plans'/'NONE_0.json');offplans[cell]=classify([pplan['anatomy']['forced_bins']]*128,read(D/'B_PLANS.json')['target'])
  for i in range(8):
   t=881565000+i;s=source('Boff',t,i,pplan);k=dict(IARC.make_key(t,s['A']),kind='IRREG',irreg=True,guard=False);offrows.append(packet(s,k,cell,i,'B_controls_offdose')['row'])
 off=finalB(offrows,offplans,dict(complete=True,powered=True));mutants.append(dict(fault='plan_off_dose',label=off['label'],graded={c:off['tests'][c]['graded']for c in ['SUM_F','RUN_F']},pass_=off['label']=='ANATOMY_NOT_MATCHED'and all(not off['tests'][c]['graded']for c in ['SUM_F','RUN_F'])))
 from pretext881 import execute
 from reuse881 import SB871
 add('search_reads_text',caught(lambda:execute(SB871.generate,881567000,0),'PRETEXT_SOURCE_READ'))
 write(G/'cipher_canary.json',packets[0]['S']);add('search_reads_ciphertext',caught(lambda:execute(read,G/'cipher_canary.json'),'PRETEXT_FILE_READ'))
 p=read(G/'plans'/'RUN_F_0.json');m=next(m for m in p['anatomy']['units']if m['length']>=3);removed=m['sites'][1];p['sites'].remove(removed);m['sites'].remove(removed);add('split_run_move',caught(lambda:verify(p),'SPLIT_RUN'))
 from plans881 import summary_candidates
 leaked=dict(read(D/'B_PLANS.json')['summary'],pair=[0,1],clock=30);add('Eye_pair_into_SUM',caught(lambda:summary_candidates(leaked,random.Random(881)),'SUM_INPUT_LEAK'))
 errors=caught(lambda:finalB(offrows,offplans,dict(complete=True,powered=True,grade_unmatched=True)),'GRADED_NOT_MATCHED');add('grading_NOT_MATCHED',errors)
 p=copy.deepcopy(max(packets,key=lambda p:p['row']['closures']));p['row']['closures']=min(3,p['row']['closures']);add('capped_closure_counter',audit(p))
 real=[r for r in rows if r['cell']=='REAL'];errors=caught(lambda:half_test(real,real,'REAL'),'SELF_REFERENCE');add('REAL_rate_compared_with_itself',errors)
 with(G/'B_control_packets.jsonl').open('w')as f:
  for p in packets:f.write(canon(p)+'\n')
 passed=all(m['pass_']for m in mutants);write(D/'B_CONTROLS.json',dict(passed=passed,clean_packets=len(packets),mutants=mutants,seconds=time.monotonic()-tic));checkpoint('B_controls_complete',passed=passed,seconds=time.monotonic()-tic);assert passed
if __name__=='__main__':controlsA()if sys.argv[1]=='A'else controlsB()
