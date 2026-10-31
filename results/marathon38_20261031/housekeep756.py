import sys,pathlib,re,os
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common756 import *
clock('ledger_delivery_before',True)
assert(ROOT/'notes/MARATHON38_20261031.md').exists();assert load(P/'VALIDATION.json')['status']=='PASS';assert load(P/'STAGE1_REBUILD.json')['status']=='PASS'
cat=load(P/'CATALOG.json');tab=load(P/'MENU_TABLES.json');ideas=load(P/'UNBUILT_IDEAS.json');ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();summary='On October 31, I tested whether message machines can create the observed return pattern while the hidden letters differ at all published return sites.\nNo readable unknown text appeared, and no Eye key or machine was fitted.\nCounting each opening-tree event once changed the apparent early rise, while the repeated-group advantage had mixed causes.\nAll three new tested machines kept a detected map passage and avoided repeated adjacent labels, but their return totals stayed well below the required range.\nThe next task is to explain unequal-letter returns with a small event-level model before trying another machine.\n\n'
body=old[old.index('## '):];block=['## Step756 — Marathon38, unequal-site strictR0 and distinct events','','|Date / Tier / ID|Hypothesis / expected observation / nearest row|Result and scope|','|---|---|---|']
for r in cat['laws']:
 test='Predict S2='+str(r['prediction']['R0_S2'])+', J='+str(r['prediction']['J'])+'; '+r['algorithm']+' Nearest '+r['nearest']+'.'
 if r['empirical_candidate']:
  z=tab[r['id']+'/all'];res='NO_ELIGIBLE_ARM;64 paired32EN32FI strictR0 blocks, median S2='+f"{z['S2']['median']:g}"+', E8='+f"{z['E8']['median']:.6g}"+', bins='+str([x['median']for x in z['bins']])+', J='+f"{z['J']['median']:g}"+', floors='+str([z['floors'][f]['count']for f in FLOORS])+', joint='+str(z['joint']['count'])+'/64, CM0/64 exact95 upper.0560091; no doubles, map detected64/64.'
 elif r['built']:res='MECHANICAL_ONLY:8 native cases and1536 prime words; independent channel replay, no source-level cohort or negative coverage.'
 else:res='UNBUILT/UNTESTED:source intervention outside this machine-only menu;0 empirical/exclusion coverage.'
 block.append('|2026-10-31 /Tier1 /756-'+r['id']+'|'+test+' Scoped-new='+str(r['scoped_new'])+'.|'+res+' [Report](MARATHON38_20261031.md).|')
block += ['|2026-10-31 /Tier1 /756-events|Opening-tree node pairs once per clock; all2048 saved752 blocks perarm; compare exposed Eye scalars only.|REPORT_ONLY:Eye4/9/13/30/17 over50/62/148/514/1152; E8=13/56; raw/event variance and quantiles retained; literal-pair versus full-triple deletion scopes distinguished.|','|2026-10-31 /Tier1 /756-Jgap|Account for each saved w2/w4 SITES-minus-BIN/SHIFT/PERMUTED gap before cipher naming; exact represented+split−merge identity.|WHY_MIXED; no one contribution passes70% across required w4 contrasts; SITES w4 S2=107–116 aboveband; w2 gaps4.5–9.5 againstBIN/SHIFT, reversed againstPERMUTED.|','|2026-10-31 /Tier1 /756-clusters|Known-plaintext split on same64prose/64R0 K0 controls; same-clock event components of>=3 nodes.|CLUSTER_POWER_OK,p=5.80743e-17; Eye30/73=.410959, descriptive. Ancillary cluster columns briefly serialized in event table before power table; ordering qualification retained, no selection/weight.|','|2026-10-31 /Tier1 /756-validation|Physical independent channel;16balanced slow blocks;8seed blocks; all rows/tables/2000resamples empty rebuild; sealed controls.|PASS numerical validation:384 originals/394368chars,96slow packets,48 complete regenerated objects; all16896 prime words independently replay. Stage1 all saved tables canonical rebuild. Prospective Stage4–6 controls and own-null cohorts NOT_APPLICABLE after explicit empty menu, no power/instrument claim.|']
for a in BASES:
 z=tab[a+'/all'];block.append('|2026-10-31 /Tier1 /756-reference-'+a+'|Same64 strictR0 sources/trial keys, unchanged pinned machine; report-only reference.|S2='+f"{z['S2']['median']:g}"+', E8='+f"{z['E8']['median']:.6g}"+', J='+f"{z['J']['median']:g}"+', joint='+str(z['joint']['count'])+'/64, CM0/64 exact95 upper.0560091; no own null under empty-menu branch.|')
