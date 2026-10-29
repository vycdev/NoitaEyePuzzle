"""Fresh serial generation: independent key sampling and physical encode."""
import json,random,sys,time,hashlib,copy
from core import Engine,seed,provenance
from source import build,tree,PREFIX

def key(trial,A):
 r=random.Random(seed('TC-key',trial));n=83;read=r.sample(range(n),A)
 outside=[x for x in range(n) if x not in read];f=read+r.sample(outside,41-A); fs=set(f);g=[x for x in range(n) if x not in fs]
 favorites=r.sample(range(n),41);other=[x for x in range(n) if x not in set(favorites)]
 deck=[0]*n
 for x,y in zip(r.sample(f,len(f)),favorites):deck[x]=y
 for x,y in zip(r.sample(g,len(g)),other):deck[x]=y
 S=list(range(n))
 for x,y in zip(f,r.sample(f,len(f))):S[x]=y
 for x,y in zip(g,r.sample(g,len(g))):S[x]=y
 for x,y in zip(r.sample(f,len(f)),r.sample(g,len(g))):
  if r.randrange(1000000000)<15673386:S[x],S[y]=S[y],S[x]
 actions=[];attempts=[]
 for a in range(A):
  for k in range(1,100001):
   T=list(range(n))
   for _ in range(16):
    x=r.randrange(n);cross=r.randrange(1000000000)<15673386
    dest=(g if x in fs else f) if cross else (f if x in fs else g)
    y=r.choice([q for q in dest if q!=x]);T[x],T[y]=T[y],T[x]
   U=[S[x] for x in T]
   if all(U[p]!=read[a] for p in read):break
  else:raise RuntimeError('key ejection failure')
  actions.append(U);attempts.append(k)
 return {'deck':deck,'read':read,'F':f,'N':g,'actions':actions,'attempts':attempts}

def group(record,stage):
 t=record['trial'];A=len(record['base']['alphabet']);k=key(t,A)
 pi=random.Random(seed('assignment-control',t)).sample(range(A),A)
 out=[]
 for level in ('S0','S1'):
  p=build(record,level);before,after=provenance([len(x) for x in p['pt']],p['events'],p['edits'])
  for mechanism in ('TB3','DP2','GX'):
   for control in (False,True):
    e=Engine(mechanism,k['deck'],k['read'],k['actions'],k['F'],k['N'],t,pi if control else None)
    ct=[]
    for pt in p['pt']:
     c,_=e.codec(pt);assert e.codec(c,True)[0]==pt
     assert all(x!=y for x,y in zip(c,c[1:]));ct.append(c)
    assert tree(ct)==PREFIX
    out.append({'trial':t,'stage':stage,'id':mechanism+'-'+level,'mechanism':mechanism,'source_level':level,'control':control,'language':'en' if t%9<3 else 'fi','book':p['book'],'S':ct,'pt':p['pt'],'key':k,'pi':pi if control else list(range(A)),'events':p['events'],'edits':p['edits'],'attempts':p['attempts'],'rejections':p['rejections'],'copy_before':before,'copy_tokens':after,'second_optional_count':p['second_optional_count']})
 return out

def main():
 stage,src,dst=sys.argv[1:];start=time.monotonic()
 with open(src) as f,open(dst,'x') as out:
  for line in f:
   rec=json.loads(line)
   for p in group(rec,stage):out.write(json.dumps(p,separators=(',',':'))+'\n')
   out.flush();print(json.dumps({'trial':rec['trial'],'elapsed':time.monotonic()-start}),file=sys.stderr,flush=True)
if __name__=='__main__':main()
