"""Exact984 CL input wrapper; consumer bytes and cap60 unchanged."""
from m74g_1014_common import *
from m74g_1014_physical import replay
SW=[24,24,24,5,9,5,40,40,40]
def call(name,ct,entry,A=27):
 assert A==27;check_new(60)
 crib=[[ALPH[A].index(c)for c in s]for s in entry['prefixes']];assert list(map(len,crib))==SW
 args=[83,27,9,27,60,100000,0,0,-1]
 for _ in range(4):args +=[27]+list(range(27))
 args +=[-1]*83
 for b,c in zip(ct,crib):args +=[len(b),len(c)]+b+c
 ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');expected=' '.join(map(str,args))+'\n';t=time.monotonic();resumed=ip.exists()or op.exists()
 if resumed:
  assert ip.exists()and op.exists()and ip.read_text()==expected
 else:
  ip.write_text(expected)
  with ip.open()as fi,op.open('w')as fo:subprocess.run([str(G/'CL_engine')],stdin=fi,stdout=fo,check=True,timeout=90)
 rows=[json.loads(s)for s in op.read_text().splitlines()];s=rows[-1];hs=rows[:-1];assert s['hits']==len(hs)
 if s['exhaustive']:assert s['words']==27**4
 s.update(name=name,A=A,model='CL',entry=entry['id'],family=entry.get('family'),kind=entry['kind'],cap=60,input_sha256=sha(ip),output_sha256=sha(op),wall_seconds=max(s['seconds'],op.stat().st_mtime-ip.stat().st_mtime)if resumed else time.monotonic()-t,resumed_saved_output=resumed,domain=27**4)
 old=next((json.loads(x)for x in(G/'CALLS1014.jsonl').read_text().splitlines()if json.loads(x)['name']==name),None)
 if old is None:append(G/'CALLS1014.jsonl',s)
 else:s=old
 for h in hs:
  assert replay('CL',h['w'],h['q'],h['text'],ct,A)==1027
  assert all(b[:len(c)]==c for b,c in zip(h['text'],crib))
 return s,hs,[s]
