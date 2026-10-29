import hashlib,json,subprocess,collections,datetime
from pathlib import Path
out=Path('results/marathon9_provenance_reconciliation_20261029'); cross=json.loads((out/'CROSSWALK.json').read_text())['rows']; errors=[]
for i,row in enumerate(cross):
 if row['status']!='VERIFIED': continue
 try:
  p=Path(row['present_path']); h=hashlib.sha256()
  with p.open('rb') as f:
   for block in iter(lambda:f.read(262144),b''):h.update(block)
  if (p.stat().st_size,h.hexdigest())!=(row['expected_bytes'],row['expected_sha256']): errors.append(i)
 except OSError:errors.append(i)
expected={'frozen production/input':50,'step116 supporting receipt/code':12,'delivery code; resume is operational addendum, run/worker production':8,'step92 packet/score reference':4,'step116 code':2,'step116 retained historical replay':2,'step95 protocol':1,'step95 pilot packets':1,'completed score':1,'incomplete 36-row initial score; not aggregated':1,'step116 local production code mirror':30,'step116 C6 adapter':1}; actual=dict(collections.Counter(r['role'] for r in cross));assert actual==expected and len(cross)==113 and not errors
# Independent direct comparison of each contemporaneous source manifest entry with the protocol pin, including counts.
protocol=json.loads(Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon9_20261029/PROTOCOL.json').read_text());freeze=json.loads(Path('results/cut_encoder_screen_20261029/FREEZE.json').read_text()); assert len(protocol['pins'])==len(freeze['historical_pins'])==50
for a,b in zip(protocol['pins'],freeze['historical_pins']):
 assert (a['bytes'],a['sha256'])==(b['bytes'],b['sha256']); assert b['path'].endswith(a['path']) or a['path']==b['path']
ref=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/finite_m_card_s2_20261029/GENERATED_MANIFEST.json'); m=json.loads(ref.read_text()); files=[x for x in m['files'] if x['path'].endswith(('/main_packets.jsonl','/main_scores.jsonl','/pilot_packets.jsonl','/pilot_scores.jsonl'))]; assert len(files)==4
for x in files:
 assert any(r['expected_sha256']==x['sha256'] and r['expected_bytes']==x['bytes'] and r['role']=='frozen production/input' for r in cross)
commits=[('/Users/vycdev/code/NoitaEyePuzzle-lane2','8ed4833741315562114ab85f211cf90054a0bd5c','results/finite_m_card_s2_20261029/GENERATED_MANIFEST.json'),('.', '8e389b398a2f03800383421973a2013a069ed34e','results/cut_encoder_screen_20261029/FREEZE.json'),('.', '8e389b398a2f03800383421973a2013a069ed34e','results/cut_encoder_screen_20261029/GENERATED_MANIFEST.json'),('.', '8e389b398a2f03800383421973a2013a069ed34e','results/cut_encoder_screen_20261029/PROVENANCE.json')]; proofs=[]
for root,commit,path in commits:
 b=subprocess.check_output(['git','-C',root,'show',commit+':'+path]);current=(Path(root)/path).read_bytes();proofs.append({'commit':commit,'path':path,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'matches':b==current});assert b==current
(out/'INDEPENDENT.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'verified_rows_checked':len(cross),'unique_paths':len({x['present_path'] for x in cross}),'errors':errors,'expected_and_observed_role_counts':expected,'protocol_freeze_pin_pairs':50,'step92_manifest_reference_entries':4,'committed_receipt_proofs':proofs},indent=2)+'\n')
