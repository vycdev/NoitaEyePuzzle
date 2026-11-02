"""Separate positive-DP recount and saved-row label rebuild; no Eye loader."""
import run908 as R
from run908 import D,G,ROOT,BASE,NEW,C,math,json,statistics,subprocess,datetime,time
from functools import lru_cache
START=time.monotonic();CPU_START=R.usage()
@lru_cache(None)
def independent_count(A,req):
 stats=BASE.banks(83,A,5);m=len(req);ns=len(stats);mat=(C.c_int*(ns*32))(*(v for n,w in stats for v in n));p=(C.c_int*m)(*(a for a,b in req));n=(C.c_int*m)(*(b for a,b in req));buf=C.create_string_buffer(ns*48)
 assert lib.recount908(ns,mat,p,n,m,buf)==0
 partial=sum(w*int(buf.raw[i*48:(i+1)*48].split(b'\0')[0])for i,(_,w)in enumerate(stats));return partial*A*math.factorial(83-m)
def requirements(S,machine,extra):
 faces=sorted({c for b in S for c in b[:5 if machine=='I_ARC'else 4]}|({b[5]for b in S}if extra and machine=='I_ARC'else set()));out=[]
 for c in faces:
  pos=0
  for b in S:
   for t in range(5 if machine=='I_ARC'else 4):
    if b[t]==c:pos|=1<<t
  neg=16 if extra and machine=='I_ARC'and any(b[5]==c for b in S)else 0
  out.append((pos,neg))
 return tuple(sorted(out)),faces
def select(S,machine,A):
 H=(111-2*A)if machine=='I_ARC'else 56
 _,faces=requirements(S,machine,True);occ=[]
 for t in range(25,32):
  if H+t>=83:continue
  for b,row in enumerate(S):
   if t<len(row):occ.append((t,b,row[t]))
 one=next((x for x in occ if x[0]==25 and x[2]not in faces),None);two=None
 for x in occ:
  if x[2]in faces or(one and x[2]==one[2]):continue
  hits=[(t,b)for t,b,c in occ if c==x[2]]
  if len(hits)>1:two=(x[2],hits);break
 return H,one,two
def recount(q,which):
 S=q['S'];machine=q['machine'];A=q['A'];req,_=requirements(S,machine,False);baseline=independent_count(A,req)
 req,faces=requirements(S,machine,'C1'in which);C0=independent_count(A,req)
 if 'C4'in which and machine=='I_ARC':
  for i,j,f in BASE.TREE:
   for t in [f,f+1,f+2,f+3]:
    if S[i][t]==S[j][t+1]or S[j][t]==S[i][t+1]:C0=0
 H,one,two=select(S,machine,A);hs=[]
 if'C2'in which and one and one[2]not in faces:hs.append(83-H-one[0])
 if'C3'in which and two and two[0]not in faces:hs.append(83-H-min(t for t,b in two[1]))
 lo=(C0*max(0,83-len(faces)-sum(hs))+82-len(faces))//(83-len(faces))
 return baseline,lo,C0
def label(rows,expected):
 if len(rows)!=expected:return'INCOMPLETE'
 if any(r['zero']or not r.get('true_retained',True)for r in rows):return'FAILED_CONTROL'
 lo=statistics.median(r['increment_bits'][0]for r in rows);hi=statistics.median(r['increment_bits'][1]for r in rows)
 if lo>=20:return'CONSTRAINT_PAYS'
 if lo>1 and hi<20:return'CONSTRAINT_WEAK'
 if hi<=1:return'NOTHING_PAYS'
 return'INCOMPLETE'
