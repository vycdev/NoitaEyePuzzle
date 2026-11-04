from nfn994_common import *
from nfn994_models import *
from nfn994_physical import encrypt
from nfn994_sources import make
from nfn994_search import call,keyset

def old_namespace(path):
 ns={k:v for k,v in globals().items()if not k.startswith('__')};ns['ABC']='abcdefghijklmnopqrstuvwxyz '
 src=(ROOT/path).read_text();src='\n'.join(l for l in src.splitlines()if not l.startswith('from ')and not l.startswith('import '))
 exec(compile(src,path,'exec'),ns);return ns

def a27():
 # Recreate every991 deterministic random control triple, with original seeds,
 # domains and public source windows. Load definitions without writer imports.
 old=old_namespace('scripts/fpm991_models.py');physical=old_namespace('scripts/fpm991_physical.py');source=old_namespace('scripts/fpm991_source.py');source['urllib']=__import__('urllib');rows=[]
 meta=read(ROOT/'results/free_prior_menu_991_20261104/FRESHNESS991.json')
 for i,m in enumerate(['M61_A4','M61_A1','M63_G1']):
  j={'M61_A4':0,'M61_A1':1,'M63_G1':3}[m];rng=random.Random(991000000+j);spec=next(z for z in old['CATALOG']if z['id']==m);total=0
  for t in range(1002):
   w=[rng.choice(d)for d in spec['domains']];q=list(range(83));rng.shuffle(q)
   if t<2:
    bid=meta['ladder_books'][t]['book'];key=('A27',bid)
    for root in [ROOT,Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')]:
     p=root/f'results/free_prior_menu_991_20261104/generated/books/A27_{bid}.txt'
     if p.exists():source['CACHE'][key]=p.read_text();break
    else:
     import urllib.request,unicodedata
     item=meta['ladder_books'][t];raw=urllib.request.urlopen(item['url'],timeout=30).read().decode('utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);text=''.join(c for c in unicodedata.normalize('NFC',raw[start.end():end.start()].lower())if c in source['ABC']);assert hashlib.sha256(text.encode()).hexdigest()==item['normalized_sha256'];source['CACHE'][key]=text
    pt=source['packet']('A27',bid,991001000+100*j+t)['plaintext']
   else:pt=[[rng.randrange(27)for _ in range(rng.randrange(1,121))]for b in range(rng.randrange(1,10))]
   expected=old['encode'](m,w,q,pt);assert encode(m,w,q,pt,27)==expected==encrypt(m,w,q,pt,27)==physical['encrypt'](m,w,q,pt)
   total+=sum(map(len,pt))
  rows.append(dict(model=m,control_triples=1002,characters=total,exact991_reproduction=True))
 oldcl=old_namespace('scripts/lfn981_model.py');cells=0
 for a in range(27):
  for v in range(27):
   w=[v]*4;assert action('CL',tuple(w),a,27)==oldcl['action'](a,v);cells+=83
 rows.append(dict(model='CL',generator_cells=cells,exact981_reproduction=True));action.cache_clear();return rows

def tiny(model,n,j):
 out=[]
 for i in range(12):
  rng=random.Random(994050000+1000*j+i);dom=[d[:2]for d in domains(model,n)];w=[rng.choice(d)for d in dom];q=list(range(83));rng.shuffle(q)
  pt=[[rng.randrange(n)for _ in range(9+b)]for b in range(3)];ct=encrypt(model,w,q,pt,n);crib=[b[:i%4]for b in pt];free=sorted(rng.sample(range(83),4));fixed=q[:]
  for y in free:fixed[y]=-1
  sites=sorted(q[y]for y in free);answer=set()
  for word in itertools.product(*dom):
   for tail in itertools.permutations(sites):
    naming=fixed[:]
    for y,p in zip(free,tail):naming[y]=p
    text=decode(model,word,naming,ct,n)
    if text is not None and all(b[:len(c)]==c for b,c in zip(text,crib)):answer.add((tuple(word),tuple(naming),tuple(map(tuple,text))))
  s,h=call(f'control_tiny_{j}_{i}',model,n,ct,crib,30,fixed,dom,mode=1,limit=100000)
  assert s['exhaustive']and keyset(h)==answer,('FAILED_CONTROL',j,i)
  out.append(dict(case=i,nominal_keys=24*math.prod(map(len,dom)),legal=len(answer),set_sha256=hashlib.sha256(repr(sorted(answer)).encode()).hexdigest(),agree=True))
 return out

def faults(model,n,j,plant):
 dom=[[d[0]]for d in domains(model,n)];s,h=call(f'fault_bind_base_{j}',model,n,[[0],[1]],[[0],[0]],5,dom=dom);assert s['exhaustive']and not h
 s,h=call(f'fault_bind_mutant_{j}',model,n,[[0],[1]],[[0],[0]],5,dom=dom,fault=1,verify=False);bindcaught=bool(h)and any(sorted(x['q'])!=list(range(83))for x in h);assert bindcaught
 q=list(range(83));word=[d[-1]for d in domains(model,n)];pt=[[i%n for i in range(50)]];ct=encrypt(model,word,q,pt,n);one=[[x]for x in word];idx=((word[0]*n+word[1])*n+word[2])*n+word[3]
 a,hs=call(f'fault_drop_base_{j}',model,n,ct,pt,5,q,one,mode=1)
 b,ht=call(f'fault_drop_mutant_{j}',model,n,ct,pt,5,q,one,mode=1,fault=2,skip=idx)
 dropcaught=bool(hs)and not ht and a['words']==1 and b['words']==0;assert dropcaught
 bad=[b[:]for b in plant];bad[0][28]=(bad[0][28]+1)%n
 try:geometry(bad);caught=False
 except AssertionError:caught=True
 assert caught;return dict(naming_bijectivity=bindcaught,dropped_keyword=dropcaught,broken_passage=caught)

def main():
 clock('stage1_controls_before');t=time.monotonic();old=a27();write(R/'A27_CONTROLS994.json',dict(rows=old));rows=[]
 for mi,m in enumerate(PRIORS):
  for ai,alpha in enumerate(ALPH):
   n=len(ALPH[alpha]);j=2*mi+ai;seed=994000000+10000*j;rng=random.Random(seed);count=0
   try:
    full=[]
    for i in range(1002):
     w=[rng.choice(d)for d in domains(m,n)];q=list(range(83));rng.shuffle(q)
     if i<2:
      ans,ct=make(m,alpha,seed+i,'document'if i==0 else'grammar',i);pt=ans['text'];full.append(dict(seed=seed+i,geometry=True,source=ans['source'],text_sha256=digest(pt)))
     else:pt=[[rng.randrange(n)for _ in range(rng.randrange(1,121))]for b in range(rng.randrange(1,10))]
     assert encode(m,w,q,pt,n)==encrypt(m,w,q,pt,n),('FAILED_CONTROL',m,alpha,i);count+=sum(map(len,pt))
    small=tiny(m,n,j);f=faults(m,n,j,ans['text']);row=dict(model=m,alpha=alpha,status='PASS',random_triples=1000,full_plants=full,characters=count,tiny=small,faults=f)
   except Exception as e:
    row=dict(model=m,alpha=alpha,status='FAILED_CONTROL',error=repr(e));print(row,flush=True)
   rows.append(row);write(R/'CONTROLS994.json',dict(rows=rows,a27=old));clock('stage1_cell_checkpoint',model=m,alpha=alpha,status=row['status'])
 charge('stage1_python_controls_upper',max(0,time.monotonic()-t-sum(json.loads(l)['wall_seconds']for l in(G/'calls.jsonl').read_text().splitlines())));clock('stage1_controls_checkpoint',passed=sum(x['status']=='PASS'for x in rows))
if __name__=='__main__':main()
