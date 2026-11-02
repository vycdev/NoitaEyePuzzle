from common896 import *
import numpy as np
from scipy.stats import fisher_exact,binom,binomtest
import sb878 as SB,observer881 as O,pipeline878 as P,census878 as CS,counter878 as CT,recount878 as RC,codec878 as IA,laws879 as K
from decoder878 import decode as decodeI
from decoder879 import decode as decodeK
from small896 import *
CS.cycles=lambda w:(O.cycles(w),True)
P.M.measure=O.measure
PLANBASE=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/k0_redteam_dose_20261102/generated/plans')
KEYS={};CACHE={}
def keybatch(n,base,tag):
 folder=G/tag;folder.mkdir(exist_ok=True);write(folder/'jobs.json',[dict(trial=base+i,A=27 if i%2==0 else 30)for i in range(n)])
 if not(folder/'bases.jsonl').exists():
  with(folder/'node.log').open('w')as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'keys879.cjs'),str(folder/'jobs.json'),str(folder/'bases.jsonl')],stdout=log,stderr=subprocess.STDOUT,check=True)
 for line in(folder/'bases.jsonl').open():b=json.loads(line);KEYS[b['trial']]=b

def parent(trial,A,m='I_ARC'):
 if m=='I_ARC':return dict(IA.make_key(trial,A),kind='IRREG',guard=False)
 return K.configure(K.tape(KEYS[trial],1,'K'),3,3)

FIXED_LIB=None
def condition_geometry(plan,pt):
 # Preserve the source equality geometry without importing any copied letter
 # values or any aligned late ties beyond those implied by that geometry.
 u=UF()
 for group in plan['groups']:
  for pos in group[1:]:u.union(group[0],pos)
 borders=[]
 for i,j,d,lo,hi in CS.literal_windows(pt):
  for t in range(lo,hi):u.union(OFF[i]+t,OFF[j]+t+d)
  for t in [lo-1,hi]:
   if 0<=t<L[i]and 0<=t+d<L[j]:borders.append((OFF[i]+t,OFF[j]+t+d))
 gs=u.components();ids=[0]*1027
 for q,group in enumerate(gs):
  for pos in group:ids[pos]=q
 trans=[ids[group[0]]for group in plan['groups']]
 neq=sorted({tuple(sorted((trans[x],trans[y])))for x,y in plan['neq']}|{tuple(sorted((ids[x],ids[y])))for x,y in borders})
 assert all(x!=y for x,y in neq),'NULL_GEOMETRY_UNSAT'
 return dict(plan,groups=gs,ids=ids,neq=neq,clauses=[[trans[x]for x in c]for c in plan['clauses']],geometry_conditioned=True)
