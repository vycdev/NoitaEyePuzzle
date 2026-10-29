import json,pathlib,datetime
roots=[pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029'),pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/tc_be3_redteam_20261029')]
count=0
for root in roots:
 for line in (root/'generated/confirm_packets.jsonl').read_text().splitlines():
  x=json.loads(line)
  if x['id']!='TB3':continue
  k=x['key'];f=set(k['regionF']);g=set(k['regionN']);s=k['S'][:];pairs=k['shuffleCross'];seen=set()
  for a,b in pairs:
   assert a in f and b in g and a not in seen and b not in seen;seen.update((a,b));s[a],s[b]=s[b],s[a]
  assert all(s[i] in f for i in f) and all(s[i] in g for i in g)
  assert k['m']==16 and k['guard_universally_inactive'] and k['c']==0.015673386
  assert all(1<=v<=100000 for v in k['attempts']);count+=1
assert count==512
pathlib.Path('results/tc_reader_reachability_census_20261029/KEY_AUDIT.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'records':count,'cross_transcripts_and_common_shuffle':True,'letter_transcripts_and_universal_no_double':'checked in step174.py'},indent=2)+'\n')
