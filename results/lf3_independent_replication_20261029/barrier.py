"""Real closed-record barrier; fixture namespace only, never science draws."""
import json,copy,time,hashlib
from pathlib import Path
from clock import checkpoint
from pipeline import *
from detector import packet_direct,oracle
from returns import tests as return_tests
from machine import tests as machine_tests

def test():
 checkpoint('barrier_begin',reserve=900);tic=time.monotonic();trial=334000002
 path=G/'barrier6_closed.jsonl';groups=[generate(trial)];export(groups,path)
 initial={'records':6,'closed':filepin(path),'inference_started':False};(G/'barrier6_seal.json').write_bytes(canon(initial));(G/'barrier6_initial_report.json').write_bytes(canon({'status':'SEALED_BEFORE_INFERENCE','closed':initial['closed'],'fixture_only':True}))
 rows=validate(path,[trial]);raw=path.read_bytes();S=rows[0]['S'];direct=packet_direct(S);assert direct==rows[0]['H']
 for h in direct:
  x=S[h['i']][h['start']:h['end']];y=S[h['j']][h['other_start']:h['other_end']]
  assert oracle(x,y) and all(dict(h['arrows'])[a]==b for a,b in zip(x,y))
 # Full nine-body carrier, three distinct run keys after the same positive prefix.
 bits=[1]*2+[0]+[1]*13+[0]+[1]*17+[0]*35
 a=[0]*(25+len(bits));b=[0]*24+[1]+[0 if z else 1 for z in bits]
 nine=[a,b]+[[k]*len(a) for k in range(2,9)];q=count(nine)
 assert {'2','13','17'}<=set(q['run_histogram']);assert json.loads(canon(q))==q
 assert C.structure_count(nine,[])['closure_status']=='EXACT'
 assert C.structure_count(S,direct,node_cap=0)['closure_status']=='UNKNOWN'
 empty=marginals([0]*64,[1]*64);assert empty==[None]*4
 zz=[0]*64;zz[0]=zz[4]=1;assert marginals(zz,[1]*64)[3]=='+inf'
 zz[16]=1;assert isinstance(marginals(zz,[1]*64)[3],float)
 # Same production finalizer must reject even rehashed semantic corruptions.
 base=[json.loads(line) for line in raw.splitlines()];mutations={}
 def reject(name,edit):
  data=copy.deepcopy(base);edit(data)
  for v in data:v['sha256']=sha(v['row'])
  f=G/('barrier6_mutation_'+name+'.jsonl');f.write_bytes(b''.join(canon(v)+b'\n' for v in data))
  try:validate(f,[trial])
  except (AssertionError,ValueError,KeyError,IndexError):mutations[name]=True
  else:raise AssertionError('accepted '+name)
 reject('missing',lambda r:r.pop())
 reject('duplicate',lambda r:r.append(copy.deepcopy(r[0])))
 reject('key',lambda r:r[0]['row']['key']['deck'].reverse())
 reject('seed',lambda r:r[0]['row'].__setitem__('trial',334000003))
 reject('lag_shift',lambda r:r[0]['row']['measurement']['return']['hits'].__setitem__(0,r[0]['row']['measurement']['return']['hits'][0]+1))
 reject('count_changed',lambda r:r[0]['row']['measurement']['scalars'].__setitem__('b',r[0]['row']['measurement']['scalars']['b']+1))
 reject('history',lambda r:r[0]['row'].__setitem__('S',r[1]['row']['S']))
 def guard_off(r):
  z=r[0]['row'];k=z['key'];z['S']=[machine(k['deck'],k['read'],k['actions'],pt,guard=False)[0] for pt in z['pt']]
 reject('guard_off',guard_off)
 def wrong_update(r):
  z=r[0]['row'];k=z['key'];bad=k['actions'][::-1];z['S']=[machine(k['deck'],k['read'],bad,pt)[0] for pt in z['pt']]
 reject('wrong_update',wrong_update)
 def wrong_order(r):
  z=r[0]['row'];k=z['key'];A=len(k['read']);seqs=[]
  for pt in z['pt']:
   deck=k['deck'][:];h=[0,0];last=None;out=[]
   for a in pt:
    deck=[deck[q] for q in k['actions'][a]]
    bank=[deck[q] for q in k['read']]
    if last in bank:bank[bank.index(last)]=deck[next(q for q in range(len(deck)) if q not in k['read'])]
    last=bank[(sum(h)-a)%A];out.append(last);h=[h[1],a]
   seqs.append(out)
  z['S']=seqs
 reject('wrong_order',wrong_order)
 reject('protected',lambda r:r[3]['row']['S'][0].__setitem__(0,(r[3]['row']['S'][0][0]+1)%83))
 result=finalize(path,[trial]);assert result['decision']['verdict']=='DOES_NOT_REPLICATE';assert path.read_bytes()==raw
 # Persisted, synthetic decision injections, downstream of a validated closed carrier.
 # They exercise reporting only; they do not claim physical LF3 power.
 sample=result['cells']['LF3/original/pooled'];good=dict(sample,floors={k:7 for k in C.FLOORS},doubles=0,unknown_closure=0,coverage_count=10)
 scenarios={'success':({'missing':0,'p':.001},good,'complete','REPLICATES'), 'failure':({'missing':0,'p':.5},good,'complete','DOES_NOT_REPLICATE'), 'undefined':({'missing':1,'p':1},good,'complete','DOES_NOT_REPLICATE'), 'capped':({'missing':0,'p':.001},good,'capped','CAPPED')}
 outcomes={}
 for name,(sg,cell,status,expected) in scenarios.items():
  carrier={'validated_closed_sha256':initial['closed']['sha256'],'injected_signs':sg,'injected_cell':cell,'status':status}
  cf=G/('barrier6_report_'+name+'.json');cf.write_bytes(canon(carrier));reloaded=json.loads(cf.read_bytes());decision=decide(reloaded['injected_signs'],reloaded['injected_cell'],reloaded['status']);assert decision['verdict']==expected
  (G/('barrier6_report_'+name+'_output.json')).write_bytes(canon(decision));outcomes[name]=decision['verdict']
 # Shift eight equalities from lag 1..8 to lag 9..16 in a nine-body fixture.
 def carrier(bits):
  a=[0]*90;b=[0]*24+[1]+[0 if z else 1 for z in bits]+[1]*(65-len(bits));return [a,b]+[[i]*90 for i in range(2,9)]
 early=count(carrier([1]*8+[0]*8));late=count(carrier([0]*8+[1]*8));assert Fraction(*late['E8'])<Fraction(*early['E8'])
 late_shift={'early_E8':early['E8'],'late_E8':late['E8'],'scope':'counting sensitivity only, not physical LF3 power'}
 # Reconstruct the exact original closed stream from fresh source and null seed.
 again=G/'barrier6_regen.jsonl';export([generate(trial)],again);assert again.read_bytes()==raw;validate(again,[trial]);recon=report(validate(again,[trial]));assert canon(result)==canon(recon)
 record={'fixture_trial':trial,'records':len(rows),'detector_spans_brute':len(direct),'return_fixtures':return_tests(),'machine_fixtures':machine_tests(),'full_nine_histogram':q['run_histogram'],'finite_undefined_infinite_ratios':True,'graph_no_opportunity_and_unknown':True,'mutations_rejected':mutations,'report_scenarios':outcomes,'late_shift':late_shift,'regeneration_bytes_equal':True,'reconstructed_report_equal':True,'actual_fixture_verdict':result['decision']['verdict'],'seconds':time.monotonic()-tic,'seal':initial}
 (O/'BARRIER.json').write_text(json.dumps(record,indent=2)+'\n');checkpoint('barrier_complete',reserve=900);return record
if __name__=='__main__':print(json.dumps(test(),indent=2))
