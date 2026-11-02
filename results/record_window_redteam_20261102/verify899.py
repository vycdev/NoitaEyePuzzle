"""Verify preservation, blocked denominators and deliverable consistency."""
import datetime,hashlib,json,pathlib,re,time
P=pathlib.Path(__file__).resolve().parent
R=P.parent.parent
t=time.monotonic();checks={}
for sealname in ['REBUILD_FROZEN.json','PARTIAL_FROZEN.json']:
 seal=json.loads((P/sealname).read_text())
 checks[sealname]={n:hashlib.sha256((P/n).read_bytes()).hexdigest()==h for n,h in seal['files'].items()}
 assert all(checks[sealname].values())
main=json.loads((P/'MAIN.json').read_text());cross=json.loads((P/'CROSS_OBSERVER.json').read_text())
assert main['label']=='BUILD_BLOCKED' and not main['full_899_task_completed']
assert main['fresh_graded_packets']==main['fresh_null_packets']==main['fresh_untouched_packets']==0
for cell,row in main['cells'].items():
 assert row['n']==0 and row['status']=='NOT_RUN'
 for k in ['MAPW','LATE5','CMm5','JOINT51','joint','floor','joint_interval95','null_joint','paired_p','S2_median','deep_bins','first_fail','gap2_12']:assert row[k] is None,(cell,k)
checks['all_unrun_cells_have_no_imputed_counts']=True
assert cross['packets']==28672 and not cross['disagreements'] and not cross['first_differences']
assert len(cross['CONFIRM_aggregate_comparisons'])==18
assert all(all(x.values()) for x in cross['CONFIRM_aggregate_comparisons'].values())
checks['saved_recount_and_confirm_exact']=True
ctrl=json.loads((P/'CONTROLS.json').read_text());assert not ctrl['full_stage2_pass'] and ctrl['REAL']['n_per_machine']==0
assert all(x['final_label']=='FAILED_CONTROL' and x['detected'] and not x['full_card_stage2_credit'] for x in ctrl['mutations'].values())
checks['diagnostics_cannot_be_misread_as_full_controls']=True
agreement=json.loads((P/'AGREEMENT.json').read_text());assert agreement['status']=='NOT_RUN'
assert all(v['n']==0 and v['p'] is None for c in agreement['comparisons'].values() for v in c.values())
key=json.loads((P/'KEY_ROUNDTRIPS.json').read_text());assert key['counts']==key['distinctKeys']=={'I_ARC':64,'K_N1':64};assert sum(key['doubles'].values())==0
checks['vendor_controls']=True
for manifest in ['GENERATED_MANIFEST.json','INPUT_PINS.json']:
 for row in json.loads((P/manifest).read_text())['files']:
  p=pathlib.Path(row['path']);p=p if p.is_absolute() else R/p
  h=hashlib.sha256()
  with p.open('rb') as f:
   for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
  assert p.stat().st_size==row['bytes'] and h.hexdigest()==row['sha256'],str(p)
 checks[manifest]=True
# Every relative report link resolves; external source links are left as URLs.
report=(R/'notes/RECORD_WINDOW_REDTEAM_20261102.md').read_text()
for target in re.findall(r'\]\(([^)]+)\)',report):
 if not target.startswith(('https://','http://')):assert ((R/'notes')/target).resolve().exists(),target
checks['report_links']=True
checks['no_ledger_change_requested']=True
checks['total_seconds']=time.monotonic()-t
(P/'VALIDATION.json').write_text(json.dumps({'status':'PASS_FOR_PARTIAL_DELIVERABLES_ONLY','checks':checks,'does_not_pass_full_research_gate':True},indent=2)+'\n')
print(json.dumps({'validation':'PASS_FOR_PARTIAL_DELIVERABLES_ONLY','seconds':checks['total_seconds']},indent=2))
