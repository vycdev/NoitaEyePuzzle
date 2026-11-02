from common886 import *
from sampler886 import encrypt,audit,ints
from rebuild886 import fold,FOLDS
from decoder886 import decode
from observe886 import observe,all_cycles,O
from scipy.stats import fisher_exact
from functools import lru_cache
CELLS=['REF','AW03','AW33','AK03','AK33'];TEXTS=['SB3L','FSL'];GRID=1280
EVENTS=['LATE5','CMm','CMm5','JOINT51','gap_box','gap2_le5','gap4_ge26']
def price(proposed,accepted,grid=GRID):
 return dict(grid_size=grid,grid_bits=math.log2(grid),proposed=proposed,accepted=accepted,action_bits=sum(math.log2(p/a)for p,a in zip(proposed,accepted)),total_bits=math.log2(grid)+sum(math.log2(p/a)for p,a in zip(proposed,accepted)))
def first_fail(r):
 b=r['bins'];return next((s for yes,s in [(r['S2']<45,'S2<45'),(r['S2']>95,'S2>95'),(b[0]>6,'bin0>6'),(b[1]<8,'bin1<8'),(b[2]>24,'bin2>24'),(b[3]<28,'bin3<28'),(b[4]>24,'bin4>24')]if yes),'PASS')
def packet(s,k,cell,text,stage,prices):
 folded=cell!='REF';pt=fold(s['pt'],s['language'])if folded else s['pt'];S,g=encrypt(k,pt)
 p=dict(trial=s['trial'],index=s['index'],language=s['language'],book=s['book'],cell=cell,text=text,id=cell+'_'+text,stage=stage,control=False,build_status='BUILT',parent_pt=s['pt'],pt=pt,fold=FOLDS[s['language']]if folded else{},fold_timing='before_encryption',key=k,S=S,guards=g[0],selected_guards=g[1],source_hash=s['source_hash'],plan_hash=s['plan_hash'],prices=prices,share_test='two_sample_fisher')
 p['packet_hash']=digest([p['trial'],p['id'],p['source_hash'],S]);p['row']=observe(S);return p
def null(p):
 from source886 import A870
 dll=A870.T.S.native_source();dll.null759.argtypes=[C.c_void_p]*5+[C.c_uint64]+[C.c_void_p]*3
 flat=sum(p['S'],[]);mask=[0]*1027;fixed=[0]*1027;opening=[24,24,24,5,9,5,20,20,20]
 for i,o in enumerate(OFF):
  for t in range(opening[i]+1):fixed[o+t]=1
 for i,j,d,s,t in p['row']['windows']:
  for x in range(s,t):mask[OFF[i]+x]=1;mask[OFF[j]+x+d]=1
 out=(C.c_int*1027)();perm=(C.c_int*83)();info=(C.c_int*11)();ns=seed('759-null',p['stage'],p['trial'],p['id'])
 z=dll.null759(ints(flat),ints(mask),ints(fixed),ints(OFF),ints(L),ns,out,perm,info);assert z==0,('null759',z)
 S=[list(out[o:o+n])for o,n in zip(OFF,L)]
 q=dict(trial=p['trial'],index=p['index'],language=p['language'],book=p['book'],cell=p['cell'],text=p['text'],id=p['id']+'_NULL',stage=p['stage'],control=True,build_status='BUILT',S=S,parent_S=p['S'],parent_hash=p['packet_hash'],mask=mask,fixed=fixed,P=list(perm),null_info=list(info),null_seed=ns,source_hash=p['source_hash'],share_test='two_sample_fisher')
 q['packet_hash']=digest([q['trial'],q['id'],q['parent_hash'],S]);q['row']=observe(S);return q
def validate(p,full_decoder=True):
 assert p['build_status']=='BUILT','NOT_BUILT is not zero'
 S=p['S'];r=p['row'];assert list(map(len,S))==L and all(0<=a<83 for s in S for a in s)
 assert r['doubles']==sum(a==b for s in S for a,b in zip(s,s[1:]))==0,'double'
 assert r['closures']==all_cycles(r['windows']),'capped closure counter'
 assert r['closures_m']==all_cycles(O.merged([dict(i=i,j=j,d=d,s=s,t=t)for i,j,d,s,t in r['windows']])),'capped merged closure'
 assert bool(r['LATE5'])==(first_fail(r)=='PASS'),'LATE5 clauses'
 assert bool(r['JOINT51'])==bool(first_fail(r)=='PASS'and 2<=r['gaps'][0]<=8 and 3<=r['gaps'][1]<=15 and 18<=r['gaps'][2]<=34),'JOINT51 S2'
 assert p['share_test']=='two_sample_fisher','shared REF is sampled'
 if p['control']:
  for i,(old,new)in enumerate(zip(p['parent_S'],S)):
   assert collections.Counter(old)==collections.Counter(new),'null histogram'
   for t,(a,b)in enumerate(zip(old,new)):
    if p['fixed'][OFF[i]+t]:assert a==b,'null prefix'
    if p['mask'][OFF[i]+t]:assert b==p['P'][a],'null protected map'
  return True
 k=p['key'];audit(k)
 assert p['fold_timing']=='before_encryption','fold after encryption'
 assert p['fold']==(FOLDS[p['language']]if p['cell']!='REF'else{}),'packet-chosen fold'
 expected=fold(p['parent_pt'],p['language'])if p['cell']!='REF'else p['parent_pt'];assert p['pt']==expected,'fold ancestry'
 z=p['prices'];want=price(z['proposed'],z['accepted'],z['grid_size']);assert z['grid_size']==(1 if p['cell']=='REF'else GRID)and abs(z['grid_bits']-want['grid_bits'])<1e-12 and abs(z['total_bits']-want['total_bits'])<1e-12,'price missing grid'
 assert k['route']==('K'if p['cell'].startswith('AK')else'W'),'wrong route'
 if full_decoder:
  counts=[0,0]
  for a,b in zip(p['pt'],S):
   back,g,h=decode(b,k);assert back==a,'round trip/guard application';counts=[counts[0]+g,counts[1]+h]
  assert counts==[p['guards'],p['selected_guards']],'guard census'
 if k['route']=='W':assert p['guards']==p['selected_guards']==0,'W legality/guard'
 return True
