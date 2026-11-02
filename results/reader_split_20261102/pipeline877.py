from common877 import *
from laws877 import encode,audit
from decoder877 import decode
from observe877 import observe,recount,RC
from scipy.stats import beta,binom
from functools import lru_cache
CELLS=[f'{i:03b}'for i in range(8)];TEXTS=['FSL','SB3L'];REPORT=['11C_SB3L','111D2_SB3L','111D1_SB3L'];PRIMARY=[c+'_'+t for c in CELLS for t in TEXTS]+['I_ARC_SB3L']
LABELS=['FAILED_CONTROL','INCOMPLETE','UNPOWERED','NOT_BUILT','NAMING_SUFFICES','K0_FRAME_KEEPS','FRAME_NEEDED','READER_MIXED']
@lru_cache(None)
def tail(w,l):return float(binom.sf(w-1,w+l,.5))if w+l else 1.
@lru_cache(None)
def quarter(k,n,j,m):
 up=float(beta.ppf(.999,k+1,n-k))if k<n else 1.;lo=float(beta.ppf(.001,j,m-j+1))if j else 0.;return up<.25*lo

def packet(s,k,arm,stage):
 enc=[encode(k,b)for b in s['pt']];S=[x[0]for x in enc]
 p=dict(trial=s['trial'],index=s['index'],id=arm,stage=stage,control=False,language=s['language'],book=s['book'],pt=s['pt'],S=S,key=k,source_hash=s['source_hash'],plan_hash=s['plan_hash'],text_kind=arm.split('_')[-1],w=s['w'],guards=sum(x[1]for x in enc),selected_guards=sum(x[2]for x in enc),text_selected_on_outcome=False,build_status='BUILT',rotation_requested=bool(k['naming']))
 p['packet_hash']=digest([s['trial'],arm,stage,digest(k),s['source_hash'],S]);p['row']=observe(S);return p

def null(p):
 # Actual 759 native channel, with separately checked occurrence transport.
 from source877 import A870
 R=A870.T.H.R;Smod=A870.T.S
 a,hs,n=R.detect(p['S']);mask=[0]*1027;fixed=[0]*1027;OPEN=[24,24,24,5,9,5,20,20,20]
 for i,o in enumerate(OFF):
  for t in range(OPEN[i]+1):fixed[o+t]=1
 for h in hs[:n]:
  for t in range(h.n):mask[OFF[h.i]+h.s+t]=1;mask[OFF[h.j]+h.u+t]=1
 out=(C.c_int*1027)();perm=(C.c_int*83)();info=(C.c_int*11)();dll=Smod.native_source();dll.null759.argtypes=[C.c_void_p]*5+[C.c_uint64]+[C.c_void_p]*3
 seed=int(digest([759000000,'null',p['trial'],p['id']])[:16],16)
 from laws877 import ints
 status=dll.null759(a,ints(mask),ints(fixed),ints(OFF),ints(L),seed,out,perm,info);assert status==0,status
 flat=list(out);ct=[flat[o:o+n]for o,n in zip(OFF,L)];P=list(perm)
 q=dict(trial=p['trial'],index=p['index'],id=p['id']+'_NULL',parent_id=p['id'],stage=p['stage'],control=True,language=p['language'],book=p['book'],text_kind=p['text_kind'],S=ct,parent_S=p['S'],parent_hash=p['packet_hash'],source_hash=p['source_hash'],protected_mask=mask,fixed_mask=fixed,P=P,null_info=list(info),null_seed=seed,text_selected_on_outcome=False,build_status='BUILT')
 q['packet_hash']=digest([q['trial'],q['id'],q['stage'],q['parent_hash'],ct]);q['row']=observe(ct);return q

def validate_packet(p,full=False):
 assert not p.get('text_selected_on_outcome'),'text chosen on outcome'
 assert p.get('build_status')=='BUILT','NOT_BUILT counted as zero'
 S=p['S'];r=p['row'];assert list(map(len,S))==L and all(0<=v<83 for s in S for v in s)
 assert RC.recount_gaps(S)==r['gaps'],'gap value';assert r['doubles']==0,'doubles'
 assert r['closures']==__import__('observe877').O.closures(r['windows']),'capped closure counter'
 if p['control']:
  assert p['id']==p['parent_id']+'_NULL','wrong null cell'
  assert p['parent_hash']==digest([p['trial'],p['parent_id'],p['stage'],p['parent_key_hash'],p['source_hash'],p['parent_S']]),'wrong null ancestry'
  for i,(old,new)in enumerate(zip(p['parent_S'],S)):
   assert collections.Counter(old)==collections.Counter(new),'null histogram'
   for t in range(len(old)):
    if p['fixed_mask'][OFF[i]+t]:assert new[t]==old[t],'null fixed prefix'
    if p['protected_mask'][OFF[i]+t]:assert new[t]==p['P'][old[t]],'null isomorph'
 else:
  k=p['key'];assert not(p['rotation_requested']and k['d']==0),'rotation requested at delay0';audit(k)if p['id'][:3]in CELLS else None
  assert k['factor']==p['id'][:3]if p['id'][:3]in CELLS else True,'frame/bank swapped'
  for b,c in zip(p['pt'],S):assert decode(c,k,wrong=p.get('wrong_shift',False))[0]==b,'wrong shift/decoder'
 if full:recount(p)
 return True