for i in ideas:block.append('|2026-10-31 /Tier1 /756-'+i['id']+'|'+i['proposal']+'|UNBUILT/UNTESTED;'+str(i['minutes'])+'min; subjective plausibility'+str(i['plausibility'])+', cheapness×plausibility'+f"{i['rank_score']:.3f}"+';0 empirical/exclusion coverage.|')
block+=['|2026-10-31 /Tier1 /756-scoreboard|Frozen owner first-match and lead-only ranking rule.|NO_ELIGIBLE_ARM; zero automatic or recommended score change; no Eye key bits, family exclusion, recovery credit or readable unknown text.|','','NEXT: Derive and validate an event-level off-diagonal return kernel for unequal plaintext on fresh prime-size controls.','']
fold=[];incoming=G/'incoming_step755_IDEAS_ROWS.md';pending=ROOT/'notes/pending/step755_IDEAS_ROWS.md'
if incoming.exists():
 blob=incoming.read_text();digest=sha(incoming);marker='<!-- step756 origin pending fold:step755_IDEAS_ROWS.md sha256:'+digest+' -->'
 if marker not in body:
  def link(m):
   u=m[1]
   if '://'in u or u.startswith('#'):return m[0]
   return ']('+os.path.relpath((ROOT/'notes/pending'/u).resolve(),ROOT/'notes')+')'
  fixed=re.sub(r'\]\(([^)]+)\)',link,blob);block+=['## Step756 received administrative handoff',marker,'',fixed,'']
 if pending.exists():assert sha(pending)==digest;pending.unlink()
 fold.append(dict(path='notes/pending/step755_IDEAS_ROWS.md',sha256=digest,bytes=incoming.stat().st_size,origin_commit=(G/'fold_origin_commit.txt').read_text().strip(),scope='Only designated pending rows read; no755 note/result opened.'))
assert '## Step756 —'not in body
ledger.write_text(summary+'\n'.join(block)+'\n'+body)
save('DELIVERY_LEDGER_FOLD.json',dict(status='PASS',rows=fold,folded=len(fold),daily_summary_sentences=5,own_law_rows=12,unbuilt_queue_rows=5,AGENTS_unchanged=True))
p=ROOT/'data/research-map.json';data=load(p);node=next(n for n in data['nodes']if n['id']=='k0-source-side-lateness')
node['observed']+=' Step756 Marathon38:12 laws/6 scoped new; strict R0 enforces no plaintext ties at all83 published sites while preserving map. Three64-block arms have S2=22/20/24 and no eligible45–95 median;0/64CM each, no doubles, map detected64/64. Distinct Eye event bins4/9/13/30/17 and E8=13/56; saved752 placement attribution WHY_MIXED, cluster CLUSTER_POWER_OK with Eye30/73, all report-only.'
node['limits']+=' Step756 is conditional on map equality and unequal text at the83 exposed return sites. No instrument/power/pilot/main or measured null follows its explicit empty-menu branch. Event/cluster and law choices are post hoc; cluster-column ordering qualification and all prior study limits are retained. Numerical validation passes; no score, key-bit or recovery change.'
node['next']='Derive and validate an event-level off-diagonal return kernel for unequal plaintext on fresh prime-size controls before another machine cohort.'
node['evidence'] +=[dict(path='notes/MARATHON38_20261031.md',label='Step756 strictR0 empty menu, distinct events and mixed placement attribution'),dict(path='results/marathon38_20261031/VALIDATION.json',label='Step756 physical, slow/BFS, seed and2000-resample replay')]
p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n');clock('ledger_delivery_checkpoint',True)
