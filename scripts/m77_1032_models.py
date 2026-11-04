"""Two frozen physical puzzle rules and independent position replay."""
from m77_1032_common import *
MODELS=['PRETURN','RESERVEWEAVE']
def readers(a,n=83):return [3*i for i in range(a)]if a<=27 else[n*i//a for i in range(a)]
@functools.lru_cache(None)
def pull(model,n,a,x,k,letter):
 bank=list(range(0,2*a,2));rest=[p for p in range(n)if p not in bank];rs=readers(a,n);h=[-1]*n
 for c in range(a):h[rs[c]]=2*((c+k)%a)
 other=iter(p for p in range(n)if p not in h)
 for p in range(n):
  if h[p]<0:h[p]=next(other)
 hi=[h.index(p)for p in range(n)];b=(letter+k)%a;perm=list(range(n))
 if b:
  route=rest[::2]+rest[1::2]if model=='RESERVEWEAVE'else rest
  for group,shift in [(bank,b+x),(route,3*b+x)]:
   for j,p in enumerate(group):perm[p]=group[(j+shift)%len(group)]
 physical=[(perm[p]+1)%n for p in range(n)]if model=='PRETURN'else[perm[(p+1)%n]for p in range(n)]
 out=tuple(hi[physical[h[p]]]for p in range(n));assert sorted(out)==list(range(n));return out

def physical(model,n,a,w,q,text=None,ct=None,reset=True):
 """Move labelled cards forward; do not import or invert the pull adapter."""
 if sorted(q)!=list(range(n)):raise ValueError('nonbijective naming')
 if len(w)!=4 or w[2:]!=[0,0]or not all(type(v)is int and 0<=v<a for v in w[:2]):raise ValueError('illegal keyword')
 if (text is None)==(ct is None):raise ValueError('supply exactly one source')
 x,k=w[:2];rs=[2*((letter+k)%a)for letter in range(a)];chart=dict(zip(readers(a,n),rs));unused=iter(p for p in range(n)if p not in rs)
 for p in range(n):
  if p not in chart:chart[p]=next(unused)
 initial=[chart[p]for p in q];bank=[2*i for i in range(a)];reserve=[p for p in range(n)if p not in bank];moves=[]
 for letter in range(a):
  b=(letter+k)%a;back=list(range(n))
  if b:
   # Independently form the lacing by parity-filtering enumerated ranks.
   reserve_order=[p for rank,p in enumerate(reserve)if rank%2==0]+[p for rank,p in enumerate(reserve)if rank%2==1]if model=='RESERVEWEAVE'else reserve
   for group,shift in [(bank,b+x),(reserve_order,3*b+x)]:
    for rank,p in enumerate(group):back[p]=group[(rank-shift)%len(group)]
  moves.append([back[(p-1)%n]for p in range(n)]if model=='PRETURN'else[(back[p]-1)%n for p in range(n)])
 out=[];decoded=[];pos=initial[:]
 for j,body in enumerate(text if text is not None else ct):
  if reset or j==0:pos=initial[:]
  row=[];plain=[]
  for v in body:
   if text is None:
    if not 0<=v<n or pos[v]not in rs:raise ValueError('not at a reader')
    letter=rs.index(pos[v])
   else:
    letter=v
    if not 0<=letter<a:raise ValueError('outside alphabet')
   row.append(pos.index(rs[letter]));plain.append(letter);pos=[moves[letter][p]for p in pos]
  out.append(row);decoded.append(plain)
 return decoded,out

def decode(model,n,a,w,q,ct):
 rs=readers(a,n);acts=[pull(model,n,a,*w[:2],z)for z in range(a)];out=[]
 for body in ct:
  deck=list(range(n));pt=[]
  for g in body:
   candidates=[z for z,r in enumerate(rs)if deck[r]==q[g]]
   if not candidates:return None
   z=candidates[0];pt.append(z);deck=[deck[p]for p in acts[z]]
  out.append(pt)
 return out

def grade(model,a,ct,w,q,answer):
 try:
  text=decode(model,83,a,w,q,ct);assert text is not None
  pt,enc=physical(model,83,a,w,q,ct=ct);assert pt==text
  original=physical(model,83,a,answer['w'],answer['q'],text=answer['text'])[1]
  selected=physical(model,83,a,w,q,text=text)[1]
  diffs=[[j,i]for j,row in enumerate(text)for i,v in enumerate(row)if v!=answer['text'][j][i]]
  cert=enc==selected==original==ct;total=sum(map(len,ct));correct=total-len(diffs)
  return dict(correct=correct,total=total,residual=diffs,reencrypts=selected==ct,certified=cert,certificate='EXACT'if not diffs else'TWO_LEGAL_COMPLETE_KEYS',owner_pass=cert and 100*correct>=98*total,text_sha256=digest(text))
 except(ValueError,AssertionError,TypeError):return dict(correct=0,total=sum(map(len,ct)),owner_pass=False,certified=False)

def table(model,n,a,mutant=None):
 data=bytearray()
 for x,k,z in itertools.product(range(a),repeat=3):
  row=list(pull(model,n,a,x,k,z))
  if mutant=='inverse_pull':row=[row.index(i)for i in range(n)]
  if mutant=='identity_zero'and(z+k)%a==0:row=list(range(n))
  if mutant=='swapped_letters':row=list(pull(model,n,a,x,k,(z+1)%a))
  data.extend(row)
 p=G/f'{model}_N{n}_A{a}_{mutant or "normal"}.actions';p.write_bytes(data);return p

def packet(ct,cr,a,n=83,cap=30,limit=1000000,en=0,q=None,word=None,seed=1032010000,arm=0):
 return dict(ct=ct,cr=cr,a=a,n=n,cap=cap,limit=limit,en=en,q=q or[-1]*n,domains=[[v]for v in word]if word is not None else[list(range(a)),list(range(a)),[0],[0]],seed=seed,arm=arm)
def encode(p):
 z=[p['n'],p['a'],len(p['ct']),p['cap'],p['limit'],p['en'],p['arm'],p['seed'],0]
 for d in p['domains']:z.extend([len(d),*d])
 z+=p['q']
 for c,r in zip(p['ct'],p['cr']):z.extend([len(c),len(r),*c,*r])
 return' '.join(map(str,z))+'\n'
def call(name,model,p,mutant=None,lm=False):
 ip=G/f'inputs/{name}.in';op=G/f'outputs/{name}.jsonl';existing=ip.exists()or op.exists()
 if existing:assert ip.exists()and op.exists()and ip.read_text()==encode(p)
 else:ip.write_text(encode(p))
 tab=G/f'{model}_N{p["n"]}_A{p["a"]}_{mutant or "normal"}.actions';assert tab.exists()
 if existing and (G/f'SEAL_{name}.json').exists():
  rec=read(G/f'SEAL_{name}.json');assert rec['input']['sha256']==sha(ip)and rec['output']['sha256']==sha(op)and rec['table']['sha256']==sha(tab)
  rows=[json.loads(s)for s in op.read_text().splitlines()];return[r for r in rows if r['type']=='witness'],rec
 clock('before_call',name=name)
 modelpath=H13/f'generated/models/A{p["a"]}_order5.bin'if lm else'-';t=time.monotonic()
 if not existing:
  with ip.open()as fi,op.open('w')as fo:subprocess.run([str(G/'engine'),str(tab),str(modelpath)],stdin=fi,stdout=fo,stderr=subprocess.PIPE,check=True,timeout=p['cap']+30)
 rows=[json.loads(s)for s in op.read_text().splitlines()];summary=rows[-1];assert summary['type']=='summary'
 rec=dict(reused_completed_output=existing,name=name,model=model,mutant=mutant,input=pin(ip),output=pin(op),table=pin(tab),wall_seconds=time.monotonic()-t,**summary)
 write(G/f'SEAL_{name}.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_truth_grading=True,**rec))
 with(G/'CALLS1032.jsonl').open('a')as f:f.write(json.dumps(rec)+'\n')
 print(name,summary['status'],summary['keys'],round(rec['seconds'],3),flush=True)
 return[r for r in rows if r['type']=='witness'],rec
