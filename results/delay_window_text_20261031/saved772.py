print('772_SAVED_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base772 import *
import reduce772 as V
LINKS=[(0,59,1,31),(0,59,1,61),(0,59,2,36),(0,59,2,71),(1,31,2,36),(1,61,2,71)]
def conflicts(a,b):
 # Every conflicting pair, recording the earlier endpoint rather than the failure clock.
 return [(i,j)for j in range(len(a))for i in range(j)if(a[i]==a[j])!=(b[i]==b[j])]
def holds(a,b):
 f={};inv={}
 for x,y in zip(a,b):
  if(x in f and f[x]!=y)or(y in inv and inv[y]!=x):return False
  f[x]=y;inv[y]=x
 return True
def window(q,v,hs,n,extend=False):
 i,j,d,s,e=v;pt=q['pt'];ct=q['S'];original=(s,e)
 assert pt[i][s:e]==pt[j][s+d:e+d]
 if extend:
  while s>0 and s+d>0 and pt[i][s-1]==pt[j][s+d-1]:s-=1
  while e<L[i]and e+d<L[j]and pt[i][e]==pt[j][e+d]:e+=1
 a,b=ct[i][s:e],ct[j][s+d:e+d];first=next(k for k in range(len(a)+1)if holds(a[k:],b[k:]));cc=conflicts(a,b)
 detected=any(h.i==i and h.j==j and h.d==d and min(h.t,original[1])-max(h.s,original[0])>=24 for h in hs[:n])
 return dict(pair=[i,j],offset=d,start=s,end=e,length=e-s,imposed_start=original[0],imposed_end=original[1],first_hold_offset=first,first_hold_clock=s+first,detected=detected,suffix_after_delay_holds=holds(a[q['key']['d']:],b[q['key']['d']:]),conflicts=len(cc),earlier_clock_0_2=sum(i<3 for i,j in cc),earlier_clock_later=sum(i>=3 for i,j in cc),earlier_endpoints=dict(collections.Counter(i for i,j in cc)),conflict_pairs=cc)
def old_link(q,link,hs,n):
 i,s,j,u=link;left=0;right=0;pt=q['pt'];ct=q['S']
 while s-left-1>=0 and u-left-1>=0 and pt[i][s-left-1]==pt[j][u-left-1]:left+=1
 while s+right<L[i]and u+right<L[j]and pt[i][s+right]==pt[j][u+right]:right+=1
 a,b,v=s-left,s+right,u-left;length=b-a;aa,bb=ct[i][a:b],ct[j][v:v+length];cc=conflicts(aa,bb);lost=not any(h.i==i and h.j==j and h.d==u-s and h.s<=s and h.t>=s+18 for h in hs[:n]);after=length-q['key']['d'];kind='PASSAGE'if not lost else'TRIM'if length>=24 and after<24 else'SOURCE_UNDER24'if length<24 else'CONFLICT'if cc else'ABSENT_FILTER'
 return dict(length=length,lost=lost,kind=kind,conflicts=len(cc),earlier_clock_0_2=sum(i<3 for i,j in cc),earlier_clock_later=sum(i>=3 for i,j in cc),suffix3_holds=holds(aa[3:],bb[3:]),first_hold=next(k for k in range(length+1)if holds(aa[k:],bb[k:])),pair=[i,j],anchors=[s,u],literal_start=a,conflict_pairs=cc)
def run():
 clock('stage1_before');native();save('STAGE1_ARITHMETIC.json',dict(before_saved_packets=True,condition='For an imposed [s,e), first-hold offset h must satisfy L-h >=24; at L25, h<=1. A guaranteed d3 settle supplies only22 clocks, whereas L>=27 supplies at least24.',L25_max_first_hold_offset=1,L27_max_first_hold_offset=3,guaranteed_length='L-d',no_label_gate=True))
 rs=[V.augment(r)for r in rows(ROOT/'results/clean_class_corner_20261031/generated/main/rows.jsonl')if not r['control']];selected={};want=collections.defaultdict(set)
 for label,test in[('low',lambda r:r['largest']<=5 and r['n5']<4),('high',lambda r:r['largest']<=5 and r['n5']>=16)]:
  ts=[r['trial']for r in rs if r['id']=='R_6_3_W2'and test(r)][:256];assert len(ts)==256;selected[label]=ts
  for t in ts:want[t,'R_6_3_W2'].add('R63/'+label);want[t,'K0_W2'].add('K0/paired_'+label)
 ts=[r['trial']for r in rs if r['id']=='TWIN41_W2'][:256]
 for t in ts:want[t,'TWIN41_W2'].add('TWIN41')
 save('SAVED_SELECTION.json',dict(rule='first serialized rows in requested strata; no pooling',strata=selected,TWIN41=ts,RECOIL2='all64 menu blocks'))
 all_diag=collections.defaultdict(list);link_diag=collections.defaultdict(list);seen=set()
 with(G/'saved_window_diagnostics.jsonl').open('w')as out:
  for folder in[ROOT/'results/clean_class_corner_20261031/generated/main',ROOT/'results/marathon40_20261031/generated/menu']:
   for q in rows(folder/'packets.jsonl'):
    names=want.get((q['trial'],q['id']),set())if folder.name=='main'else({'RECOIL2'}if q['id']=='RECOIL2'else set())
    if not names:continue
    seen.add((q['trial'],q['id']));_,hs,n=R.detect(q['S']);ww=[window(q,w,hs,n)for w in WINDOWS];actual=[window(q,w,hs,n,True)for w in WINDOWS];ll=[old_link(q,l,hs,n)for l in LINKS];v=dict(trial=q['trial'],id=q['id'],names=sorted(names),imposed=ww,maximal_literal=actual,old_links=ll);out.write(canon(v)+'\n')
    for name in names:all_diag[name].append(v);link_diag[name].extend(ll)
 summaries={}
 for name,blocks in all_diag.items():
  flat=[w for b in blocks for w in b['imposed']];bylen={}
  for length in sorted({w['length']for w in flat}):
   v=[w for w in flat if w['length']==length];bylen[str(length)]=dict(n=len(v),detected=sum(w['detected']for w in v),first_hold=describe([w['first_hold_offset']for w in v]),first_hold_counts=dict(collections.Counter(w['first_hold_offset']for w in v)),earlier_clock_0_2=sum(w['earlier_clock_0_2']for w in v),earlier_clock_later=sum(w['earlier_clock_later']for w in v),suffix3_bad=sum(not w['suffix_after_delay_holds']for w in v))
  losses=[sum(not w['detected']for w in b['imposed']if w['length']==25)for b in blocks];ll=link_diag[name];further=[v for v in ll if v['kind']=='CONFLICT'];summaries[name]=dict(n=len(blocks),by_length=bylen,lost_at_least2_short=sum(k>=2 for k in losses),lost_at_least2_short_share=sum(k>=2 for k in losses)/len(losses),short_loss_histogram=dict(collections.Counter(losses)),old_link_kinds=dict(collections.Counter(v['kind']for v in ll)),further_conflicts=dict(n=len(further),earlier_0_2=sum(v['earlier_clock_0_2']for v in further),earlier_later=sum(v['earlier_clock_later']for v in further),suffix3_bad=sum(not v['suffix3_holds']for v in further),first_hold=dict(collections.Counter(v['first_hold']for v in further)),lengths=dict(collections.Counter(v['length']for v in further))))
 lo,hi=summaries['R63/low']['lost_at_least2_short_share'],summaries['R63/high']['lost_at_least2_short_share'];label='TRIM_EXPLAINS'if lo>=.8 and hi<=.2 else'TRIM_PARTIAL'if lo>=.5 and hi<=.4 else'TRIM_NOT'
 save('TRIM_AUDIT.json',dict(label=label,zero_weight=True,low_share=lo,high_share=hi,cells=summaries,old769_further_conflicts=summaries['R63/low']['further_conflicts'],raw_diagnostics_hash=sha(G/'saved_window_diagnostics.jsonl'),scope='imposed merged windows and maximal literal versions both retained',reading_wrong=label=='TRIM_NOT'))
 checkpoint('stage1',label=label,blocks=sum(len(v)for v in all_diag.values()))
if __name__=='__main__':globals()[sys.argv[1]]()
