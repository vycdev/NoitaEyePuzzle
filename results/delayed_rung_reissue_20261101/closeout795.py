print('795_CLOSEOUT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common795 import *
clock('delivery_closeout_before')
assert read('VALIDATION.json')['pass_']
assert read('INDEPENDENT_RECOUNT.json')['pass_']
paired=[]
for j in range(8):
 left=read(f'generated/evaluator/{795100000+j}.json');right=read(f'generated/evaluator/{795100100+j}.json');assert left['plaintext']==right['plaintext'] and left['source_failures']==right['source_failures'];paired.append(dict(source_tag=795100000+j,identical_source=True,plaintext_sha=objsha(left['plaintext']),source_failures=left['source_failures']))
save('PAIRED_SOURCE_CHECK.json',paired)
for pin in read('SCIENTIFIC_CODE_SEAL.json'):assert sha(D/pin['path'])==pin['sha256']
for item in read('MAIN_OUTPUT_SEAL.json')['outputs']:assert sha(D/item['path'])==item['sha256']
checks=read('generated/artifact_child_collection.json');assert checks['returncode']==0 and checks['all_collected']
native=[]
for p in sorted(G.glob('*.watch.json')):
 x=json.loads(p.read_text());assert x['collected'];native.append(dict(path=str(p.relative_to(D)),**x))
collection=[json.loads(x) for x in (D/'COLLECTION.jsonl').read_text().splitlines()];assert all(x['watcher_collected'] for x in collection)
save('COMPLETE_COLLECTION.json',dict(all_new_native_children_collected=True,native_count=len(native),native_receipts=native,launchers_collected=len(collection),setup_launcher_collected=True,artifact_launcher_collected=True,artifact_git_children=checks['children'],nested_descendants_collected=2,nested_tree=[read('generated/collected_'+s+'.json') for s in ['tree','child','grandchild']],scope='All own numerical children and native launchers; nested lifecycle handles; artifact-check Git subprocesses. Git/clang tool invocations return collected exit statuses; no unrelated or historical process inspected.',clock=clock('delivery_closeout_checkpoint')))
# The scientific generated manifest is refreshed through the final successful
# artifact check. Later Git command outputs are tool receipts, not science bulk.
manifest=[dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(G.rglob('*')) if p.is_file()];save('GENERATED_MANIFEST.json',manifest)
