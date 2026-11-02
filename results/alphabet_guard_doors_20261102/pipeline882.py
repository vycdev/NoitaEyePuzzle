from common882 import *
from laws882 import encode,audit
from decoder882 import decode
from observe882 import observe,recount,RC,O
from functools import lru_cache
from scipy.stats import beta,binom
TEXTS=['SB3L','FSL']
ACELLS=[f'A{F}{R}{N}'for F in [0,1]for R in ['K','W']for N in [0,1]]
GRID=[f'G{d}W{w}'for d in range(5)for w in [0,1,2,3,5]]
LABEL_A=['FAILED_CONTROL','INCOMPLETE','UNPOWERED','TAPE_ONLY','K_SUFFICES','W_NEEDED','TAPE_MIXED']
LABEL_B=['FAILED_CONTROL','INCOMPLETE','UNPOWERED','DELAY_CANNOT_REACH','ESCAPES_JOINT','ESCAPES','DELAY_NEEDED','DELAY_MIXED']
@lru_cache(None)
def exact(w,l):return float(binom.sf(w-1,w+l,.5))if w+l else 1.
@lru_cache(None)
def quarter(k,n,j,m):
 up=float(beta.ppf(.999,k+1,n-k))if k<n else 1.;lo=float(beta.ppf(.001,j,m-j+1))if j else 0.
 return up<.25*lo

def first_fail(r):
 b=r['bins']
 for ok,name in [(r['S2']>=45,'S2_low'),(r['S2']<=95,'S2_high'),(b[0]<=6,'bin1_high'),(b[1]>=8,'bin2_low'),(b[2]<=24,'bin3_high'),(b[3]>=28,'bin4_low'),(b[4]<=24,'bin5_high')]:
  if not ok:return name
 return 'PASS'

def packet(s,k,arm,stage):
 enc=[encode(k,b)for b in s['pt']];S=[x[0]for x in enc]
 p=dict(trial=s['trial'],index=s['index'],id=arm,stage=stage,control=False,language=s['language'],book=s['book'],pt=s['pt'],S=S,key=k,source_hash=s['source_hash'],plan_hash=s['plan_hash'],text_kind=arm.split('_')[-1],guards=sum(x[1]for x in enc),selected_guards=sum(x[2]for x in enc),text_selected_on_outcome=False,build_status='BUILT')
 p['packet_hash']=digest([s['trial'],arm,stage,digest(k),s['source_hash'],S]);p['row']=observe(S);p['row']['LATE5_first_fail']=first_fail(p['row']);return p

def null(p):
 from source882 import A870
 R=A870.T.H.R;Smod=A870.T.S
 a,hs,n=R.detect(p['S']);mask=[0]*1027;fixed=[0]*1027;OPEN=[24,24,24,5,9,5,20,20,20]
 for i,o in enumerate(OFF):
  for t in range(OPEN[i]+1):fixed[o+t]=1
 for h in hs[:n]:
  for t in range(h.n):mask[OFF[h.i]+h.s+t]=1;mask[OFF[h.j]+h.u+t]=1
 out=(C.c_int*1027)();perm=(C.c_int*83)();info=(C.c_int*11)();dll=Smod.native_source();dll.null759.argtypes=[C.c_void_p]*5+[C.c_uint64]+[C.c_void_p]*3
 seed=int(digest([759000000,'null',p['trial'],p['id']])[:16],16)
 from laws882 import ints
 status=dll.null759(a,ints(mask),ints(fixed),ints(OFF),ints(L),seed,out,perm,info);assert status==0,status
 flat=list(out);ct=[flat[o:o+n]for o,n in zip(OFF,L)]
 q=dict(trial=p['trial'],index=p['index'],id=p['id']+'_NULL',parent_id=p['id'],stage=p['stage'],control=True,language=p['language'],book=p['book'],text_kind=p['text_kind'],S=ct,parent_S=p['S'],parent_hash=p['packet_hash'],parent_key_hash=digest(p['key']),source_hash=p['source_hash'],protected_mask=mask,fixed_mask=fixed,P=list(perm),null_info=list(info),null_seed=seed,text_selected_on_outcome=False,build_status='BUILT')
 q['packet_hash']=digest([q['trial'],q['id'],q['stage'],q['parent_hash'],ct]);q['row']=observe(ct);q['row']['LATE5_first_fail']=first_fail(q['row']);return q

