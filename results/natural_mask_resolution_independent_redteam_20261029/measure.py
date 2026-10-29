"""Serialized production counter path; source/physical checks are separate barriers."""
import sys,json,itertools,pathlib
from counters import direct,stream
ARMS=('TB3','FA16','SR12','LF4'); CELLS=tuple(f'L{l}Q{q}' for l in (8,24,48) for q in (0,1,2))
LENGTHS=[98,102,117,101,136,123,118,119,113]
def measure(packet, fn):
 s=packet['S']; assert len(s)==9 and [len(x) for x in s]==LENGTHS
 assert all(all(x[t]!=x[t-1] for t in range(1,len(x))) for x in s), 'adjacent double'
 out=[]
 for i,j in itertools.combinations(range(9),2):
  z=fn(s[i],s[j]);out.append({'trial':packet['trial'],'cell':packet['cell'],'arm':packet['id'],'language':packet['language'],'book':packet['book']['id'],'i':i,'j':j,**z})
 return out
def run(src,ids,dest):
 seen=set();expected={(n,c,a) for n in ids for c in CELLS for a in ARMS};paths=[dest/'pairs_direct.jsonl',dest/'pairs_stream.jsonl']
 with open(src) as inp,open(paths[0],'x') as x,open(paths[1],'x') as y:
  for line in inp:
   p=json.loads(line);key=(p['trial'],p['cell'],p['id']);assert key in expected and key not in seen,'missing/duplicate/unexpected packet';seen.add(key)
   one=measure(p,direct);two=measure(p,stream);assert one==two,'counter discrepancy'
   for a,b in zip(one,two):
    x.write(json.dumps(a,separators=(',',':'))+'\n');y.write(json.dumps(b,separators=(',',':'))+'\n')
 assert seen==expected,'missing packets'
if __name__=='__main__':
 ids=json.loads(pathlib.Path(sys.argv[2]).read_text());dest=pathlib.Path(sys.argv[3]);dest.mkdir(exist_ok=True);run(sys.argv[1],ids,dest)
