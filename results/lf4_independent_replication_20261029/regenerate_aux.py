"""Rebuild pilot, calibration, planted carriers and preselected replay in a fresh directory."""
import json,sys
from pathlib import Path
import pilot,pipeline,controls
from study import sha,clock
O=Path(__file__).resolve().parent

def main():
 clock('auxiliary_regeneration_start',reserve=1200)
 tag=sys.argv[1] if len(sys.argv)>1 else 'aux_regeneration'
 if not tag.replace('_','').isalnum():raise ValueError('invalid tag')
 G=O/'generated'/tag;G.mkdir(exist_ok=False);(G/'tmp').mkdir();(G/'cache').mkdir();pilot.G=G
 p=pilot.stage('pilot',305010000,8);pilot.stage('calibration',305020000,16)
 ids=json.loads((O/'STUDY_SEAL.json').read_text())['replay_ids'];pilot.stage('replay',0,8,ids=ids)
 pipeline.create(p,G/'pilot_closed.jsonl',True)
 plants=[controls.carrier(t) for t in pilot.select(305000100,64)];pipeline.create(plants,G/'plant_closed.jsonl',False)
 names=['pilot.jsonl','calibration.jsonl','replay.jsonl','pilot_closed.jsonl','plant_closed.jsonl']
 comparison={name:sha(G/name)['sha256']==sha(O/'generated'/name)['sha256'] for name in names};assert all(comparison.values()),comparison
 (G/'REGENERATION.json').write_text(json.dumps({'tag':tag,'hashes_match':comparison},indent=2)+'\n');clock('auxiliary_regeneration_complete');print(json.dumps(comparison,indent=2))
if __name__=='__main__':main()