def validate_packet(p,full=False):
 assert not p.get('text_selected_on_outcome'),'selection read confirmation'
 assert p.get('build_status')=='BUILT','NOT_BUILT counted as zero'
 S=p['S'];r=p['row'];assert list(map(len,S))==L and all(0<=v<83 for s in S for v in s)
 assert RC.recount_gaps(S)==r['gaps'],'gap value';assert r['doubles']==0,'bank edge causes doubles'
 assert r['closures']==O.closures(r['windows']),'capped closure counter'
 assert bool(r['LATE5'])==(first_fail(r)=='PASS'),'S2 out-of-band cell graded reaching'
 if p['control']:
  assert p['id']==p['parent_id']+'_NULL','null matched wrong cell'
  assert p['parent_hash']==digest([p['trial'],p['parent_id'],p['stage'],p['parent_key_hash'],p['source_hash'],p['parent_S']]),'null matched wrong cell ancestry'
  for i,(old,new)in enumerate(zip(p['parent_S'],S)):
   assert collections.Counter(old)==collections.Counter(new),'null histogram'
   for t in range(len(old)):
    if p['fixed_mask'][OFF[i]+t]:assert new[t]==old[t],'null prefix'
    if p['protected_mask'][OFF[i]+t]:assert new[t]==p['P'][old[t]],'null map'
 else:
  k=p['key'];audit(k)if k.get('tape_route')in ['K','W']else None
  if k.get('tape_route')=='W':assert p['guards']==p['selected_guards']==0,'guard in W fixed/rotating cell'
  guard_total=selected_total=0
  for b,c in zip(p['pt'],S):
   back,g,sel=decode(c,k,wrong_window=p.get('wrong_window',False),swap_delay_window=p.get('swap_delay_window',False));assert back==b,'decoder window or delay';guard_total+=g;selected_total+=sel
  assert(p['guards'],p['selected_guards'])==(guard_total,selected_total),'guard census'
 if full:recount(p)
 return True

def row(p):
 q={f:p[f]for f in ['trial','index','id','stage','language','book','source_hash','packet_hash','text_kind','control']};q.update(p['row']);q.pop('windows',None)
 if p['control']:q.update(parent_hash=p['parent_hash'],parent_id=p['parent_id'])
 else:
  k=p['key'];q.update(guards=p['guards'],selected_guards=p['selected_guards'],tape_hash=k['tape_hash'],route=k.get('tape_route'),d=k['d'],window=k['window'],form=k.get('form',0),price_bits=sum(math.log2(n)for n in k.get('core_attempts',[])))
 return q

def pair(rs,a,b,event='LATE5'):
 av={r['trial']:r for r in rs if r['id']==a};bv={r['trial']:r for r in rs if r['id']==b};w=l=0
 for t in av.keys()&bv.keys():
  x,y=av[t],bv[t];assert x['language']==y['language']and x['source_hash']==y['source_hash'],'paired wrong source'
  if b==a+'_NULL':assert x['packet_hash']==y['parent_hash'],'null wrong cell'
  w+=bool(x[event])and not y[event];l+=bool(y[event])and not x[event]
 return dict(n=len(av.keys()&bv.keys()),wins=w,losses=l,p=exact(w,l))