def row(p):
 q={f:p[f]for f in ['trial','index','id','stage','language','book','source_hash','packet_hash','text_kind','control']};q.update(p['row']);q.pop('windows',None)
 if p['control']:q['parent_hash']=p['parent_hash'];q['parent_id']=p['parent_id']
 else:
  k=p['key'];q.update(guards=p['guards'],selected_guards=p['selected_guards'],route=k.get('route'),WF=len(k.get('dial',{}).get('WF',[])),WN=len(k.get('dial',{}).get('WN',[])),support_span=span(k),bank_price=k.get('bank_price_fixed_S'),proposal_count=sum(k.get('core_attempts',[])))
 return q

def span(k):
 if 'dial'not in k:return None
 W=set(k['dial']['WF']+k['dial']['WN']);sp=[]
 for cyc in k['dial']['cycles']:
  ix=[j for j,p in enumerate(cyc)if p in W]
  if ix:sp.append(max(ix)-min(ix))
 return max(sp,default=0)

def pair(rs,a,b):
 av={r['trial']:r for r in rs if r['id']==a};bv={r['trial']:r for r in rs if r['id']==b};wins=losses=0
 for t in av.keys()&bv.keys():
  x,y=av[t],bv[t];assert x['language']==y['language']and x['source_hash']==y['source_hash'],'paired wrong source'
  if b==a+'_NULL':assert x['packet_hash']==y['parent_hash'],'null wrong cell'
  wins+=bool(x['LATE5'])and not y['LATE5'];losses+=bool(y['LATE5'])and not x['LATE5']
 return dict(n=len(av.keys()&bv.keys()),wins=wins,losses=losses,p=tail(wins,losses))

def primitives(rs):
 groups={a:dict(n=len(v:=[r for r in rs if r['id']==a]),LATE5=sum(bool(r['LATE5'])for r in v),CMm5=sum(bool(r['CMm5'])for r in v))for a in PRIMARY+REPORT if any(r['id']==a for r in rs)}
 pairs={}
 for text in TEXTS:
  for cell in CELLS:
   a=cell+'_'+text
   if a in groups:
    for b in ['000_'+text,a+'_NULL']:pairs[a+':'+b]=pair(rs,a,b)
 return dict(groups=groups,pairs=pairs)

def decide(z,controls=True,complete=True,powered=True,built=True):
 if not controls:return'FAILED_CONTROL'
 if not complete:return'INCOMPLETE'
 if not powered:return'UNPOWERED'
 if not built:return'NOT_BUILT'
 g=z['groups'];p=z['pairs']
 def above(a,b):return p.get(a+':'+b,{}).get('n',0)>0 and p[a+':'+b]['p']<.002
 def reaches(c):
  for t in TEXTS:
   a=c+'_'+t;ref='111_'+t
   if all(g[a][e]/g[a]['n']>=.5*g[ref][e]/g[ref]['n']for e in ['LATE5','CMm5'])and above(a,'000_'+t)and above(a,a+'_NULL'):return True
  return False
 if reaches('001'):return'NAMING_SUFFICES'
 if reaches('101'):return'K0_FRAME_KEEPS'
 # 111 superiority must hold on both texts; ratio claims apply to all four corners.
 if all(above('111_'+t,'000_'+t)and above('111_'+t,'111_'+t+'_NULL')for t in TEXTS)and all(quarter(g[c+'_'+t]['LATE5'],g[c+'_'+t]['n'],g['111_'+t]['LATE5'],g['111_'+t]['n'])for c in ['001','101']for t in TEXTS):return'FRAME_NEEDED'
 return'READER_MIXED'

def finalize(records,**flags):
 error=None
 try:
  for p in records:validate_packet(p)
 except(AssertionError,ValueError,KeyError)as e:error=str(e)
 z=primitives([row(p)for p in records]);z.update(error=error);z['label']=decide(z,controls=error is None,**flags);return z
