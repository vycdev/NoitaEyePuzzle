"""Compact closeout and preservation checks, no new research search."""
import ast
import json
from pathlib import Path
import re
import subprocess
import sys
import near_class_hybrid_20261025 as N
from near_class_hybrid_20261025 import ROOT,OUT,GEN,get,put,guard,stamp,sha,csvout

def summary():
    guard('summarize completed finite menu and exact coverage');p=get('PROTOCOL.json');rows=list(__import__('csv').DictReader((OUT/'ALL_CELL_FITS.csv').open(encoding='utf8')));fresh=get('FRESH_ANALYSIS.json')['rows'];net=get('NETWORK_ANALYSIS.json')['rows'];rob=list(__import__('csv').DictReader((OUT/'TRAINING_ROBUSTNESS.csv').open(encoding='utf8')))
    def key(r):return (r['family'],int(r['cell']))
    fmap={key(r):r for r in fresh};nmap={key(r):r for r in net};rmap={key(r):r for r in rob};best=[];mainsets=freshsets=all83=0
    for f in p['families']:
        row=min((r for r in rows if r['family']==f),key=lambda r:float(r['distance']));fr=fmap[key(row)];nr=nmap[key(row)]
        best.append(dict(family=f,cell=int(row['cell']),source=row['source'],genealogy=row['genealogy'],mode=row['mode'],rate=float(row['rate']),distance=float(row['distance']),original_p=fr['original532_p'],mask_p=fr['frozen_complete_mask_HMM_p'],offset_p=fr['shifted_isomorphs_p'],primary_joint_p=fr['joint_p'],secondary_joint_p=nr['secondary_joint_p'],components_bonferroni=fr['component_bonferroni'],base_groups_bonferroni=fr['any_base_group_bonferroni'],network_p=nr['network_upper_p'],fresh_center_distance=float(rmap[key(row)]['fresh4096_center_distance'])))
        for c in p['cells']:
            r=get('main_'+f+'_'+str(c['id'])+'.json');assert r['status']=='COMPLETE' and r['zeroDoubles'];mainsets+=r['sets'];all83+=r['all83']
    for s in get('SELECTION.json')['selected']:
        r=get('fresh_'+s['family']+'_'+str(s['cell'])+'.json');assert r['status']=='COMPLETE' and r['zeroDoubles'];freshsets+=r['sets']
        early='generated/EARLY_METRIC_'+s['family']+'_'+str(s['cell'])+'.json'
        if (OUT/early).exists():assert get(early)==get('generated/METRIC_'+s['family']+'_'+str(s['cell'])+'.json')
    accepted=[r for r in fresh if r['joint_p']>.05 and r['component_bonferroni']>.05 and r['any_base_group_bonferroni']>.05 and nmap[key(r)]['secondary_joint_p']>.05 and nmap[key(r)]['network_upper_p']>.05]
    hybrids=[r for r in best if not r['family'].startswith(('shared_','full_'))];winner=min(hybrids,key=lambda r:r['distance']);swapwinner=min((r for r in hybrids if r['family'].startswith('swap')),key=lambda r:r['distance']);baseline=next(r for r in best if r['family']=='shared_2');old=json.loads((ROOT/'results/related_text_models_20261025/SELECTION.json').read_bytes());prior=min((r for r in old['best_by_family'] if r['family'] not in ('recency_broad','recency_far')),key=lambda r:r['distance'])
    # The best admissible older family is shared2; explicitly precluded recency is diagnostic only.
    assert prior['family']=='shared_2'
    csvout('BEST_BY_FAMILY.csv',best)
    put('SUMMARY.json',dict(status='COMPLETE',created_utc=stamp(),main_nine_message_sets=mainsets,fresh_nine_message_sets=freshsets,encoded_main_fresh_messages=9*(mainsets+freshsets),main_full83_sets=all83,feature_columns=564,full_feature_cells=(mainsets+freshsets)*564,main_cells=len(rows),families=len(p['families']),source_cells=len(p['cells']),fresh_selected_laws=len(fresh),null_sets=256,preflight_sets=34,single_edit_pairs=34816,network_replay_sets=len(fresh)*(256+4096),network_replays_independent_set_credit=0,best_by_family=best,best_hybrid=winner,best_swap=swapwinner,best_k=int(swapwinner['family'][4]),previous_best_eligible=prior,aggregate_distance_improvement_over_prior_fraction=(prior['distance']-winner['distance'])/prior['distance'],aggregate_distance_improvement_over_fresh_two_class_fraction=(baseline['distance']-winner['distance'])/baseline['distance'],fresh_center_improvement_over_two_class_fraction=(baseline['fresh_center_distance']-winner['fresh_center_distance'])/baseline['fresh_center_distance'],selected_laws_passing_declared_checks=[dict(family=r['family'],cell=r['cell']) for r in accepted],winner_passes=key(winner) in {key(r) for r in accepted},original_key_fits=0,original_key_gate_credit_or_change=0,readable_eye_texts=0,tier2_promotions=0,next='Replicate the frozen winning near-class law on independent English/Finnish corpora with the same complete-mask and isomorph controls, without Eye-key fitting.'))
    print(json.dumps(get('SUMMARY.json')),flush=True)
