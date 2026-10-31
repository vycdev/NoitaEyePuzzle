from core752 import *
from site752 import midp,closure_stats,scope
from place752 import placement_label
from main752 import band_cells
from scipy.stats import mannwhitneyu

def extra():
 clock('extra_rebuild_before');d=G/'empty_rebuild';d.mkdir(exist_ok=True);checks={}
 # Rebuild every site-null comparison from sealed saved null statistic rows, no draws.
 z=load(P/'SITE_STRUCTURE.json');new=copy.deepcopy(z)
 for group in ('all','E1W1','E4E5','rest'):
  for red in (False,True):
   scopekey=group+('/no33_64' if red else '/full');ss=scope(load(O/'SITES.json')['surviving'],group);ss=[h for h in ss if not red or h[2]-fork(h[0],h[1])<=32];obs=closure_stats(ss,detail=True);new['observed'][scopekey]=obs
   for family in ('BIN','SHIFT'):
    vals=list(stream(G/('sites_'+group+'_'+str(int(red))+'_'+family+'.jsonl')));v={}
    for f in ('MERGES','merge_rank_loss','largest_nonopening','near_count','fork_conflicts'):v[f]=midp([r[f] for r in vals],obs[f])
    v['map_sides']=[midp([r['map_sides'][i] for r in vals],obs['map_sides'][i]) for i in range(3)];new['nulls'][scopekey+'/'+family]=v
 save('SITE_STRUCTURE.json',new,d);assert objsha(load(d/'SITE_STRUCTURE.json'))==objsha(z);checks['site_comparisons']=True
 power=load(P/'SITE_POWER.json')
 import site752 as site_module
 from native752 import fast
 oldsave=site_module.save;oldclock=site_module.clock;oldprimary=site_module.primary
 site_module.save=lambda n,x,base=d:oldsave(n,x,base);site_module.clock=lambda *a,**k:None;site_module.primary=lambda sites,es:fast(sites,es)['MERGES']
 replay=site_module.power_check();assert objsha(replay)==objsha(power);site_module.save=oldsave;site_module.clock=oldclock;site_module.primary=oldprimary
 for near in z['near_explanations']:
  i,a,b=near['equality'];u=graph(ES+[Geo.siteedge(h['site']) for h in near['site_path']],True);assert u.root(OFF[i]+a)==u.root(OFF[i]+b)
  assert near['disappears_without33_64']==(near['equality'] not in new['observed']['all/no33_64']['near'])
 checks['near_site_paths']=True
 p=float(mannwhitneyu([r['percentile'] for r in power['rows'] if r['group']=='prose'],[r['percentile'] for r in power['rows'] if r['group']=='R0'],alternative='two-sided').pvalue);assert p==power['p'];checks['site_power']=True
 # Every placement paired result/label rebuilt independently from stored measurement rows.
 rr=list(stream(G/'placement/rows.jsonl'));newcomp={};primary={}
 for w in (2,4):
  for m in ('K0','R_6_3'):
   a=[r for r in rr if r['id']==f'SITES_w{w}__'+m]
   for family in ('PERMUTED','BIN','SHIFT'):
    b=[r for r in rr if r['id']==f'{family}_w{w}__'+m];v={f:delta(a,b,f) for f in ('J','R','M','S2')}
    for k,(lo,hi) in enumerate(((1,4),(5,8),(9,16),(17,32),(33,64))):v['bin'+str(k)]=delta([dict(r,ct=sum(r['lag'][lo-1:hi])) for r in a],[dict(r,ct=sum(r['lag'][lo-1:hi])) for r in b],'ct')
    for f in FLOORS:v[f]=delta(a,b,f)
    newcomp[f'{m}/w{w}/{family}']=v
    if w==4:primary[m+'/'+family]=v['J']
 old=load(P/'PLACEMENT_RESULT.json');assert objsha(old['comparisons'])==objsha(newcomp);assert old['label']==placement_label(primary);save('PLACEMENT_RESULT.json',old,d);checks['placement_comparisons_label']=True
 # Plaintext geometry uses saved plan-records, never new samples.
 plans=[q['plan_record'] for q in load(G/'placement/jobs.json')];geometry={};group_bins={}
 for w in (2,4):
  for family in ('SITES','PERMUTED','BIN','SHIFT'):
   v=[p for p in plans if p['family']==family and p['w']==w];key=f'{family}/w{w}';geometry[key]=dict(n=len(v),wanted=qs([p['wanted'] for p in v]),realized=qs([p['realized'] for p in v]),flagged_over5percent=sum(p['flag'] for p in v),MERGES=qs([p['plaintext']['MERGES'] for p in v]),largest=qs([p['plaintext']['largest_nonopening'] for p in v]),histograms=[p['plaintext']['class_histogram'] for p in v],realized_pair_bins={key:qs([p['counts'].get(key,0) for p in v]) for key in sorted(set(k for p in v for k in p['counts']))})
   group_bins[key]={}
   for group in ('all','E1W1','E4E5','rest'):
    group_bins[key][group]=[qs([sum(n for k,n in p['counts'].items() if int(k.split(':')[2])==b and (group=='all' or group=='E1W1' and k.startswith('0:1:') or group=='E4E5' and k.startswith('6:8:') or group=='rest' and not k.startswith(('0:1:','6:8:')))) for p in v]) for b in range(6)]
 save('PLACEMENT_GEOMETRY.json',geometry,d);assert objsha(load(d/'PLACEMENT_GEOMETRY.json'))==objsha(load(P/'PLACEMENT_GEOMETRY.json'));save('PLACEMENT_PAIR_GROUP_BINS.json',dict(status='LATE_DESCRIPTIVE',groups=group_bins,tail_bin='65+'),P);checks['placement_geometry']=True
 # Late named group/bin quota audit, from saved requests and losses.
 from quota_audit752 import build as quota_build
 quota_original=quota_build();quota_rebuilt=quota_build(d);assert objsha(quota_original)==objsha(quota_rebuilt);checks['quota_audit']=True
 # Late descriptive exact split-component accounting, with known-answer fixtures.
 from split_attribution752 import build as split_build
 split_original=split_build();split_rebuilt=split_build(d);assert objsha(split_original)==objsha(split_rebuilt);checks['split_attribution']=True
 # Savedrow report-only tables are rerun in an empty receipt directory.
 import descriptive752 as desc
 original_save=desc.save;desc.save=lambda n,x,base=d:original_save(n,x,base);desc.clock=lambda *a,**k:None;desc.stage5()
 for name in ('RETENTION.json','FAILURE_ATTRIBUTION.json','FRAME_SPLIT.json','SWAP_CROSS_STATUS.json'):
  assert objsha(load(d/name))==objsha(load(P/name));checks[name]=True
 from main752 import power as power_replay
 pp=power_replay();save('POWER.json',pp,d);assert objsha(load(d/'POWER.json'))==objsha(load(P/'POWER.json'));checks['whole_rule_power2000']=True
 if (P/'POWER_ALLOCATION.json').exists():
  aa=load(P/'MAIN_ALLOCATION.json');pp=power_replay(aa['n'],aa['null_n'],aa['arms']);save('POWER_ALLOCATION.json',pp,d);assert objsha(load(d/'POWER_ALLOCATION.json'))==objsha(load(P/'POWER_ALLOCATION.json'));checks['allocation_power']=True
 save('EXTRA_REBUILD.json',dict(status='PASS',canonical_JSON_equal=checks,no_new_draws=True));clock('extra_rebuild_checkpoint')
if __name__=='__main__':extra()
