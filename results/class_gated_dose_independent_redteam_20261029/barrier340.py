#!/usr/bin/env python3
"""Pre-pilot fault and complete carrier serialization rehearsal."""
import copy,json,hashlib
from collections import Counter
import runner340 as R, physical340 as P, returns340 as T, measure340 as M

def reject(f):
 try:f()
 except (AssertionError,ValueError,KeyError,IndexError):return
 raise AssertionError('corruption accepted')

def null_parts(q,parent):
 Pm=q['null_receipt']['P'];assert sorted(Pm)==list(range(83))
 hist=all(Counter(a)==Counter(b) for a,b in zip(q['S'],parent['S']))
 openings=all(a[:n+1]==b[:n+1] for a,b,n in zip(q['S'],parent['S'],M.OPEN))
 block=all(q['S'][i][st+t]==Pm[parent['S'][i][st+t]] for h in parent['H'] for i,st in ((h['i'],h['start']),(h['j'],h['other_start'])) for t in range(h['length']))
 doubles=all(a!=b for row in q['S'] for a,b in zip(row,row[1:]))
 return dict(histogram=hist,opening=openings,block=block,no_doubles=doubles)

def make(mode,length):
 n=83;read=list(range(4));s=list(range(n))
 for i in read:s[i],s[i+4]=s[i+4],s[i]
 active=s[:];active[0],active[4]=active[4],active[0]
 k={'id':'CG8','deck':list(range(n)),'read':read,'actions':[s,s,s,active]}
 pt=[[1+i%2 for i in range(size)] for size in M.SIZES]
 pt[0][24]=0;pt[1][24]=1 if mode=='equal' else 3
 pt[1][25+length]=0
 ct=[P.forward(k,x)[0] for x in pt]
 return {'id':'CG8','trial':340000000,'pt':pt,'S':ct,'key':k,'H':[]}

def main():
 R.clock('barrier begin');D=R.G/'fixtures';ids=R.balanced(340000000,2);src=D/'packets.jsonl';rows=R.load(src,ids)
 # Round-trip actual exported nine-body fixture packets through production finalizer.
 R.process(src,ids,D/'reprocess');assert json.loads((D/'report.json').read_text())==json.loads((D/'reprocess/report.json').read_text())
 def save(name,rs):
  p=D/name;p.write_text(''.join(json.dumps(x)+'\n' for x in rs));return p
 reject(lambda:R.load(save('missing.jsonl',rows[:-1]),ids));reject(lambda:R.load(save('duplicate.jsonl',rows+[rows[0]]),ids))
 bad=copy.deepcopy(rows);bad[0]['S'][0][0]=(bad[0]['S'][0][0]+1)%83;sp=save('semantic_rehashed.jsonl',bad);sha=hashlib.sha256(sp.read_bytes()).hexdigest();reject(lambda:R.process(sp,ids,D/'reject_semantic'))
 bad=copy.deepcopy(rows);q=next(x for x in bad if x['id']=='CG8');q['key']['actions'][0]=q['key']['actions'][3];reject(lambda:R.process(save('wrong_dose.jsonl',bad),ids,D/'reject_dose'))
 # A changed-emission guard omission must be caught by physical replay.
 guard_tested=False
 for q0 in (x for x in rows if not x['control']):
  for i,(pt,ct) in enumerate(zip(q0['pt'],q0['S'])):
   trace=P.verify(q0['key'],pt,ct)
   for tick,state in enumerate(trace):
    if state['changed_emission']:
     wrong=ct[:];wrong[tick]=state['deck'][state['reader']];reject(lambda:P.verify(q0['key'],pt,wrong));guard_tested=True;break
   if guard_tested:break
  if guard_tested:break
 assert guard_tested
 original=next(q for q in rows if not q['control'] and q['H']);null=next(q for q in rows if q['trial']==original['trial'] and q['id']==original['id']+'_NULL');baseline=null_parts(null,original);assert all(baseline.values())
 # Swap two positions to preserve the histogram, deliberately changing protected content.
 protected={(i,st+t) for h in original['H'] for i,st in ((h['i'],h['start']),(h['j'],h['other_start'])) for t in range(h['length'])}
 swapped=None
 for i,t in sorted(protected):
  if t<=M.OPEN[i]:continue
  for u in range(M.OPEN[i]+1,len(null['S'][i])):
   if (i,u) not in protected and null['S'][i][t]!=null['S'][i][u]:swapped=(i,t,u);break
  if swapped:break
 assert swapped
 i,t,u=swapped;corrupt=copy.deepcopy(null);corrupt['S'][i][t],corrupt['S'][i][u]=corrupt['S'][i][u],corrupt['S'][i][t];block_fault=null_parts(corrupt,original);assert block_fault['histogram'] and not block_fault['block']
 corrupt=copy.deepcopy(null);corrupt['S'][i][u]=(corrupt['S'][i][u]+1)%83;hist_fault=null_parts(corrupt,original);assert not hist_fault['histogram']
 cases=[]
 for mode,length in [('equal',13),('unequal',17)]:
  q=make(mode,length);p=D/(mode+'.json');R.write(p,q);q=json.loads(p.read_text());trace,measured,r=R.carrier(q);span=next(s for s in r['long_spans'] if (s['i'],s['j'])==(0,1) and s['length']==length)
  support=[sum(x!=y for x,y in zip(trace[0][t]['deck'],trace[1][t]['deck'])) for t in range(span['start'],span['end'])];assert all((x==0)==(mode=='equal') for x in support)
  assert measured['run_histogram']==r['runs'];R.write(D/(mode+'_report.json'),{'score':measured,'span':span,'support':support});assert json.loads((D/(mode+'_report.json')).read_text())['span']==span
  broken=copy.deepcopy(q);broken['S'][1][span['start']+6]=(broken['S'][1][span['start']+6]+1)%83;reject(lambda:P.verify(broken['key'],broken['pt'][1],broken['S'][1]));assert not any(x['i']==0 and x['j']==1 and x['start']==span['start'] and x['length']==length for x in T.count(broken['S'])['long_spans'])
  witness={'last':trace[0][span['start']]['last'],'support':support[0]}
  def check_witness(w):
   if w['last']!=trace[0][span['start']]['last'] or w['support']!=support[0]:raise ValueError('invalid state receipt')
  check_witness(witness);badw=dict(witness,last=(witness['last']+1)%83);reject(lambda:check_witness(badw));badw=dict(witness,support=witness['support']+1);reject(lambda:check_witness(badw))
  assert mode=='equal' or any(trace[0][t]['deck']!=trace[1][t]['deck'] for t in range(span['start']+1))
  cases.append({'mode':mode,'length':length,'span':span,'support':support})
 receipt={'status':'PASS','fixture_groups':ids,'production_reprocess_equal':True,'missing_duplicate_semantic_dose_guard_rejected':True,'semantic_rehashed_sha256':sha,'null_baseline':baseline,'block_fault':block_fault,'histogram_fault':hist_fault,'physical_cases':cases}
 R.write(R.P/'BARRIER.json',receipt);R.clock('barrier checkpoint');print(json.dumps(receipt))
if __name__=='__main__':main()
