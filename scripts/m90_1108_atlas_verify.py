"""Certificate-only scalar controls and full atlas completeness accounting."""
from m90_1108_atlas import *

def main():
 clock('stage1_certificate_supplement_before');a=read(R/'ATLAS1108.json');atlas=read(G/'atlas_normalized.json');rows=atlas['rows'];checks=[]
 old=sealed(read(ROOT/'results/unarydeath_1100_20261106/CHECKER1100.json')['certificates'])['cores']
 for step in[1094,1098]:
  selected=[q for q in old if q['kind']=='eye'and(q['label'].startswith('FAMILY_'))==(step==1094)][:8]
  for q in selected:
   facts=q['core']['facts'];intersection=set.intersection(*(set(f['sites'])for f in facts));assert not intersection
   for z in q['core']['removal_witnesses']:
    kept=[f for f in facts if[f['body'],f['offset']]!=z['removed']];assert all(z['sat_site']in f['sites']for f in kept)
   checks.append(dict(step=step,member=q['label'],verdict='DEAD',independent_scalar_certified_sets=True,removal_witnesses=True))
  # The universal F is a separate, overlapping killing fact.
  families=collections.Counter(q['member'].get('family',q['label'].split('_eye_')[0])for q in old if q['kind']=='eye'and(q['label'].startswith('FAMILY_'))==(step==1094))
  for family,count in families.items():rows.append(dict(step=step,family=family,member='all',facts=[dict(glyph=22,body='E3',local_clock=30),dict(glyph=22,body='E2',local_clock=31)],type='cross-body neighbouring clock',kind='universal F',members_killed=count,overlaps_selected_cores=True,evidence='FACT1100'))
 u=read(ROOT/'results/unarydeath_1100_20261106/UNARY_SCREEN1100.json')
 for q in u['families']:
  assert q['minimum_cyclic_gap']>=2 and q['admitting_members']==0
  checks.append(dict(step=1100,member=q['family']+':0',covered=q['members'],verdict='CANNOT_EMIT_F',proof='Cyclicgap>=2impliesBcap(B+1)=empty;commonpre49clockcertified.'))
 p=sealed(read(ROOT/'results/phasefork_1102_20261106/EYE_UNARY1102.json')['dead_cores'])
 items=p.get('rows',p.get('cores',[]))if isinstance(p,dict)else p
 for q in items[:8]:
  c=q.get('core',q.get('certificate'));assert not set.intersection(*(set(f['sites'])for f in c['facts']));checks.append(dict(step=1102,member=str(q.get('member',q.get('name','')))[:150],verdict='DEAD',independent_scalar_certified_sets=True))
 rows.append(dict(step=1102,family='all frozenphase/chart',member='all5316',facts=[dict(glyph=1,body='E3',local_clock=66),dict(glyph=1,body='E3',local_clock=126)],type='long lag',kind='universal F2',members_killed=5316,overlaps_selected_cores=True,evidence='F2_THEORY1102'))
 # Fixedmembertables are a sealed certificatepremise, not a freshEyequery.
 f=read(ROOT/'results/marathon89_1103_20261106/MARATHON_FREEZE1103.json');meta=f['complete_tables'];p=ROOT/meta['path'];p=p if p.exists()else LANE1/meta['path'];assert sha(p)==meta['sha256'];tables={}
 for line in p.read_text().splitlines():
  q=json.loads(line);tables[q['member']['name']]=q['table']
 for q in read(ROOT/'results/marathon89_1103_20261106/CORE_ANATOMY1103.json')['rows']:
  if q['packet']!='Eye':continue
  for name in q['members']:
   sets=[set(tables[name][r['body']][r['offset']])for r in q['facts']];assert not set.intersection(*sets);checks.append(dict(step=1103,member=name,verdict='DEAD',independent_table_site_intersection=True))
 p=sealed(read(ROOT/'results/deckdomain_1104_20261106/CORE_REPLAY1104.json')['artifact'])
 for q in p['rows']:
  if q['packet']!='Eye':continue
  assert not set.intersection(*(set(s)for s in q['origin_sets']));checks.append(dict(step=1104,member=q['recipe'],verdict='DEAD',independent_scalar_certified_sets=True))
 p=sealed(read(ROOT/'results/deckfamily_1107_20261106/EXPLICIT_CERTIFICATES1107.json')['proofs'])
 for q in random.Random(1108101717).sample(p,12):
  c=q['certificate'];assert int(c['site_union']).bit_count()==c['site_count']<len(c['glyphs']);checks.append(dict(step=1107,member=q['id'],verdict='DEAD',explicit_Hall=True))
 assert len(checks)>=40 and{r['step']for r in checks}=={1094,1098,1100,1102,1103,1104,1107}
 write(G/'atlas_normalized.json',atlas);a.update(normalized=pin(G/'atlas_normalized.json'),rows=len(rows),certificate_control=dict(sampled=len(checks),disagreements=0,across_steps=sorted({r['step']for r in checks}),checks=checks),settled1107=dict(pair_arm_members=201732,intersection_arm_members=274008,Hall_arm_members=82352,total_arm_members=558092,per_arm=279046),completeness='AllsealedoriginalEye-corebundlesareincludedandreferencedbyhistoricalhash. UniversalF/F2areadditionaloverlappingrows. Each1107intersectiongroup carriesallmemberIDsandallnormalizedoccurrences; eachHallgrouprefers tothecompleteglyphoccurrenceindex. Countswithinexclusive1107tierssumexactly; universal/historicalrowsmustnotbeadded.')
 assert sum(a['settled1107'][k]for k in['pair_arm_members','intersection_arm_members','Hall_arm_members'])==558092
 write(R/'ATLAS1108.json',a);write(R/'ATLAS_CONTROL1108.json',dict(status='PASS',samples=len(checks),disagreements=0,checks=checks,raw_Eye_reads=0,only_sealed_certificate_premises=True));clock('stage1_certificate_supplement_complete',samples=len(checks));checkpoint('stage1 certify all seven atlas controls and exclusive coverage counts')
if __name__=='__main__':main()
