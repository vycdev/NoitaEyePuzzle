"""Owned IO wrapper for byte-pinned exact A4 consumer; unchanged search."""
from m74g_1014_common import *
from m74g_1014_physical import replay

def call(name,ct,entry,A,cap=60):
 check_new(cap)
 crib=[[ALPH[A].index(c)for c in s]for s in entry['prefixes']]
 assert list(map(len,crib))==SHAPE
 domains=[list(range(A)),list(range(A)),[0],[0]]
 args=[83,A,9,A,cap,1000,0,0,-1]
 for ds in domains:args +=[len(ds)]+ds
 args +=[-1]*83
 for body,c in zip(ct,crib):args +=[len(body),len(c)]+body+c
 ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');assert not ip.exists()and not op.exists()
 ip.write_text(' '.join(map(str,args))+'\n');start=time.monotonic()
 with ip.open()as fi,op.open('w')as fo:
  subprocess.run([str(G/f'engine{A}'),str(G/'tables'/('M61_A4'+('_A27'if A==27 else'')+'.actions'))],stdin=fi,stdout=fo,check=True,timeout=cap+30)
 rows=[json.loads(s)for s in op.read_text().splitlines()];summary=rows[-1];hs=rows[:-1];assert len(hs)==summary['hits']
 # Seal every output before inspecting any witness text or opening an answer.
 summary.update(name=name,A=A,entry=entry['id'],family=entry.get('family'),kind=entry['kind'],cap=cap,input_sha256=sha(ip),output_sha256=sha(op),wall_seconds=time.monotonic()-start)
 append(G/'CALLS1014.jsonl',summary)
 for h in hs:
  replay('M61_A4',h['w'],h['q'],h['text'],ct,A)
  assert all(t[:len(c)]==c for t,c in zip(h['text'],crib))
 return summary,hs

def ladder(name,ct,entry,A):
 summary,hits=call(name+'_r1',ct,entry,A,60);summaries=[summary]
 if summary['status']=='UNKNOWN':
  summary,hs=call(name+'_r2',ct,entry,A,600);summaries.append(summary)
  by={digest(h):h for h in hits+hs};hits=list(by.values())
 return summary,hits,summaries
