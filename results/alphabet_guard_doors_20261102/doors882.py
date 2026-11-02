from pipeline882 import *
from scipy.stats import fisher_exact
FOLDS={'en':dict(zip('JQXZ','IKSS')),'fi':dict(zip('BCFQWXZÅ','PKVKVSSO'))}
ALPHABETS={'en':'ABCDEFGHIJKLMNOPQRSTUVWXYZ ','fi':'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '}
LABELS_B=['FAILED_CONTROL','INCOMPLETE','UNPOWERED','NO_KERNEL','KERNEL_WITHOUT_LATE','ESCAPE_BOTH','ESCAPE_A','ESCAPE_G','ESCAPE_MIXED']
def folded(s):
 alpha=ALPHABETS[s['language']];fold=FOLDS[s['language']];target=''.join(c for c in alpha if c not in fold);mapping=[target.index(fold.get(c,c))for c in alpha];q=copy.deepcopy(s);q.update(A=len(target),parent_source_hash=s['source_hash'],fold=fold,fold_alphabet=target,pt=[[mapping[a]for a in b]for b in s['pt']]);q['source_hash']=digest(q['pt']);assert q['A']==(23 if s['language']=='en'else 22);return q

def price_payload(grid,proposed,accepted):
 return dict(grid_size=grid,proposed=proposed,accepted=accepted,grid_bits=math.log2(grid),bits=math.log2(grid)+sum(math.log2(p/a)for p,a in zip(proposed,accepted)))
def check_payload(p):
 validate_packet(p)
 r=p['row'];assert bool(r['JOINT51'])==bool(45<=r['S2']<=95 and first_fail(r)=='PASS'and 2<=r['gaps'][0]<=8 and 3<=r['gaps'][1]<=15 and 18<=r['gaps'][2]<=34),'JOINT51 dropped S2 band'
 if p.get('doors'):
  m=p['doors'];assert m['fold']==(FOLDS[p['language']]if m['folded']else{}),'fold chosen per packet';assert not m['sampler_text_reads'],'sampler read text';assert m['include_startup'],'kernel dropped startup';assert m['arm_status']!='NO_KERNEL','arm graded after NO_KERNEL';assert m['share_test']=='two_sample_fisher','shared reference requires two-sample treatment'
  if 'kernel_value'in m:
   from kernel882 import expected_counts
   want=expected_counts(p['key'],4).tolist();assert max(abs(a-b)for a,b in zip(want,m['kernel_value']))<1e-10,'kernel dropped startup value'
  z=m['price'];expected=price_payload(z['grid_size'],z['proposed'],z['accepted']);assert abs(z['bits']-expected['bits'])<1e-10 and abs(z['grid_bits']-expected['grid_bits'])<1e-10,'price omitted grid'
 return True

@lru_cache(None)
def two(k,n,j,m):
 return float(fisher_exact([[k,n-k],[j,m-j]],alternative='greater').pvalue)if n and m else 1.
def primitivesB(rows,selection):
 groups={a:dict(n=len(v:=[r for r in rows if r['id']==a]),**{e:sum(bool(r[e])for r in v)for e in ['LATE5','CMm5','JOINT51']})for a in sorted(set(r['id']for r in rows))};corners={}
 for cell in selection:
  for t in TEXTS:
   a=cell+'_'+t;b='REF_'+t;n=a+'_NULL'
   if not all(x in groups for x in [a,b,n]):continue
   x,y,z=[groups[q]for q in [a,b,n]];rate=lambda v,e:v[e]/v['n'];pr=two(x['JOINT51'],x['n'],y['JOINT51'],y['n']);pn=two(x['JOINT51'],x['n'],z['JOINT51'],z['n']);ok=rate(x,'JOINT51')>=.02 and rate(x,'JOINT51')>=4*rate(y,'JOINT51')and pr<.002 and pn<.002 and rate(x,'LATE5')>=.5*rate(y,'LATE5')
   corners[a]=dict(reference=b,null=n,JOINT51_rate=rate(x,'JOINT51'),REF_rate=rate(y,'JOINT51'),null_rate=rate(z,'JOINT51'),p_REF=pr,p_null=pn,LATE5_rate=rate(x,'LATE5'),REF_LATE5=rate(y,'LATE5'),passes=ok,arm='A'if cell.startswith('ALPHA')else'G'if cell.startswith('GUARD')else'NAT')
 return dict(groups=groups,corners=corners)
def decideB(z,selection,controls=True,complete=True,powered=True,kernel_status=None):
 if not controls:return'FAILED_CONTROL'
 if not complete:return'INCOMPLETE'
 if not powered:return'UNPOWERED'
 if kernel_status and all(x=='NO_KERNEL'for x in kernel_status.values()):return'NO_KERNEL'
 if not selection:return'KERNEL_WITHOUT_LATE'
 wins={v['arm']for v in z['corners'].values()if v['passes']}
 if 'A'in wins and'G'in wins:return'ESCAPE_BOTH'
 if 'A'in wins:return'ESCAPE_A'
 if 'G'in wins:return'ESCAPE_G'
 if not wins:return'KERNEL_WITHOUT_LATE'
 return'ESCAPE_MIXED'
def finalizeB(packets,selection,**flags):
 try:
  for p in packets:check_payload(p)
 except(AssertionError,KeyError,ValueError)as e:return dict(label='FAILED_CONTROL',error=str(e))
 z=primitivesB([row(p)for p in packets],selection);z.update(label=decideB(z,selection,**flags),error=None);return z
