"""Fresh-source ladder, with ciphertext-only759 ties and sealed grading."""
from tone975_run import *
import re,urllib.request,unicodedata
FRESH=[120,219,203,521]

def books(ids,receipt):
 old=read(OLD/'BOOKS.json')['rows'];oldids={r['book'] for r in old};oldhash={r['normalized']['sha256'] for r in old};assert not oldids&set(ids)
 rows=[]
 for bid in ids:
  raw=G/'books'/f'pg{bid}.txt';norm=G/'books'/f'text{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
  if not raw.exists():
   with urllib.request.urlopen(url,timeout=45) as f:raw.write_bytes(f.read())
  text=raw.read_text(encoding='utf-8-sig');m=re.search(r'\*\*\* START OF .*?\*\*\*(.*)\*\*\* END OF',text,re.S);assert m
  text=unicodedata.normalize('NFKD',m.group(1)).encode('ascii','ignore').decode().lower();text=re.sub('[^a-z]+',' ',text).strip();norm.write_text(text)
  row=dict(book=bid,url=url,raw=pin(raw),normalized=pin(norm));assert row['normalized']['sha256'] not in oldhash;rows.append(row)
 write(D/receipt,dict(rows=rows,disjoint_from_970_ids=True,disjoint_from_970_normalized_hashes=True));return rows

_DETECT=None
def detector_build():
 src=ROOT/'scripts/tone975_detect759.cpp';reference=ROOT/'scripts/frame950_detect759.cpp';assert src.read_bytes()==reference.read_bytes()
 tic=time.monotonic();subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(src),'-o',str(G/'detect759.dylib')],check=True);charge('pinned759_detector_compile',time.monotonic()-tic)
 write(D/'TIE_DETECTOR_FREEZE.json',dict(source=pin(src),reference=pin(reference),binary=pin(G/'detect759.dylib'),trim_each_end=3,verbatim_source=True))

