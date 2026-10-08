import json, random, pathlib
ROOT=pathlib.Path(__file__).resolve().parent
N=83; LENGTHS=[98,102,117,101,136,123,118,119]

def enc(deck,k,rs):
 d=deck[:];out=[]
 for r in rs:
  c=d[r];out.append(c);d.pop(r);d.insert(k,c)
 return out

def positive(m,seed):
 g=random.Random(seed);deck=list(range(N));g.shuffle(deck);pal=[0,82]+g.sample(range(1,82),m-2); ranks=[]
 for j,n in enumerate(LENGTHS):
  rr=[g.choice(pal) for _ in range(n)]
  if j==0:rr[:m]=pal[:]
  ranks.append(rr)
 bodies=[enc(deck,41,rr) for rr in ranks]
 return {'kind':'positive','seed':seed,'N':N,'body_lengths':LENGTHS,'m':m,'k':41,'deck':deck,'palette':pal,'rank_traces':ranks,'bodies':bodies}
def null(m,seed):
 g=random.Random(seed);return {'kind':'iid_uniform_label_null','seed':seed,'N':N,'body_lengths':LENGTHS,'m':m,'bodies':[[g.randrange(N) for _ in range(n)] for n in LENGTHS]}
cs=[positive(20,2026100811),null(20,2026100812),positive(26,2026100813),null(26,2026100814)]
for i,c in enumerate(cs):
 c['total_events']=sum(map(len,c['bodies']));c['coverage']=len({z for b in c['bodies'] for z in b});c['body_coverage']=[len(set(b)) for b in c['bodies']]
 (ROOT/f'truth_case_{i:02}.json').write_text(json.dumps(c,separators=(',',':'))+'\n')
 with (ROOT/f'input_case_{i:02}.txt').open('w') as f:
  f.write(f"{N} {len(LENGTHS)} {c['m']}\n")
  for b in c['bodies']:f.write(f'{len(b)} '+' '.join(map(str,b))+'\n')
 print(i,c['kind'],c['m'],c['total_events'],c['coverage'],c['body_coverage'])
