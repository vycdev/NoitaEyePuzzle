"""Independent fresh-directory regeneration using frozen study code and inputs."""
import json,hashlib,sys
from pathlib import Path
import pilot,pipeline
from study import clock,geometry,sha
O=Path(__file__).resolve().parent

def main():
 clock('full_regeneration_start',reserve=1200)
 tag=sys.argv[1] if len(sys.argv)>1 else 'full_regeneration'
 if not tag.replace('_','').isalnum():raise ValueError('invalid tag')
 G=O/'generated'/tag;G.mkdir(exist_ok=False);(G/'tmp').mkdir();(G/'cache').mkdir();pilot.G=G
 protocol=json.loads((O/'STUDY_SEAL.json').read_text())
 for p in protocol['pins']:
  assert sha(p['path'])['sha256']==p['sha256'],'frozen code changed'
 groups=pilot.stage('main',305100000,64);assert [g['trial'] for g in groups]==protocol['main_ids'];geometry(groups)
 pipeline.create(groups,G/'main_closed.jsonl',True)
 seal=json.loads((O/'CLOSED_SEAL.json').read_text());raw=sha(G/'main.jsonl');closed=sha(G/'main_closed.jsonl')
 assert raw['sha256']==seal['raw']['sha256'] and closed['sha256']==seal['closed']['sha256']
 (G/'REGENERATION.json').write_text(json.dumps({'tag':tag,'raw':raw,'closed':closed,'identical_to_sealed':True},indent=2)+'\n');clock('full_regeneration_complete');print('full regeneration matches both sealed hashes',flush=True)
if __name__=='__main__':main()
