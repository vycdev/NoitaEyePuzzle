import json,random,copy
from pathlib import Path
import run,pipeline,block_null,detector_audit
O=Path(__file__).resolve().parent;G=O/'generated'
def main():
 run.clock('null_fault_start');r=random.Random(341000100);a=[]
 for t in range(run.LENGTHS[0]):
  v=r.randrange(12)
  while a and v==a[-1]:v=r.randrange(12)
  a.append(v)
 b=a[:24]+[x+20 for x in a[24:]]+[30,31,32,33];S=[a,b]
 for n in run.LENGTHS[2:]:
  s=[]
  while len(s)<n:
   v=r.randrange(83)
   if (not s and v==a[0]) or (s and s[-1]==v):continue
   s.append(v)
  S.append(s)
 g={'trial':341000100,'language':'en','family':'contiguous','book':1400,'arms':{a:{'S':S} for a in run.ARMS}};p=G/'block_fault_fixture.jsonl';pipeline.create([g],p,True);exp=[(341000100,a,c) for a in run.ARMS for c in (False,True)];pipeline.validate(p,exp);rec=[json.loads(x) for x in p.read_text().splitlines()];orig=next(x['row'] for x in rec if x['row']['arm']=='LF4' and not x['row']['control']);ix=next(i for i,x in enumerate(rec) if x['row']['arm']=='LF4' and x['row']['control']);null=rec[ix]['row'];fixed,block=block_null.masks(orig['S'],orig['H']);assert any(block)
 found=None
 for i in range(9):
  for j in sorted(block[i]-fixed[i]):
   for k in range(len(S[i])):
    if j==k or k in fixed[i] or null['S'][i][j]==null['S'][i][k]:continue
    T=copy.deepcopy(null['S']);T[i][j],T[i][k]=T[i][k],T[i][j]
    if any(x==y for x,y in zip(T[i],T[i][1:])):continue
    if all(T[h][t]==null['null_info']['permutation'][orig['S'][h][t]] for h in range(9) for t in block[h]):continue
    found=T;break
   if found:break
  if found:break
 assert found is not None
 q=copy.deepcopy(null);q['S']=found;q['H']=detector_audit.fast([found])[0];q['metrics']=pipeline.metrics(found,q['H']);rec[ix]=pipeline.seal(q);bad=G/'block_fault_bad.jsonl';bad.write_text(''.join(json.dumps(x)+'\n' for x in rec))
 try:pipeline.validate(bad,exp)
 except AssertionError:pass
 else:raise AssertionError('block-only corruption accepted')
 (O/'NULL_FAULT_CONTROL.json').write_text(json.dumps({'full_disk_finalizer_rejects_rehashed_histogram_preserving_block_only_corruption':True,'span_count':len(orig['H'])},indent=2)+'\n');run.clock('null_fault_checkpoint')
if __name__=='__main__':main()