def source(cell,trial,index,fixed=None):
 global FIXED_LIB
 SB.PLAN=read(PLANBASE/f'{cell}_{index%128}.json')
 if fixed is not None:SB.PLAN=condition_geometry(SB.PLAN,fixed['pt'])
 for a in range(100):
  if fixed is None:s=SB.generate(trial+a*1000000,index)
  else:
   if FIXED_LIB is None:
    FIXED_LIB=C.CDLL(str(G/'fixed896.dylib'));FIXED_LIB.samplefixed896.argtypes=[C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_void_p,C.c_uint64,C.c_void_p]
   lang='en'if index%2==0 else'fi';bs=[b for b in SB.books()if b['language']==lang];b=bs[(index//2)%len(bs)];A=len(b['alphabet']);p=SB.PLAN
   forced=[-1]*len(p['groups'])
   for body,o in enumerate(OPEN):
    for t in range(o+1):
     q=p['ids'][OFF[body]+t];v=fixed['pt'][body][t];assert forced[q]in [-1,v],'FIXED_OPENING_CLASS';forced[q]=v
   args=[np.array(v,np.int32)for v in [forced,p['ids'],OFF,L,p['neq'],p['clauses']]];vals=np.empty(len(forced),np.int32);logp=SB.model(b)
   rc=FIXED_LIB.samplefixed896(A,len(vals),args[0].ctypes.data,args[1].ctypes.data,args[2].ctypes.data,args[3].ctypes.data,args[4].ctypes.data,len(p['neq']),args[5].ctypes.data,len(p['clauses']),logp.ctypes.data,seed('source-fixed',trial,a),vals.ctypes.data);assert rc==0,('FIXED_SOURCE',rc)
   flat=vals[args[1]].tolist();pt=[flat[o:o+n]for o,n in zip(OFF,L)]
   for body,o in enumerate(OPEN):assert pt[body][:o+1]==fixed['pt'][body][:o+1]
   for x,y in p['edges']:assert flat[x]==flat[y]
   for x,y,f in TREE:assert pt[x][:f]==pt[y][:f]and pt[x][f]!=pt[y][f]
   bad=any(pt[x][t:t+24]==pt[y][t:t+24]for x,y,f in TREE for t in range(f+1,min(L[x],L[y])-23))
   s=dict(trial=trial,index=index,book=b['book'],language=lang,A=A,pt=pt,reject_no24=bad,fixed_opening=True)
  if not s['reject_no24']and(fixed is None or CS.literal_windows(s['pt'])==CS.literal_windows(fixed['pt'])):
   s.update(attempts=a+1,plan_cell=cell,plan_index=index%128,generator_inputs=['881 synthetic '+cell+' plan','public 4gram book model','frozen lengths/openings'])
   return s
 raise AssertionError('SOURCE_REJECTION_CAP')
def cipher(pt,k,check=False):
 S=[P.encode(p,k)for p in pt]if not k.get('window')else [K.encode(k,p)[0]for p in pt]
 assert all(a!=b for c in S for a,b in zip(c,c[1:])),'ADJACENT_DOUBLE'
 if check:
  for p,c in zip(pt,S):assert (decodeK(c,k)[0]if k.get('window')else decodeI(c,k)[0])==p,'DECODE'
 return S

def measure(S):
 r,H=O.measure(S);P.augment(S,r,H)
 # MAPW is evaluated on OUTPUT geometry, unlike M52's source-only join.
 g=CS.graph([(h['i'],h['j'],h['d'],h['s'],h['t'])for h in H]);g.update(M=r['M'],passages=r['passages']);r['MAPW']=CT.card(g)
 return r,H

def packet(s,k,law,index,stage,arm='REAL',check=False):
 S=cipher(s['pt'],k,check);r,H=measure(S)
 r.update(index=index,trial=s['trial'],cell=law+'__'+arm,law=law,arm=arm,stage=stage,language=s['language'],book=s['book'],source_hash=digest(s['pt']),packet_hash=digest(S),machine='I_ARC'if not k.get('window')else'K_N1',generator_inputs=s.get('generator_inputs',[]),key_bits=bits(law,s['A'])if law in IDS else None)
 return dict(S=S,H=H,row=r,key=k,pt=s['pt'])
def geom(H):return [(h['i'],h['j'],h['s'],h['t'],h['u'],h['v'])for h in H]

def null759(p,trial):
 P.NATIVE=P.NATIVE or C.CDLL(str(G/'source878.dylib'))
 # Native channel is inherited verbatim. Geometry-only rejection removes extra
 # accidental detected passages; no S2, LATE5, CMm5 or JOINT51 enters admission.
 for attempt in range(256):
  q=P.null_packet(p,trial+1000000*attempt)
  if geom(q['H'])==geom(p['H']):
   r,H=measure(q['S']);r.update({f:p['row'][f]for f in ['index','trial','law','stage','language','book','source_hash','key_bits']});r.update(cell=p['row']['law']+'__759',arm='759',packet_hash=digest(q['S']),parent_hash=p['row']['packet_hash'],geometry_attempts=attempt+1,null_receipt=q['row']['null_receipt'])
   q.update(row=r,H=H)
   assert all(a[:OPEN[i]+1]==b[:OPEN[i]+1]for i,(a,b)in enumerate(zip(p['S'],q['S']))),'NULL_OPENING'
   assert not r['doubles'],'NULL_DOUBLE'
   return q
 raise AssertionError('759_GEOMETRY_ACCEPTANCE_CAP')
def summary(rs):
 if not rs:return dict(n=0)
 return dict(n=len(rs),events={e:sum(bool(r.get(e))for r in rs)for e in ['MAPW','LATE5','CMm5','JOINT51']},first_fail=dict(collections.Counter(r['first_fail']for r in rs)),S2_band=sum(45<=r['S2']<=95 for r in rs),all_map_zero=sum(r['R']==r['J']==r['M']==0 for r in rs),median={f:statistics.median(r[f]for r in rs)for f in ['S2','R','J','M','largest']},bins=[statistics.median(r['bins'][b]for r in rs)for b in range(5)],gap_medians=[statistics.median(r['gap_counts'][b]for r in rs)for b in range(11)],gap_means=[statistics.mean(r['gap_counts'][b]for r in rs)for b in range(11)])
def groups(rows):return {c:summary([r for r in rows if r['cell']==c])for c in sorted({r['cell']for r in rows})}
def exact(a,b,event='LATE5'):
 x=sum(r[event]for r in a);y=sum(r[event]for r in b)
 return dict(real=x,real_n=len(a),null=y,null_n=len(b),p=float(fisher_exact([[x,len(a)-x],[y,len(b)-y]],alternative='greater').pvalue))
def paired_exact(a,b,event='LATE5'):
 x={r['index']:r for r in a};y={r['index']:r for r in b};ii=x.keys()&y.keys();wins=sum(x[i][event]and not y[i][event]for i in ii);losses=sum(y[i][event]and not x[i][event]for i in ii)
 return dict(n=len(ii),wins=wins,losses=losses,p=float(binomtest(wins,wins+losses,.5,alternative='greater').pvalue)if wins+losses else 1.)
def recount(p):
 r,H=RC.recount(p['S']);assert H==p['H'],'RECOUNT_WINDOWS'
 for k,v in r.items():
  if k not in ['primary_joint','closures_exact','closures_m_exact','Omega']:assert p['row'][k]==v,('RECOUNT',k,p['row'].get(k),v)
 assert p['row']['JOINT51']==bool(r['LATE5']and 2<=r['gap_counts'][0]<=8 and 3<=r['gap_counts'][1]<=15 and 18<=r['gap_counts'][2]<=34),'JOINT51'
 g=CT.shape([(h['i'],h['j'],h['d'],h['s'],h['t'])for h in H]);assert CT.card(g)==p['row']['MAPW'],'MAPW'
def decision(rows,selected,controls=True,complete=True):
 if not controls:return dict(label='FAILED_CONTROL')
 if not complete:return dict(label='INCOMPLETE')
 parts={}
 for law in selected:
  a=[r for r in rows if r['cell']==law+'__REAL'];b=[r for r in rows if r['cell']==law+'__NONE'];v=[r for r in rows if r['cell']==law+'__759'];ref=[r for r in rows if r['cell']=='REF__REAL']
  if not a or not b or not ref:continue
  clauses={e:sum(r[e]for r in a)/len(a)>=.5*sum(r[e]for r in ref)/len(ref)for e in ['LATE5','CMm5','JOINT51']};p=exact(a,b);pv=exact(a,v)if v else None
  label='SMALL_KEY_LEAD'if all(clauses.values())and p['p']<.002 else'SMALL_KEY_PARTIAL'if p['p']<.002 else'NOTHING_FOR_SMALL_KEY'
  parts[law]=dict(label=label,half_REF_clauses=clauses,vs_NONE=p,vs_759=pv,paired_NONE=paired_exact(a,b),paired_759=paired_exact(a,v)if v else None,total_key_bits_max=bits(law,30),first_failing_clause=next((e+'<half_REF'for e in clauses if not clauses[e]),'LATE5_p>=.002'if p['p']>=.002 else'PASS'))
 label='SMALL_KEY_LEAD'if any(v['label']=='SMALL_KEY_LEAD'for v in parts.values())else'SMALL_KEY_PARTIAL'if any(v['label']=='SMALL_KEY_PARTIAL'for v in parts.values())else'NOTHING_FOR_SMALL_KEY'
 return dict(label=label,parts=parts)
def finalize(packets,rows,selected,controls=True,complete=True):
 try:
  for p in packets:
   r=p['row'];assert digest(p['S'])==r['packet_hash'],'PACKET_HASH';assert list(map(len,p['S']))==L,'LENGTH';recount(p)
   if 'pt'in p:
    assert digest(p['pt'])==r['source_hash'],'SOURCE_HASH'
    for plain,c in zip(p['pt'],p['S']):assert (decodeK(c,p['key'])[0]if p['key'].get('window')else decodeI(c,p['key'])[0])==plain,'DECODE'
  assert controls,'CONTROLS'
 except (AssertionError,ValueError,KeyError,IndexError)as e:return dict(label='FAILED_CONTROL',error=str(e))
 return decision(rows,selected,True,complete)
def machine_used():
 names=['INDEPENDENT_BUILD_PRECHECK.json','NULL_BUILD_REPAIR.json','BUILD_PRECHECK.json','FIXED_BUILD_COMPLETE_CHECKPOINT.json','BUILD_COMPLETE_CHECKPOINT.json','FORECASTS.json','NULLS.json','CONTROLS.json','PILOT.json','SCREEN.json','RECHECK.json','REBUILD.json']
 return sum(read(D/n).get('seconds',0)for n in names if(D/n).exists())
