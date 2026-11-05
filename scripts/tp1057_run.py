"""Search IO boundary: ciphertext, public equalities, allowed cribs and caps only."""
from tp1057_common import *
import struct

def opening_pairs(ct):
 off=[sum(map(len,ct[:b]))for b in range(len(ct))];pairs=[]
 for i,j in itertools.combinations(range(len(ct)),2):
  for t in range(lcp(ct[i],ct[j])):pairs.append([off[i]+t,off[j]+t])
 return pairs

def score_order(ct):
 data=(G/'tables/A4_A27.logs').read_bytes();logs=struct.unpack('<'+str(len(data)//8)+'d',data);h=[0]*65
 for row,cut in zip(ct,OPEN):
  last={}
  for t,y in enumerate(row):
   if t<cut:continue
   if y in last:h[min(64,t-last[y]-1)]+=1
   last[y]=t
 scores=[sum(logs[r*65+g]*h[g]for g in range(65))for r in range(729)]
 return sorted(range(729),key=lambda r:(-scores[r],r)),scores

def encode(p,mode=0,pairs=(),opens=(),order=(),arm=2):
 v=[p['n'],p['a'],len(p['ct']),p['cap'],p.get('limit',1),p.get('enumerate_unused',0),arm,p['seed'],0]
 for d in p.get('dom',[list(range(p['a'])),list(range(p['a'])),[0],[0]]):v += [len(d),*d]
 v+=p.get('q',[-1]*p['n'])
 for c,r in zip(p['ct'],p['cr']):v += [len(c),len(r),*c,*r]
 base=' '.join(map(str,v))+'\n'
 extra=[mode,len(pairs),*sum([list(z)for z in pairs],[]),len(opens),*sum([list(z)for z in opens],[]),len(order),*order]
 return base,' '.join(map(str,extra))+'\n'

def native(name,p,mode=0,pairs=(),opens=(),order=(),arm=2,legacy=False,actions=None,model=None):
 ip=G/f'inputs/{name}.in';op=G/f'outputs/{name}.jsonl';ep=G/f'outputs/{name}.err';assert not ip.exists()and not op.exists(),('no repeat calls',name)
 base,extra=encode(p,mode,pairs,opens,order,arm);ip.write_text(base+(''if legacy else extra));binary=locate('results/hybrid_naming_1019_20261104/generated/batch_engine')if legacy else G/'engine'
 args=[str(binary),str(actions or G/'tables/A27.actions'),str(model if model is not None else G/'tables/A27_order5.bin')]
 start=time.monotonic()
 with ip.open()as fi,op.open('w')as fo,ep.open('w')as fe:subprocess.run(args,stdin=fi,stdout=fo,stderr=fe,check=True,timeout=p['cap']+25)
 rows=[json.loads(z)for z in op.read_text().splitlines()];assert rows[-1]['type']=='summary'
 result=dict(name=name,input=pin(ip),output=pin(op),stderr=pin(ep),wall_seconds=time.monotonic()-start,cap=p['cap'],summary=rows[-1],emissions=sum(z['type']=='witness'for z in rows),mode=mode,arm=arm,legacy=legacy)
 with(G/'NATIVE_CALLS1057.jsonl').open('a')as f:f.write(canon(result)+'\n')
 print(name,rows[-1]['status'],result['emissions'],round(result['wall_seconds'],3),flush=True)
 return result,rows

def portfolio(name,p,mode,pairs,order):
 stages=[];opens=opening_pairs(p['ct'])
 for label,arm,share in [('anneal',2,.2),('lds',1,.8)]:
  z,rows=native(name+'_'+label,dict(p,cap=300*share),mode,pairs,opens,order,arm);stages.append(z)
  if z['emissions']or z['summary']['status']=='EMPTY':break
 return stages
