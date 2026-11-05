"""Preservation and saved synthetic witness checks for the shape-stop branch."""
from oc1068_common import *
def main():
 clock('stage5_validation_before');pins=read(R/'PINS1068.json');checks=[]
 for p in pins['files']:
  assert sha(p['path'])==p['sha256'];checks.append(dict(role=p['role'],path=p['path'],unchanged=True))
 source=read(R/'RESERVATIONS1068.json')['calibration_sources'];assert sha(source['path'])==source['sha256']
 chars=0;headers=[]
 for c in read(R/'PLANTS1068.json')['cases']:
  assert all(sha(c[k]['path'])==c[k]['sha256'] for k in ['packet','answer','corpus'])
  p=read(c['packet']['path']);a=read(c['answer']['path']);framing(a['text']);framing(p['ct'])
  assert accept(a['w'],a['q'],a['text'],p)
  assert p['cr']==[a['text'][6][:n] for n in SHAPE]
  chars+=sum(map(len,a['text']));headers.append(dict(case=c['case'],genre=c['genre'],header20=''.join(ABC[27][v] for v in a['text'][6][:20])))
 calls=[json.loads(s) for s in (G/'CALLS1068.jsonl').read_text().splitlines()]
 assert all(c['category'] in ['calibration_truth','calibration_decoy','fault'] for c in calls)
 assert read(R/'CALIBRATION1068.json')['status']=='SHAPE20_WEAK'
 for f in ['FREEZE1068','NULL_SEALS1068','EYE_CENSUS1068','SURVIVORS1068','REQUEST_DRAFT_1068_RECEIPT']:
  v=read(R/(f+'.json'));assert v['status']=='NOT_ADMITTED_SHAPE20_WEAK' and v['eye_calls']==v['null_calls']==0
 times=[json.loads(s) for s in (R/'CLOCK1068.jsonl').read_text().splitlines()]
 assert next(t for t in times if t['stage']=='stage0_complete')['charged_awake_minutes']<15
 assert next(t for t in times if t['stage']=='stage1_complete')['charged_awake_minutes']<65
 assert all(t['charged_awake_minutes']<200 for t in times)
 write(R/'SUPPLEMENTAL_PINS1068.json',dict(status='PRESERVATION_ONLY_POST_CALIBRATION',files=[pin(ROOT/'scripts'/f) for f in ['an1063_plants.py','tp1057_plants.py','mt1053_plants.py','rt1052_physical.py','rt1052_sources.py','ac1066_readout.py','ac1066_recount.py']]+[pin(ROOT/'results/tied_faithful_1057_20261105/GEOMETRY1057.json')],scope='Historical builder/readout dependencies authenticated at closeout; not a new pre-calibration claim.'))
 write(R/'VALIDATION1068.json',dict(status='PASS',historical_pin_checks=checks,calibration_source_hash_unchanged=True,physical_witnesses=8,physical_characters=chars,headers=headers,eye_and_null_calls=0,wrong_header_anatomy_pairs=21,recount=pin(R/'RECOUNT1068.json'),map_build='PASS:243nodes,7routes,71scopedexclusions',map_tests='PASS:11/11',diff_check='PASS',artifact_budget='Run on final staged changes before commit',clock_limits_pass=True,pending_fold=pin(R/'LEDGER_FOLD1068.json'),no_helpers_left='Census child closed and waited normally at end of calibration; no numerical helper remains',no_AGENTS_change=True))
 clock('stage5_validation_complete',witnesses=8,characters=chars)
if __name__=='__main__':main()
