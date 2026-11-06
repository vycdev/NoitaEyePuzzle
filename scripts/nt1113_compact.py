"""Keep tree receipts compact; all full profiles remain in pinned ignored storage."""
from nt1113_common import *
from nt1113_readability import features
def compact(checkpoint_now=True):
 p=read(R/'PILOT1113.json');plant_profiles=[]
 for row in p['plants']+[q for r in p['nulls']for q in r['calls']]:
  out=read(ROOT/row['output']['path']);coverage=out['status']!='CAPPED'and out['complete_leaves']==len(out['top']);row['all_leaves_readability_checked']=coverage;row['all_legal_namings_unreadable']=coverage and not any(features(v['plaintext'])['accepted_v3']for v in out['top'])
  profile=row.pop('depth_profile',None)
  if profile is None:continue
  out=read(ROOT/row['output']['path']);row['full_naming_count_is_exact']=out['status']!='CAPPED';row['total_legal_namings']=out['full_naming_count']if out['status']!='CAPPED'else None;row['known_legal_naming_lower_bound']=max(out['full_naming_count'],int('beam4096'in row));row['zero_probe_leaves_certifies_empty']=False;loss=[d for d in profile if d['visited']>d['legal']]
  row['depth_summary']=dict(deepest_visited=max(d['depth']for d in profile if d['visited']),first_rejected_depth=loss[0]['depth']if loss else None,advance_failures=out['nodes']-sum(d['legal']for d in profile)-out['domain_failures']-out['hall_failures'],domain_failures=out['domain_failures'],hall_failures=out['hall_failures'],full_profile_in=row['output'])
  if 'beam4096'in row:plant_profiles.append(dict(case=row['case'],member=row['member'],columns=['depth','visited','constraint_legal','children','complete_leaves','probe_legal_estimate'],rows=[[d['depth'],d['visited'],d['legal'],d['children'],d['leaves'],d['probe_legal_estimate']]for d in profile if d['visited']or d['probe_legal_estimate']]))
 p['profiles']=pin(G/'pilot_all_rows.json');p['receipt_format']='Full per-depth profiles are in pinned ignored outputs and pilot_all_rows.json; compact first-loss/deepest-node summaries here, plant profiles in TREE_PROFILES1113.json. Search settings and results unchanged.'
 write(R/'PILOT1113.json',p);write(R/'TREE_PROFILES1113.json',dict(plants=plant_profiles,all_full_profiles=pin(G/'pilot_all_rows.json'),definitions='Visited counts every DFS node up to cap; constraint_legal passes all known reads, domain intersections and Hall matching; probe_legal_estimate is the mean Knuth importance weight at that depth. Capped profiles are not full depth censuses. Advance failures reject assigned glyphs outside the read bank. Zero sampled leaves does not certify zero legal namings.'))
 if checkpoint_now:clock('stage2_receipts_compact');checkpoint('stage2 compact tree profiles and pilot wall receipts')
if __name__=='__main__':compact()
