import json,collections,pathlib
from scan683 import clock
D=pathlib.Path(__file__).resolve().parent;clock('reuse_before');rows=[json.loads(x) for x in open(D/'generated/census_rows.jsonl')];arms=['K0','R_6_3','R_8_0','R_6_2','R_4_3'];out={'per_arm':{},'cross_arm':{}}
def inventory(rs,field):
 c=collections.Counter(r[field] for r in rs);return {'unique':len(c),'repeated_values':sum(v>1 for v in c.values()),'rows_in_repeated_values':sum(v for v in c.values() if v>1),'max_multiplicity':max(c.values(),default=0)}
for arm in arms:
 rs=[r for r in rows if r['id']==arm]; s2k=collections.defaultdict(set);k2s=collections.defaultdict(set);pairs=collections.Counter()
 for r in rs:s2k[r['source']].add(r['core']);k2s[r['core']].add(r['source']);pairs[r['source'],r['core']]+=1
 out['per_arm'][arm]={'n':len(rs),'fields':{f:inventory(rs,f) for f in ('source','key','deck','read','shuffle','core')},'sources_with_multiple_cores':sum(len(x)>1 for x in s2k.values()),'cores_with_multiple_sources':sum(len(x)>1 for x in k2s.values()),'repeated_source_core_pairs':sum(v>1 for v in pairs.values())}
base={r['trial']:r for r in rows if r['id']=='K0'}
for arm in arms[1:]:
 rs=[r for r in rows if r['id']==arm];out['cross_arm'][arm]={'n':len(rs),'same_trial_equal':{f:sum(r[f]==base[r['trial']][f] for r in rs) for f in ('source','key','deck','read','shuffle','core')}}
out['all_rows']={f:inventory(rows,f) for f in ('source','key','deck','read','shuffle','core')}
out['all_arm_pair_equal']={}
for i,a in enumerate(arms):
 for b in arms[i+1:]:
  aa={r['trial']:r for r in rows if r['id']==a};bb={r['trial']:r for r in rows if r['id']==b};common=aa.keys() & bb.keys();out['all_arm_pair_equal'][a+'__'+b]={'n':len(common),'equal':{f:sum(aa[t][f]==bb[t][f] for t in common) for f in ('source','key','deck','read','shuffle','core')}}
out['interpretation']='Full-key hash covers arm-specific fields including id and delay. Core means the literal tuple deck/read/S and is not asserted to contain every action or mechanism parameter. Source and core reuse are counted within arms to avoid mistaking paired arm copies for crossed independent trials.'
(D/'REUSE.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');clock('reuse_checkpoint')
