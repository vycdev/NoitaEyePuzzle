import pathlib,json,hashlib,datetime
O=pathlib.Path(__file__).resolve().parent; root=pathlib.Path('/Users/vycdev/code'); dirs={'140':root/'NoitaEyePuzzle-lane2/results/tc_lag_profile_20261029','121':root/'NoitaEyePuzzle-lane2/results/tc_late_onset_20261029','124':root/'NoitaEyePuzzle-lane4/results/marathon12_20261029','119':root/'NoitaEyePuzzle-lane9/results/static_bias_redteam_completion_20261029','126':root/'NoitaEyePuzzle-lane13/results/two_class_sequenced_redteam_20261029','117':root/'NoitaEyePuzzle-lane12/results/tiny_tracker_solver_20261029','101':root/'NoitaEyePuzzle-lane2/results/marathon10_20261029'}
chosen={'140':['PROTOCOL.json','PROTOCOL.sha256','shape.py','HAND_FIXTURE.json','STAGE1_SEAL.json','GENERATED_MANIFEST.json','REPRODUCE.md','SAVED_CHECKS.json','generated/saved_shape_scores.jsonl'],'121':['protocol.json','protocol.sha256','GENERATED_MANIFEST.json','REPRODUCE.md','generated/confirm_packets.jsonl','generated/confirm_scores.jsonl','generated/pilot_packets.jsonl','generated/pilot_scores.jsonl'],'124':['protocol.json','protocol.sha256','GENERATED_MANIFEST.json','REPRODUCE.md','generated/confirm_packets.jsonl','generated/confirm_scores.jsonl'],'119':['PROTOCOL.json','PROTOCOL.sha256','GENERATED_MANIFEST.json','REPRODUCE.md','generated/confirm_packets.jsonl','generated/confirm_detected.jsonl'],'126':['PROTOCOL.json','PROTOCOL.sha256','GENERATED_MANIFEST.json','REPRODUCE.md','generated/confirm_packets.jsonl','generated/confirm_scores.jsonl'],'117':['PROTOCOL.json','PROTOCOL.sha256','GENERATED_MANIFEST.json','REPRODUCE.md','MAIN_SEALED.json'],'101':['PROTOCOL.json','PROTOCOL.sha256','GENERATED_MANIFEST.json','REPRODUCE.md','generated/confirm_packets.jsonl','generated/confirm_scores.jsonl']}
notes={'124':'MARATHON12_20261029.md','119':'STATIC_BIAS_REDTEAM_COMPLETION_20261029.md','126':'TWO_CLASS_SEQUENCED_REDTEAM_20261029.md','117':'TINY_TRACKER_SOLVER_20261029.md','101':'MARATHON10_20261029.md'}
def pin(p):
 if not p.exists():return {'path':str(p),'status':'MISSING'}
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'status':'OK'}
files=[]
for k,d in dirs.items():
 for f in chosen[k]:files.append(pin(d/f))
for k,n in notes.items():files.append(pin(dirs[k].parents[1]/'notes'/n))
for k,d in dirs.items():
 proto=d/('protocol.json' if k in ('121','124') else 'PROTOCOL.json'); sha=d/('protocol.sha256' if k in ('121','124') else 'PROTOCOL.sha256');expected=sha.read_text().split()[0];assert pin(proto)['sha256']==expected,(k,'protocol')
 manifest=json.loads((d/'GENERATED_MANIFEST.json').read_text());lookup={pathlib.Path(x['path']).name:x for x in manifest['files']}
 for f in chosen[k]:
  if f.startswith('generated/'):
   actual=pin(d/f);entry=lookup[pathlib.Path(f).name];assert actual['status']=='OK' and actual['sha256']==entry['sha256'] and actual['bytes']==entry['bytes'],(k,f)
seal=json.loads((dirs['140']/'STAGE1_SEAL.json').read_text())
for x in seal['files']:
 if pathlib.Path(x['path']).name in ('saved_shape_scores.jsonl','HAND_FIXTURE.json','SAVED_CHECKS.json'):
  p=dirs['140']/('generated/'+pathlib.Path(x['path']).name if 'generated/' in x['path'] else pathlib.Path(x['path']).name);assert pin(p)['sha256']==x['sha256']
old=json.loads((dirs['140']/'SAVED_CHECKS.json').read_text())
for x in old['authenticated']:
 p=dirs['121']/'generated'/pathlib.Path(x['path']).name;assert pin(p)['sha256']==x['sha256'] and pin(p)['bytes']==x['bytes']
code={name:pin(O/name)['sha256'] for name in ['shape.py','census.py','freeze.py']};assert code['shape.py']==pin(dirs['140']/'shape.py')['sha256']
obj={'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'start_utc':'2026-10-29T14:52:35Z','time_limit_seconds':7200,'delivery_reserve_seconds':1200,'selection':'124 O3/O1 confirmations; 119 w=1.6 Hb confirmation; 126 level=3 TC confirmation; 101 UR confirmation; 121 TB3/TB6 confirmations and T0 pilot as authenticated by 140; 117 main NONCOMPARABLE (48-token bodies). No other arms, no pooling arms.','precheck_selector':'first eight file-order TB3 and first eight TB6 from authenticated 121 confirmation','validation_selector':'first eight file-order packets of each cohort plus every anchor; all-row independent lag totals','statistic':'140 byte-exact shape.py, first four bins; inclusive lower add-one rank against its full precision EYE','files':files,'runtime_code':code,'authentication':'protocol hashes and selected generated files against their original manifests; 140 stage1 seal and its 121 file pins checked'}
(O/'INVENTORY.json').write_text(json.dumps(obj,indent=2)+'\n')
(O/'PROTOCOL.json').write_text(json.dumps({k:v for k,v in obj.items() if k!='files'},indent=2)+'\n')
(O/'PROTOCOL.sha256').write_text(hashlib.sha256((O/'PROTOCOL.json').read_bytes()).hexdigest()+'\n')
print('freeze',obj['frozen_utc'],len(files),'files',sum(x['status']!='OK' for x in files),'missing')
