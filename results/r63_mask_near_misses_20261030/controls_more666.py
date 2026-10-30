"""Additional pre-pilot literal, mutant, full allocation and consumer controls."""
import time,json,collections,itertools,pathlib
import census666 as c
import consumer666 as independent

def main():
 c.stamp('additional_controls_before');t=time.monotonic()
 # Standalone generalized direct/interval analogue, enumerate every pair of binary strings at n<=5.
 analogues=0
 for n in range(6):
  for a in itertools.product((0,1),repeat=n):
   for b in itertools.product((0,1),repeat=n):
    v=tuple(x==y for x,y in zip(a,b)); runs=[]; last=None
    for i in range(n):
     e=a[i]==b[i]
     if e!=last:runs.append([i,i+1,e]);last=e
     else:runs[-1][1]=i+1
    rebuilt=tuple(run[2] for run in runs for _ in range(run[0],run[1]));assert rebuilt==v;analogues+=1
 # Actual mutant outputs, checked against the production result, with 50-position no-double fixture.
 target=c.TARGET;bits=target+'0'; s=c.fixture(bits);assert all(all(x!=y for x,y in zip(body,body[1:])) for body in s)
 s[2]=s[0][:]; correct=c.direct(s);assert correct['distance']==0
 mutants={}
 mutants['wrong_index']=''.join('1' if s[0][(i+1)%49]==s[1][i] else '0' for i in range(49))
 mutants['shifted_window']=''.join('1' if s[0][i+1]==s[1][i+1] else '0' for i in range(49))
 mutants['wrong_role']=''.join('1' if s[0][i]==s[2][i] else '0' for i in range(49))
 mutants['inverse_convention']=''.join('0' if x=='1' else '1' for x in correct['bits'])
 for name,bad in mutants.items():assert bad!=correct['bits'],name
 fault=c.fixture(target[:28]+'0'+target[29:]); observed=c.direct(fault); assert observed['distance']==1
 assert sum(observed['signature'][:2]+observed['signature'][3:])!=observed['distance'] # omitted third segment
 # A best-pair mutant substitutes a perfect E1/E2 despite E1/W1 being faulty.
 fault[2]=c.fixture(target)[1];candidate=min((c.direct([fault[0],fault[j]]) for j in (1,2)),key=lambda x:x['distance']); assert candidate['distance']==0 and candidate!=observed
 for i in (23,24,27,28,31,32,35,36,48):
  flipped=target[:i]+('0' if target[i]=='1' else '1')+target[i+1:];q=c.direct(c.fixture(flipped));assert q['distance']==1 and q['bits']==flipped and q==c.interval(c.fixture(flipped))
 # Production path consumes complete nine-body fixtures for all allocated identities.
 before=[];after=[]
 for arm,n in zip(c.ORDER,c.COUNTS):
  for trial in range(n):
   base={'id':arm,'trial':trial,'language':'en' if trial%2==0 else 'fi','book':{'id':trial%9}}
   for rows,bits in ((before,target),(after,target[:28]+'0'+target[29:])):
    p={**base,'S':c.fixture(bits)};rows.append(c.packrow(p,{'group_corner':trial%3==0}))
 for name,rs in (('instrument_before',before),('instrument_shift',after)):
  c.rows_unique(rs);path=c.G/(name+'.jsonl');c.dump_rows(path,rs);z=c.output(list(c.lines(path)),c.G/name)
  for arm,n in zip(c.ORDER,c.COUNTS):
   v=z['all']['all'][arm];assert v['attempted']==n and v['distance_hist']==({'0':n} if name.endswith('before') else {'1':n});assert v['segments'][2]['exact']==(n if name.endswith('before') else 0)
  independent.main(path,c.G/name,c.G/(name+'_independent'))
 # Actual serialized empty, missing and duplicate paths.
 c.dump_rows(c.G/'edge_scans.jsonl',[{'id':'K0','trial':0,'language':'en','book':1,'corner':False,'scan':None}]);e=c.output(list(c.lines(c.G/'edge_scans.jsonl')),c.G/'edge');v=e['all']['all']['K0'];assert (v['attempted'],v['defined'],v['undefined'])==(1,0,1) and v['prefixes'][0]['conditional_denominator']==0
 independent.main(c.G/'edge_scans.jsonl',c.G/'edge',c.G/'edge_independent')
 assert c.output([],c.G/'empty')==c.aggregate([])
 try:c.output(before+[before[0]],c.G/'duplicate');raise AssertionError('duplicate accepted')
 except ValueError:pass
 c.write(c.D/'ADDITIONAL_CONTROLS.json',{'status':'PASS','analogue_pairs':analogues,'literal_faults':49,'boundary_positions':[23,24,27,28,31,32,35,36,48],'mutants_rejected':list(mutants)+['omitted_mismatch','best_pair'],'instrument':'full allocation exact target versus segment 3 one-bit shift, 16384 rows each, each arm exact count n to 0 and distance 0 to 1','serialized_missing_empty_duplicate':'PASS','independent_consumer':'full allocation and missing paths','seconds':time.monotonic()-t})
 c.stamp('additional_controls_checkpoint')
if __name__=='__main__':main()