def discover(cipher):
 """Execute the pinned759 native detector on ciphertext only."""
 import ctypes as C
 global _DETECT
 if _DETECT is None:_DETECT=C.CDLL(str(G/'detect759.dylib'))
 class Hit(C.Structure):
  _fields_=[(v,C.c_int) for v in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
 flat=sum(cipher,[]);ca=(C.c_int*len(flat))(*flat);lens=(C.c_int*9)(*map(len,cipher));out=(Hit*16384)()
 _DETECT.discover_config950.argtypes=[C.POINTER(C.c_int)];_DETECT.discover_config950.restype=None;_DETECT.discover_config950(lens);_DETECT.discover881.argtypes=[C.POINTER(C.c_int),C.POINTER(Hit),C.c_int];_DETECT.discover881.restype=C.c_int
 count=_DETECT.discover881(ca,out,16384);assert count>=0,'Pinned detector overflow'
 return [dict(i=h.i,j=h.j,start=h.s,end=h.t,other_start=h.u,other_end=h.v,length=h.n,offset=h.d) for h in out[:count]]

def ties(p,pt=None):
 hits=discover(p['cipher']);trim=3;rows=[];truth=[]
 for h in hits:
  q=dict(h);q.update(start=h['start']+trim,end=h['end']-trim,other_start=h['other_start']+trim,other_end=h['other_end']-trim,length=h['length']-2*trim)
  rows.append(q)
  if pt is not None:truth.extend(pt[q['i']][q['start']:q['end']][t]==pt[q['j']][q['other_start']+t] for t in range(q['length']))
 return rows,dict(detector_hits=len(hits),trim_each_end=trim,equalities=len(truth),correct=sum(truth),all_true=all(truth),exact18=len(hits)==18)

def makefresh(ident,bid,seed,kernel=False):
 import tone975_source as S
 src=S.prose(bid,seed);key,params=make_key(0,seed+10000,kernel);legal(key)
 if not kernel:family_legal(0,key)
 p=dict(id=ident,N=83,A=27,K=3,family=0,cipher=encrypt(key,src['pt']),**FORM)
 audit=geometry(p,src['pt']);assert decode(key,p['cipher'])==src['pt']
 write(G/'inputs'/f'{ident}.json',p);write(G/'answers'/f'{ident}.json',dict(key=key,source=src,parameters=params,kernel=kernel,framing=audit))
 return p,src['pt'],audit

def cell_budget(cap):
 now=boundary('before_new_ladder_cell');return now['awake_seconds']+cap+90<10800 and used()+cap+180<10800

def main():
 boundary('stage3_start');cap=read(D/'LADDER_CAP.json')['cap_seconds'];assert read(D/'CAP_RESULTS.json')['label']!='SOLVER_TOO_SLOW'
 books(FRESH,'LADDER_BOOKS.json');detector_build()
 protocol=dict(rungs=[4,2,1,.5,0],base_lengths=[24,24,24,5,9,5,20,20,20],books=pin(D/'LADDER_BOOKS.json'),cap_seconds=cap,wrong_cribs_per_plant_rung=2,kernel_nulls_per_plant_rung=1,seed_recipe='source975300000+i*100; key=source+10000; wrong975350000+i*100+10*rung_index+kind_index(1or2); kernel975370000+i*100+10*rung_index',tie_rule=dict(detector='pinned759',reference=pin(ROOT/'scripts/frame950_detect759.cpp'),trim_each_end=3,use_all_discovered=True,require_exact18=True,require100percent_synthetic_truth=True),solver=pin(G/'solver'),controller=pin(ROOT/'scripts/tone975_ladder.py'),detector_freeze=pin(D/'TIE_DETECTOR_FREEZE.json'),success='>=3of4 >=98% exact legal replay equivalence, no wrong or kernel key at same rung',frozen_before_plants=True)
 write(D/'LADDER_PROTOCOL.json',protocol);allrows=[];checks=[];plans=[]
 for i,bid in enumerate(FRESH):
  p,pt,audit=makefresh(f'L{i}',bid,975300000+i*100);det,check=ties(p,pt);checks.append(dict(plant=i,**audit,tie_check=check));plans.append((i,bid,p,pt,det,check))
 write(D/'LADDER_INPUT_CHECKS.json',checks)
 # No solve until all18/18 and36/36 audits have passed on all four plants.
 assert all(r['passages_passed']==18 and r['forks_passed']==36 for r in checks)
 incomplete=None
 for ri,rung in enumerate(protocol['rungs']):
  if rung==0 and not all(q[-1]['all_true'] and q[-1]['exact18'] for q in plans):
   allrows.append(dict(rung=0,status='TIE_RULE_FAILED_SYNTHETIC_TRUTH',kind='rung_not_run'));continue
  for i,bid,p,pt,det,check in plans:
   for j,kind in enumerate(['plant','wrong0','wrong1','kernel']):
    if not cell_budget(cap):incomplete='HARD_MACHINE_OR_THREE_HOUR_NEW_CELL_LIMIT';break
    if kind=='kernel':
     name=f'LN_{ri}_{i}';q,source,_=makefresh(name,bid,975370000+i*100+ri*10,True)
    else:q=copy.deepcopy(p);source=pt
    if kind.startswith('wrong'):
     import tone975_source as S
     source=S.prose(FRESH[(i+1)%4],975350000+i*100+ri*10+j)['pt']
    lengths=[min(n,int(rung*k)) for n,k in zip(L,protocol['base_lengths'])]
    if rung==0:
     q['passages']=det if kind!='kernel' else ties(q)[0]
     # A wrong-crib control at0x adds a natural5-letter opening hypothesis;
     # otherwise its input would be identical to the positive0x call.
     if kind.startswith('wrong'):lengths=[5]*9
    q['crib']=[[v if t<lengths[b] else -1 for t,v in enumerate(row)] for b,row in enumerate(source)]
    tag=f'L_{ri}_{i}_{kind}';x=run(tag,q,cap,seed=975400000+ri*1000+i*10+j)
    allrows.append(dict(tag=tag,rung=rung,plant=i,kind=kind,input=pin(G/'inputs'/f'{tag}.json'),output=pin(G/'outputs'/f'{tag}.json'),answer_id=f'L{i}' if kind!='kernel' else name))
    write(D/'LADDER_CHECKPOINT.json',dict(rows=allrows,checkpoint=boundary(f'completed_{tag}')));print(tag,x['status'],x['seconds'],flush=True)
   if incomplete:break
  if incomplete:break
 # All completed outputs sealed before answer-based grading.
 for r in allrows:
  if 'tag' not in r:continue
  seal=read(G/'outputs'/f"{r['tag']}.SEAL.json");assert pin(ROOT/seal['output']['path'])==seal['output']
 for r in allrows:
  if 'tag' not in r:continue
  p=read(ROOT/r['input']['path']);x=read(ROOT/r['output']['path']);a=read(G/'answers'/f"{r['answer_id']}.json")['source']['pt'];r['grade']=grade(p,x,a)
 summary=[];lstar=None
 for rung in (4,2,1,.5,0):
  rr=[r for r in allrows if r['rung']==rung and 'grade' in r];pp=[r for r in rr if r['kind']=='plant'];nn=[r for r in rr if r['kind']!='plant'];rec=sum(r['grade']['recovered'] for r in pp);nullkeys=sum(r['grade']['valid'] for r in nn);complete=len(rr)==16;passed=complete and rec>=3 and nullkeys==0
  if passed:lstar=rung
  summary.append(dict(rung=rung,recovered=rec,plants_run=len(pp),null_keys=nullkeys,controls_run=len(nn),complete=complete,passed=passed))
 label='TIGHT_0X' if lstar==0 else 'TIGHT_1X' if lstar is not None and lstar<=1 else 'CRIB_TOO_SHORT' if lstar is not None else 'SEARCH_TOO_SLOW'
 write(D/'LADDER_RESULTS.json',dict(rows=allrows,rungs=summary,Lstar=lstar,label=label,incomplete_reason=incomplete,all_sealed_before_grade=True));write(D/'STAGE3.json',boundary('stage3_complete'));print(label,lstar,flush=True)
if __name__=='__main__':main()