def row(p):
 r={k:p[k]for k in ['trial','index','language','book','cell','text','id','stage','control','build_status','source_hash','packet_hash']};r.update(p['row']);r.pop('windows');r.pop('component_sizes',None)
 if not p['control']:r.update(guards=p['guards'],selected_guards=p['selected_guards'])
 return r
def counts(rows):
 return {a:dict(n=len(v:=[r for r in rows if r['id']==a]),**{e:sum(bool(r[e])for r in v)for e in EVENTS})for a in sorted(set(r['id']for r in rows))}
@lru_cache(None)
def fisher(k,n,j,m,side='greater'):
 return float(fisher_exact([[k,n-k],[j,m-j]],alternative=side).pvalue)if n and m else 1.
def corners(g):
 out={}
 for c in CELLS[1:]:
  for t in TEXTS:
   a=c+'_'+t;ref='REF_'+t;nu=a+'_NULL'
   if any(x not in g or not g[x]['n']for x in [a,ref,nu]):continue
   x,y,z=(g[q]for q in [a,ref,nu]);rx=x['JOINT51']/x['n'];ry=y['JOINT51']/y['n'];pr=fisher(x['JOINT51'],x['n'],y['JOINT51'],y['n']);pn=fisher(x['JOINT51'],x['n'],z['JOINT51'],z['n'])
   out[a]=dict(rate=rx,REF_rate=ry,null_rate=z['JOINT51']/z['n'],p_REF=pr,p_null=pn,passes=rx>=.02 and rx>=4*ry and pr<.002 and pn<.002 and x['LATE5']/x['n']>=.5*y['LATE5']/y['n'])
 return out
def labels(g,prices,old,controls=True,complete=True,powered=True,built=None,byte_defect=False):
 if not controls:return dict(A='FAILED_CONTROL',B='FAILED_CONTROL')
 if not complete:return dict(A='INCOMPLETE',B='INCOMPLETE')
 z=corners(g);AW=[a for a,q in z.items()if a.startswith('AW')and q['passes']]
 if byte_defect or not AW:A='REBUILD_DIFFERS'
 else:
  agreed=[]
  for c in sorted({a.split('_')[0]for a in AW}):
   agreed.append(all(fisher(g[c+'_'+t]['JOINT51'],g[c+'_'+t]['n'],old[c+'_'+t]['JOINT51'],old[c+'_'+t]['n'],'two-sided')>.002 for t in TEXTS))
  A='REBUILD_AGREES'if any(agreed)else'REBUILD_MIXED'
 if not powered:B='UNPOWERED'
 elif built is not None and not any(built):B='NOT_BUILT'
 elif any(q['passes']and a.startswith('AK')and max(prices[str(A)]['total_bits']for A in [22,23])<=43 for a,q in z.items()):B='K_ENTERS'
 else:
  weak=[]
  for c in ['AK03','AK33']:
   for t in TEXTS:
    a=c+'_'+t;x=g.get(a)
    if not x:weak.append(False);continue
    best=max((g['AW03_'+t],g['AW33_'+t]),key=lambda y:y['JOINT51']/y['n']);weak.append(x['JOINT51']/x['n']<.5*best['JOINT51']/best['n']and fisher(x['JOINT51'],x['n'],best['JOINT51'],best['n'],'less')<.002)
  B='W_ONLY'if AW and all(weak)else'K_MIXED'
 return dict(A=A,B=B)
def finalize(packets,prices,old,**kw):
 try:
  for p in packets:validate(p)
 except(AssertionError,ValueError,KeyError,IndexError)as e:return dict(A='FAILED_CONTROL',B='FAILED_CONTROL',error=str(e))
 g=counts([row(p)for p in packets]);return dict(**labels(g,prices,old,**kw),groups=g,corners=corners(g),error=None)
