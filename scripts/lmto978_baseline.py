"""Frozen fresh TIED_ONE exact ladder; synthetic packets only."""
from lmto978_run import *
import urllib.request, re, unicodedata
BASE=ROOT/'results/tied_one_975_20261103/generated/solver'
BOOK_IDS=[120,219,203,521]
RUNGS=[2,1.5,1,.5]
LENGTHS=[24,24,24,5,9,5,20,20,20]

def book(bid):
 raw=G/'books'/f'pg{bid}.txt'; norm=G/'books'/f'text{bid}.txt'
 url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
 if not raw.exists():
  with urllib.request.urlopen(url,timeout=45) as f:raw.write_bytes(f.read())
 text=raw.read_text(encoding='utf-8-sig')
 m=re.search(r'\*\*\* START OF .*?\*\*\*(.*)\*\*\* END OF',text,re.S);assert m
 text=unicodedata.normalize('NFKD',m.group(1)).encode('ascii','ignore').decode().lower()
 norm.write_text(re.sub('[^a-z]+',' ',text).strip())
 return dict(book=bid,url=url,raw=pin(raw),normalized=pin(norm))

def crib(p,pt,rung):
 q=copy.deepcopy(p);q['crib']=[[v if t<int(rung*n) else -1 for t,v in enumerate(row)] for row,n in zip(pt,LENGTHS)]
 return q

def make(ident,bid,seed,kernel=False):
 src=prose(bid,seed);key,params=make_key(0,seed+10000,kernel)
 legal(key)
 if not kernel:family_legal(0,key)
 p=dict(id=ident,N=83,A=27,K=3,family=0,cipher=encrypt(key,src['pt']),**FORM)
 audit=geometry(p,src['pt']);assert decode(key,p['cipher'])==src['pt']
 write(G/'inputs'/f'{ident}.json',p)
 write(G/'answers'/f'{ident}.json',dict(key=key,source=src,parameters=params,kernel=kernel,framing=audit))
 return p,src['pt'],audit

def main():
 boundary('stage0_pins')
 freeze=read(ROOT/'results/tied_one_975_20261103/SOLVER_FREEZE.json')
 assert pin(BASE)==freeze['binary']
 paths=[ROOT/'results/tied_one_975_20261103'/n for n in ['SOLVER_FREEZE.json','CAP_PROTOCOL.json','PINS.json']]
 paths += [OLD/n for n in ['ACTION_FAMILIES.json','RUNG_DEFINITIONS.json','FRAMING.json','BOOKS.json','CRIB_INPUTS.json']]
 paths += [ROOT/'scripts/tone975_solver.cpp',BASE]
 paths += [ROOT/p['path'] for p in read(ROOT/'results/tied_one_975_20261103/CAP_PROTOCOL.json')['plants']]
 write(D/'PINS.json',dict(start_utc=START.isoformat(),pins=[pin(p) for p in paths],eye_access=False,workers=1))
 old=read(OLD/'BOOKS.json')['rows'];books=[book(i) for i in BOOK_IDS]
 assert not set(BOOK_IDS)&{r['book'] for r in old}
 assert not {r['normalized']['sha256'] for r in books}&{r['normalized']['sha256'] for r in old}
 write(D/'BASELINE_BOOKS.json',dict(rows=books,disjoint_970_975=True,note='975 generated no new books; its sources are the pinned970 books.'))
 write(D/'BASELINE_FREEZE.json',dict(rungs=RUNGS,lengths={str(r):[int(r*n) for n in LENGTHS] for r in RUNGS},plants_per_rung=4,cap_seconds=60,solver=pin(BASE),seed_recipe='978100000+1000*rung_index+100*i; key=source+10000; kernel=source+50; wrong=source+75',source_books=pin(D/'BASELINE_BOOKS.json'),wrong_per_plant=1,kernel_per_plant=1,maximum_machine_seconds=3000,success='>=3/4 >=98% plaintext and exact legal re-encryption; zero wrong/kernel keys',seal_before_grade=True))
 plans=[];checks=[]
 for ri,r in enumerate(RUNGS):
  for i,bid in enumerate(BOOK_IDS):
   aid=f'B{ri}_{i}';seed=978100000+ri*1000+i*100
   p,pt,audit=make(aid,bid,seed)
   nk,nt,na=make(aid+'K',bid,seed+50,True)
   wrong=prose(BOOK_IDS[(i+1)%4],seed+75)['pt']
   for kind,q,text,ans in [('plant',p,pt,aid),('wrong',p,wrong,aid),('kernel',nk,nt,aid+'K')]:
    plans.append(dict(tag=f'E{ri}_{i}_{kind}',rung=r,kind=kind,plant=i,answer_id=ans,packet=crib(q,text,r)))
   checks.append(dict(rung=r,plant=i,**audit,kernel_audit=na))
 write(D/'BASELINE_INPUT_CHECKS.json',checks)
 assert len(checks)==16 and all(c['passages_passed']==18 and c['forks_passed']==36 for c in checks)
 write(G/'baseline_plan.json',plans);rows=[]
 boundary('stage1_start')
 for j,c in enumerate(plans):
  b=boundary('before_'+c['tag']);assert b['awake_seconds']<10800 and used()<3000
  x=run(c['tag'],c['packet'],60,seed=978110000+j,binary=BASE)
  rows.append({k:v for k,v in c.items() if k!='packet'})
  write(D/'BASELINE_CHECKPOINT.json',dict(rows=rows,checkpoint=boundary('after_'+c['tag'])))
  print(c['tag'],x['status'],x['seconds'],flush=True)
 # All outputs are sealed before this evaluator opens any planted answer.
 for c in rows:
  s=read(G/'outputs'/f"{c['tag']}.SEAL.json");assert pin(ROOT/s['output']['path'])==s['output']
 for c in rows:
  c['input']=pin(G/'inputs'/f"{c['tag']}.json");c['output']=pin(G/'outputs'/f"{c['tag']}.json")
  ans=read(G/'answers'/f"{c['answer_id']}.json")['source']['pt']
  c['grade']=grade(read(ROOT/c['input']['path']),read(ROOT/c['output']['path']),ans)
 summary=[]
 for r in RUNGS:
  rr=[x for x in rows if x['rung']==r];pp=[x for x in rr if x['kind']=='plant'];nn=[x for x in rr if x['kind']!='plant']
  summary.append(dict(rung=r,recovered=sum(x['grade']['recovered'] for x in pp),plants=len(pp),wrong_keys=sum(x['grade']['valid'] for x in nn if x['kind']=='wrong'),kernel_keys=sum(x['grade']['valid'] for x in nn if x['kind']=='kernel')))
 passed=[r['rung'] for r in summary if r['recovered']>=3 and not r['wrong_keys'] and not r['kernel_keys']]
 write(D/'BASELINE_RESULTS.json',dict(rows=rows,rungs=summary,Lstar_exact=min(passed) if passed else None,all_sealed_before_grade=True))
 write(D/'STAGE1.json',boundary('stage1_complete'));print(summary,flush=True)
if __name__=='__main__':main()