def primitive(rs,part,selected=None):
 ids=sorted(set(r['id']for r in rs));g={a:dict(n=len(v:=[r for r in rs if r['id']==a]),**{e:sum(bool(r[e])for r in v)for e in ['LATE5','CMm5','JOINT51']})for a in ids};pairs={}
 targets=[c+'_'+t for c in ACELLS if c.endswith('K1')for t in TEXTS]if part=='A'else[c+'_'+t for c in selected for t in TEXTS]
 for a in targets:
  if a not in g:continue
  for b in [a+'_NULL',a.replace('K1','K0')if part=='A'else'G3W3_'+a.rsplit('_',1)[1]]:
   if b in g:
    for event in ['LATE5','JOINT51']:pairs[a+':'+b+':'+event]=pair(rs,a,b,event)
 return dict(groups=g,pairs=pairs)

def decide(z,part,selected=None,controls=True,complete=True,powered=True,reachable=True):
 if not controls:return'FAILED_CONTROL'
 if not complete:return'INCOMPLETE'
 if not powered:return'UNPOWERED'
 if part=='B'and not reachable:return'DELAY_CANNOT_REACH'
 g=z['groups'];p=z['pairs']
 def rate(a,e):return g[a][e]/g[a]['n']
 def above(a,b,e='LATE5'):return p.get(a+':'+b+':'+e,{}).get('n',0)>0 and p[a+':'+b+':'+e]['p']<.002
 if part=='A':
  if any(rate(f'A{F}W0_'+t,'LATE5')>=.5*rate(f'A{F}W1_'+t,'LATE5')for F in [0,1]for t in TEXTS):return'TAPE_ONLY'
  for F in [0,1]:
   for t in TEXTS:
    a=f'A{F}K1_'+t;b=f'A{F}W1_'+t
    if all(rate(a,e)>=.5*rate(b,e)for e in ['LATE5','CMm5'])and above(a,f'A{F}K0_'+t)and above(a,a+'_NULL'):return'K_SUFFICES'
  if all(quarter(g[a:=f'A{F}K1_'+t]['LATE5'],g[a]['n'],g[b:=f'A{F}W1_'+t]['LATE5'],g[b]['n'])for F in [0,1]for t in TEXTS):return'W_NEEDED'
  return'TAPE_MIXED'
 escape=False
 for c in selected:
  for t in TEXTS:
   a=c+'_'+t;b='G3W3_'+t
   if all(rate(a,e)>=.5*rate(b,e)for e in ['LATE5','CMm5'])and above(a,a+'_NULL'):
    escape=True
    if rate(a,'JOINT51')>=4*rate(b,'JOINT51')and above(a,b,'JOINT51'):return'ESCAPES_JOINT'
 if escape:return'ESCAPES'
 if all(quarter(g[a:=c+'_'+t]['LATE5'],g[a]['n'],g[b:='G3W3_'+t]['LATE5'],g[b]['n'])for c in selected for t in TEXTS):return'DELAY_NEEDED'
 return'DELAY_MIXED'

def select(rs):
 assert all(r['stage']=='grid'for r in rs),'selection reading confirmation cohort'
 return [max([f'G{d}W{w}'for w in [1,2,3,5]],key=lambda c:(sum(r['LATE5']for r in rs if r['id']==c+'_SB3L'),sum(r['CMm5']for r in rs if r['id']==c+'_SB3L'),-int(c[-1])))for d in [0,1,2]]

def finalize(records,part,selected=None,selection_rows=None,**flags):
 error=None
 try:
  for p in records:validate_packet(p)
  tapes={}
  for p in records:
   if p['control']or not p['id'].startswith('A'):continue
   group=p['trial'],p['id'][:3],p['text_kind'];h=p['key']['tape_hash'];assert group not in tapes or tapes[group]==h,'paired naming cells have different tapes';tapes[group]=h
  if selection_rows is not None:select(selection_rows)
 except(AssertionError,ValueError,KeyError)as e:error=str(e)
 if error:return dict(label='FAILED_CONTROL',error=error)
 z=primitive([row(p)for p in records],part,selected);z.update(error=None,label=decide(z,part,selected,**flags));return z