def run():
 global lib
 R.clock('stage6_before');subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(D/'recount908.cpp'),'-o',str(G/'recount908.dylib')],check=True)
 lib=C.CDLL(str(G/'recount908.dylib'));lib.recount908.argtypes=[C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]
 R.setup();main=R.read(D/'MAIN.json');stage='main'if main['status']=='COMPLETE'else'pilot';which=main.get('constraints',NEW.CONSTRAINTS);selected=[];counts={};allrows={};pilotrows={};nulls={};position_audit={}
 for q in R.scan(G/f'{stage}.jsonl'):
  if q['kind']!='plant':continue
  cell=q['machine']+'__'+str(q['A']);saved=q['row']if stage=='main'else q['rows']['ALL'];allrows.setdefault(cell,[]).append(saved)
  if counts.get(cell,0)>=16:continue
  base,lo,hi=recount(q,which);assert str(lo)==saved['survivors_lower']and str(hi)==saved['survivors_upper']and str(base)==saved['base_survivors'],(cell,q['i'],lo,hi,saved)
  # Independently decode each retained audit plant, then physical re-encrypt.
  for cipher,text in zip(q['S'],q['pt']):
   assert R.OLD.DEC.decode(cipher,q['key'])[0]==text
   assert R.OLD.K.encode(q['key'],text)[0]==cipher
  selected.append(dict(cell=cell,i=q['i'],stage=stage,base=str(base),lower=str(lo),upper=str(hi),positions=NEW.selection(q['S'],q['machine'],q['A'])))
  counts[cell]=counts.get(cell,0)+1
  if counts[cell]==16:R.clock('stage6_cell_recount_complete',cell=cell,n=16)
 assert len(counts)==4 and all(n==16 for n in counts.values())
 # Rebuild pilot admission, summaries and null zeros from every saved row.
 for q in R.scan(G/'pilot.jsonl'):
  if q['kind']=='plant':
   cell=q['machine']+'__'+str(q['A'])
   for c,r in q['rows'].items():pilotrows.setdefault((cell,c),[]).append(r)
  else:
   for cell,cs in q['rows'].items():
    for c,r in cs.items():nulls.setdefault((cell,c),[]).append(r)
 pilot=R.read(D/'PILOT.json');continuing=[];stops={};cells=list(pilot['plants']);rebuilt={}
 for cell in cells:
  rebuilt[cell]={}
  for c in NEW.CONSTRAINTS+['ALL']:
   rows=pilotrows[(cell,c)];v=[statistics.median(r['increment_bits'][j]for r in rows)for j in [0,1]];assert v==pilot['plants'][cell][c]['median_increment_bits'];rebuilt[cell][c]=v
   assert sum(r['zero']for r in nulls[(cell,c)])==pilot['nulls'][cell][c]['zero']
 for c in NEW.CONSTRAINTS:
  if all(rebuilt[cell][c][1]<=1 for cell in cells):stops[c]='STOP_UPPER_MEDIAN_AT_MOST_1_BOTH_MACHINES'
  elif any(rebuilt[cell][c][0]>1 for cell in cells):continuing.append(c)
  else:stops[c]='INCOMPLETE_INTERVAL_STRADDLES_1'
 assert continuing[:3]==pilot['continuing_constraints']and stops==pilot['stops']
 if main['status']=='COMPLETE':
  labels={cell:label(rows,256)for cell,rows in allrows.items()};assert labels==main['labels']
  step='CONSTRAINT_PAYS'if'CONSTRAINT_PAYS'in labels.values()else'CONSTRAINT_WEAK'if'CONSTRAINT_WEAK'in labels.values()else'NOTHING_PAYS'
  assert step==main['step_label']
 else:labels={};step='NOTHING_PAYS';assert not continuing
 # Late selected positions and potential/actual high-tail hits on controls,
 # computed as descriptive diagnostics, never tuning selection or intervals.
 for q in R.scan(G/'controls.jsonl'):
  cell=q['machine']+'__'+str(q['A']);H,one,two=select(q['S'],q['machine'],q['A']);L={c:p for p,c in enumerate(q['key']['deck'])}
  a=position_audit.setdefault(cell,dict(packets=0,C2_selected=0,C3_selected=0,actual_corridor_hits_C2=0,actual_corridor_hits_C3=0,minimum_selected_t=99,maximum_selected_t=-1))
  a['packets']+=1
  for c,v in [('C2',None if one is None else(one[2],[one[:2]])),('C3',two)]:
   if v:
    face,hits=v;a[c+'_selected']+=1;a['actual_corridor_hits_'+c]+=int(any(L[face]>=H+t for t,b in hits));a['minimum_selected_t']=min(a['minimum_selected_t'],min(t for t,b in hits));a['maximum_selected_t']=max(a['maximum_selected_t'],max(t for t,b in hits))
 result=dict(passed=True,algorithm='Independent positive site-type subset DP; shared905 exact bank histogram (toy-oracle validated), independent signed-mask and late selection reconstruction',same_author=True,blind_authorship=False,plants_per_cell=counts,recounted=selected,n=64,roundtrip_characters=64*sum(BASE.L),pilot_admission_rebuilt=True,all_saved_row_main_labels=labels,step_label=step,position_audit=position_audit,cache_patterns=independent_count.cache_info()._asdict())
 R.write(D/'RECOUNT.json',result);R.clock('stage6_complete',passed=True,plants=64,step_label=step)
if __name__=='__main__':
 R.WALL_START=time.monotonic();status='PASS'
 try:run()
 except BaseException as e:
  status=type(e).__name__+': '+str(e);raise
 finally:R.finish_cpu('recount',status)
