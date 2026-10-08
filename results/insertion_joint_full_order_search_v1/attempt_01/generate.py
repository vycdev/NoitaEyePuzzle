import json, random, pathlib
ROOT=pathlib.Path(__file__).resolve().parent
N=83; B=8; L=914

def enc(d,k,rs):
 d=d[:];o=[]
 for r in rs:
  c=d[r];o.append(c);d.pop(r);d.insert(k,c)
 return o

def pos(m,seed):
 g=random.Random(seed);d=list(range(N));g.shuffle(d);p=[0,N-1]+g.sample(list(range(1,N-1)),m-2); bodies=[];tr=[]
 for b in range(B):
  rs=[g.choice(p) for _ in range(L)]
  if b==0:rs[:m]=p[:]
  tr.append(rs);bodies.append(enc(d,41,rs))
 return dict(kind='positive',N=N,body_count=B,body_length=L,m=m,k=41,deck=d,palette=p,rank_traces=tr,bodies=bodies,seed=seed)
def null(seed):
 g=random.Random(seed);return dict(kind='iid_null',N=N,body_count=B,body_length=L,m=20,bodies=[[g.randrange(N) for _ in range(L)] for _ in range(B)],seed=seed)
cs=[pos(20,2026100801),null(2026100802),pos(26,2026100803),null(2026100804)]
for i,c in enumerate(cs):
 c['coverage']=len(set(sum(c['bodies'],[])));c['body_coverage']=[len(set(b)) for b in c['bodies']]
 (ROOT/f'case_{i:02}.json').write_text(json.dumps(c,separators=(',',':'))+'\n')
 with (ROOT/f'case_{i:02}.txt').open('w') as f:
  f.write(f"{N} {B} {L} {c['m']}\n")
  for b in c['bodies']: f.write(' '.join(map(str,b))+'\n')
 print(i,c['kind'],c['m'],c['coverage'],c['body_coverage'])
