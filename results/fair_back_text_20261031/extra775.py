"""Zero-weight saved-only supplements, explicitly outside binding cohort."""
from base775 import *
def saved_details():
 clock('stage1_supplement_before');out={}
 p=B.LANE2/'results/floor_multiplicity_20261031/generated/census_main.jsonl';cc=collections.defaultdict(collections.Counter)
 for r in rows(p):
  c=cc[r['id']];c['n']+=1;c['CMm']+=bool(r['CMm']);c['CMm5']+=bool(r['CMm5'])
 out['770_recount']={a:dict(c)for a,c in cc.items()}
 u=R.UF()
 for a,b in BASE_MAP+ORIGINAL_ADDITIONS(3):u.union(a,b)
 g=next(g for g in u.components()if OFF[7]+64 in g);out['BACK3_forced_class_before_sites']=dict(size=len(g),positions=[[i,p-o]for p in g for i,o in enumerate(OFF)if o<=p<o+L[i]])
 roots=read(D/'GIANT_ROOTS.json');data=read(G/'GIANT_BLOCKS.json');v=[r for r in data if r['id']=='R63_W2'and r['largest']>5];wins=collections.Counter();position_intervals={}
 for r in v:
  for i,j,d,s,e in r['joining_windows']:wins[i,j,d]+=1
 for i in range(9):
  pos=collections.Counter(t for r in v for t in r['positions'][str(i)]);position_intervals[str(i)]=dict(top_clocks=pos.most_common(12),range=[min(pos),max(pos)]if pos else None)
 out['R63_W2_largest_above5']=dict(n=len(v),of256=True,overlap=sum(r['overlap']for r in v),joining_pair_offset_counts=[dict(i=i,j=j,offset=d,blocks=n)for(i,j,d),n in wins.most_common(15)],body_clock_peaks=position_intervals,interpretation='The W4/E5 -1 and -2 detected windows overlap in the largest class in139/155 blocks above5 in this fixed saved256 sample. This is an accidental detected overhang on unchanged sources, so removing a forced lead-in cannot guarantee its removal.')
 save('SAVED_SUPPLEMENT.json',dict(classification='LATE_DESCRIPTIVE',weight=0,**out));print(canon({k:v for k,v in out.items()if k!='R63_W2_largest_above5'}),flush=True);checkpoint('stage1_supplement');return dict(passed=True)
