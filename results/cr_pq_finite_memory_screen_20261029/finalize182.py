import json,hashlib,sys
from pathlib import Path
P=Path(__file__).resolve().parent;G=P/'generated'
def manifest(root):
 return [{'path':str(p.relative_to(P)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(root.rglob('*')) if p.is_file()]
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='rehearse':
  test={'files':manifest(G/'runtime/results/marathon11_20261029')};assert json.loads(json.dumps(test))==test;print('manifest JSON rehearsal PASS',len(test['files']))
 else:(P/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':manifest(G)},indent=2)+'\n')
