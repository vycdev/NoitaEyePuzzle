import json,pathlib,collections,datetime,sys
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'
sys.dont_write_bytecode=True
from second523 import verify

def states(k,pt):
 if k['id']=='K0':d=k['deck'][:]
 else:
  d=[]
  for j,g in enumerate(k['voices']):d.extend(k['D'][g['offset']+p] for p in g['mul'][k['initial'][j]])
 out=[]
 for a in pt:out.append(d);d=[d[x] for x in k['actions'][a]]
 return out
def cov(a,b):
 r=[None]*83
 for x,y in zip(a,b):r[x]=y
 return r
def audit(q):
 k=q['key'];P=q['pt'];S=q['S'];ss=[states(k,p) for p in P];b=[0]*83
 if k['id']!='K0':
  for j,g in enumerate(k['voices']):
   for x in range(g['n']):b[k['D'][g['offset']+x]]=j
 total=collections.Counter()
 for h,detail in zip(q['H'],q['details']):
  c0=cov(ss[h['i']][h['start']],ss[h['j']][h['other_start']]);w=set();local=set();whole=True
  for r in range(h['length']):
   i=h['start']+r;j=h['other_start']+r;x=S[h['i']][i];y=S[h['j']][j]
   if P[h['i']][i]!=P[h['j']][j]:whole=False;continue
   c=cov(ss[h['i']][i],ss[h['j']][j]);assert c[x]==y;local.add((x,y))
   if c==c0:w.add((x,y))
  assert detail['whole_common_plaintext']==whole
  for (x,y),z in zip(h['arrows'],detail['edges']):
   guarantee=c0[x]==y and (x,y) in w; cross=b[x]!=b[y]; loc=(x,y) in local
   assert z=={'x':x,'y':y,'guaranteed':guarantee,'cross_block':cross,'equal_input_witness':loc};assert not (cross and guarantee)
   total['arrows']+=1;total['guaranteed']+=guarantee;total['uncertified']+=not guarantee;total['local_equal']+=loc;total['cross']+=cross
 return total
if __name__=='__main__':
 print(datetime.datetime.now(datetime.timezone.utc).isoformat(),flush=True);out={}
 for stage in ['pilot','main']:
  qs=[json.loads(x) for x in (G/stage/'packets.jsonl').read_text().splitlines()];c=collections.Counter();chars=0
  for q in qs:c.update(audit(q));chars+=verify(q)
  out[stage]={'carriers':len(qs),'characters_verified':chars,'arrow_classifications':dict(c)}
 (D/'CLASSIFICATION_AUDIT.json').write_text(json.dumps({'status':'PASS','method':'independent physical deck and starting covariance, every arrow and carrier','stages':out},sort_keys=True,indent=2)+'\n')
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':'physical_classification_checkpoint','utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')
