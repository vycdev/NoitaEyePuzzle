import sys;sys.dont_write_bytecode=True
from cl1035_common import *
def call(name,p,arm=4,seed=1031300000,model=True,repair=True,binary=None):
 ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');ip.write_text(encode(p));began=time.monotonic()
 with ip.open()as fi,op.open('w')as fo:subprocess.run([str(binary or G/'portfolio'),str(arm),str(H13/f'generated/models/A{p["a"]}_order5.bin')if model else'-',str(seed),str(int(repair))],stdin=fi,stdout=fo,check=True,timeout=p['cap']+30)
 rows=[json.loads(x)for x in op.read_text().splitlines()];s=rows[-1];roots=next(x['portfolio_roots']for x in rows if x.get('root_record'));out=[x for x in rows if 'w'in x]
 s.update(name=name,binary=pin(binary or G/'portfolio'),repair=repair,arm=arm,seed=seed,input=pin(ip),output=pin(op),wall_seconds=time.monotonic()-began,cap=p['cap'],survivor_count=len(roots),root_stats=roots)
 with(G/'CALLS1035.jsonl').open('a')as f:f.write(json.dumps(s)+'\n')
 for h in out:
  text=decode(p['ct'],h['w'],h['q'],p['n'],p['a']);assert text==h['text']and encrypt(text,h['w'],h['q'],p['n'],p['a'])==p['ct'];assert all(t[:len(c)]==c for t,c in zip(text,p['cr']))
 return out,s

def census(name,p):
 ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');p=dict(p,cap=60,limit=1000000);ip.write_text(encode(p));began=time.monotonic()
 with ip.open()as fi,op.open('w')as fo:subprocess.run([str(G/'root_engine'),'2','-'],stdin=fi,stdout=fo,check=True,timeout=80)
 rows=[json.loads(v)for v in op.read_text().splitlines()];assert len(rows)==1;s=rows[0]
 assert s['status']=='ROOT_CENSUS'and s['words']==math.prod(map(len,p['dom']))and s['hits']==s['language_evaluations']==0
 x=dict(name=name,input=pin(ip),output=pin(op),summary=s,wall_seconds=time.monotonic()-began)
 with(G/'CENSUS_CALLS1035.jsonl').open('a')as f:f.write(json.dumps(x)+'\n')
 return x

def exposed(i):
 prior=ROOT/'results/cl_census_anneal_1030_20261104/generated'
 if i<2:
  p=read(prior/f'full_positive{i}_packet.json');answer=prior/f'answers/full_positive{i}.json'
 else:
  p=historical(H981/f'inputs/ladder2_{i-2}_plant.in');answer=H981/f'answers/ladder2_{i-2}.json'
 p.update(dom=[list(range(27))for _ in range(4)],q=[-1]*83,fault=0,skip=-1,limit=1)
 return p,answer

def truth(path):
 a=read(path);return a.get('text',a.get('source',{}).get('plaintext'))
def grade(c):
 p=read(c['packet']['path']);ans=truth(Path(c['answer']));out=[json.loads(v)for v in Path(c['summary']['output']['path']).read_text().splitlines()if '"w"'in v];correct=0
 for h in out:
  assert sorted(h['q'])==list(range(p['n']))and all(v in p['dom'][j]for j,v in enumerate(h['w']))
  text=decode(p['ct'],h['w'],h['q'],p['n'],p['a']);assert text==h['text']and encrypt(text,h['w'],h['q'],p['n'],p['a'])==p['ct']
  correct=max(correct,sum(a==b for x,y in zip(text,ans)for a,b in zip(x,y)))
 total=sum(map(len,p['ct']));return dict(**c,correct=correct,total=total,passed=bool(out)and correct>=math.ceil(.98*total),exact=correct==total,emissions=len(out),equivalence_certificate='legal complete key and independent exact full-ciphertext physical re-encryption'if out else None)
