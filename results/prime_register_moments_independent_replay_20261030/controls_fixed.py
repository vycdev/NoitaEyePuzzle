import random,subprocess,json
from pathlib import Path
from replay import HERE,clock,save,trace,compose,inv,action
from pipeline_fixed import CEL,keyfile,fixture,G
clock('corrected_control_start')
# A literal source contains the reported later divergence after K=1.
r=random.Random(528);s=[r.randrange(27)+1 for _ in range(420)];p,q=30,210;context=list(range(11,21));s[p-10:p]=context;s[q-10:q]=context
s[p:p+4]=[1,1,1,1];s[q:q+4]=[5,1,2,1];s=bytes(s);(G/'witness_source.bin').write_bytes(s)
c=CEL[0];keyfile([c],G/'witness.key');subprocess.run([str(G/'census_fixed'),str(G/'witness_source.bin'),str(G/'witness.key'),str(G/'witness_result.json')],check=True);z=json.loads((G/'witness_result.json').read_text());pairs=[];hist=[0]*129;N=[0]*32;B=[0]*32;updates=list(zip([c['alpha']]*c['A'],c['beta']))
for i in range(10,len(s)-128):
 for j in range(i+1,len(s)-128):
  if s[i-10:i]!=s[j-10:j] or s[i]==s[j]:continue
  pairs.append((i,j));k=1
  while k<128 and s[i+k]!=s[j+k]:k+=1
  hist[k]+=1;x=[v-1 for v in s[i:i+33]];y=[v-1 for v in s[j:j+33]];a,_=trace(c['read'],updates,x,y);b,_=trace(c['read'],updates,x,y[:k]+x[k:]);
  for t in range(32):N[t]+=a[t+1];B[t]+=b[t+1]
assert (p,q) in pairs and z['pairs']==len(pairs) and z['histogram']==hist and z['keys'][0]=={'natural':N,'absorbed':B}
assert B[2]!=N[2], (B,N)
# The deliberately reversed update orientation fails on an explicit noncommuting pair.
h=(2,3);j=(3,4);d=(4,5);correct=compose(compose(inv(h,7),d,7),j,7);wrong=compose(compose(inv(j,7),d,7),h,7);assert correct!=wrong
f=fixture();save(HERE/'CONTROLS_CORRECTED.json',{'status':'PASS','witness_pairs':pairs,'lag3_natural':N[2],'lag3_absorbed':B[2],'orientation_correct':correct,'orientation_wrong':wrong,'additional_serialized_fixture':f});clock('corrected_control_checkpoint');print(json.dumps({'pairs':len(pairs),'natural_lag3':N[2],'absorbed_lag3':B[2],'orientation':(correct,wrong)}))