def provenance():
    guard('source-version and frozen analysis provenance audit');pins=get('PROTOCOL.json');assert sha((ROOT/'scripts/near_class_hybrid_20261025.cjs').read_bytes())==pins['source_sha256'];baseline=GEN/'source_versions/near_class_hybrid_20261025.py';old=ast.parse(baseline.read_text(encoding='utf8'));new=ast.parse((ROOT/'scripts/near_class_hybrid_20261025.py').read_text(encoding='utf8'));oldf={n.name:ast.dump(n,include_attributes=False) for n in old.body if isinstance(n,ast.FunctionDef)};newf={n.name:ast.dump(n,include_attributes=False) for n in new.body if isinstance(n,ast.FunctionDef)};frozen=['physical','offsets','burst','load','score','frozen_hmm','markov_fit','markov_loss','components','build_metric','joint','analyze','fresh_analysis','queue']
    for n in frozen:assert oldf[n]==newf[n],n
    files=['scripts/near_class_hybrid_20261025.cjs','scripts/near_class_hybrid_20261025.py','scripts/near_class_hybrid_diagnostics_20261025.cjs','scripts/near_class_hybrid_network_20261025.cjs','scripts/near_class_hybrid_network_20261025.py','scripts/near_class_hybrid_closeout_20261025.py'];sources=[]
    for p in files:
        b=(ROOT/p).read_bytes();h=sha(b);dest=GEN/'source_versions'/(Path(p).stem+'_'+h[:12]+Path(p).suffix)
        if not dest.exists():dest.write_bytes(b)
        sources.append(dict(path=p,sha256=h,bytes=len(b)))
    put('FINAL_SOURCE_AUDIT.json',dict(status='PASS',frozen_functions_unchanged=frozen,main_producer_matches_initial_protocol=True,sources=sources,helper_additions='Diagnostic-only early pipeline, focused robustness, supplemental network audit and closeout; no source/key/primary metric changes.',created_utc=stamp()));print(json.dumps(dict(status='PASS',frozen_functions=len(frozen),sources=len(sources))),flush=True)
def checks():
    guard('final compact JSON, report links and daily-summary checks');files=list(OUT.glob('*.json'));[json.loads(p.read_bytes()) for p in files];report=ROOT/'notes/NEAR_CLASS_HYBRID_20261025.md';links=re.findall(r'\]\(([^)]+)\)',report.read_text(encoding='utf8'))
    for link in links:
        if '://' in link:continue
        assert (report.parent/link.split('#')[0]).resolve().is_file(),link
    top=(ROOT/'notes/IDEAS.md').read_text(encoding='utf8').split('\n\n',1)[0].splitlines();assert len(top)==5 and all(x.endswith('.') for x in top),top
    for p in ROOT.glob('scripts/near_class_hybrid*.py'):ast.parse(p.read_text(encoding='utf8'))
    for p in ROOT.glob('scripts/near_class_hybrid*.cjs'):subprocess.run(['node','--check',str(p)],cwd=ROOT,check=True,capture_output=True)
    ignore=subprocess.run(['git','check-ignore','results/near_class_hybrid_20261025/generated/tmp','results/near_class_hybrid_20261025/generated/main_shared_1_0.f32'],cwd=ROOT,capture_output=True,text=True);assert ignore.returncode==0
    put('PRECOMMIT_CHECKS.json',dict(status='PASS',compact_json_files=len(files),report_links=len(links),daily_summary_lines=5,syntax='All task Python AST parses and Node --check pass.',generated_ignored=True,map_build_and_tests='Run separately as required after ledger edits.',artifact_budget='Run separately on final exact staged paths.',created_utc=stamp()));print(json.dumps(get('PRECOMMIT_CHECKS.json')),flush=True)
if __name__=='__main__':globals()[sys.argv[1]]()
