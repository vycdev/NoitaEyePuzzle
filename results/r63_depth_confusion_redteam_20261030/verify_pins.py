import pathlib,json,hashlib,subprocess
from run import D,G
def digest(b):return hashlib.sha256(b).hexdigest()
base='results/r63_held_out_card_20261030/'
paths=['notes/R63_HELD_OUT_CARD_20261030.md',*[base+x for x in ('FREEZE_644.json','PROTOCOL_644.json','MAIN_ALLOCATION.json','GENERATED_MANIFEST.json','worker621.cjs','REPRODUCE.md')]]
paths667=['notes/R63_DEPTH_CONFUSION_20261030.md',*[f'results/r63_depth_confusion_20261030/{x}' for x in ('FREEZE.json','AUTHENTICATION.json','REPRODUCE.md','depth667.py','confusion667.py')]]
files=[]
for commit,group in [('5e91fa8c',paths),('17d5c03f',paths667)]:
    for path in group:
        b=pathlib.Path(path).read_bytes(); assert b==subprocess.check_output(['git','show',commit+':'+path]);files.append({'path':path,'bytes':len(b),'sha256':digest(b)})
subprocess.run(['git','diff','--quiet','5e91fa8c','--',base+'worker621.cjs',base+'reused611'],check=True)
(D/'CODE_AUTH.json').write_text(json.dumps({'status':'PASS','commit_644':'5e91fa8c','commit_667':'17d5c03f','files':files,'shared_factory_closure':'git diff --quiet 5e91fa8c on worker621.cjs and reused611 passed'},indent=2)+'\n')
manifest=json.loads((G/'manifest644.json').read_text());books=[]
for e in manifest['files']:
    if '/generated/public/' not in e['path']:continue
    name=e['path'].split('/generated/public/',1)[1];p=G/'replay_engine_v2/public'/name;b=p.read_bytes();assert len(b)==e['bytes'] and digest(b)==e['sha256'];books.append(name)
assert len(books)==9
old=json.loads(pathlib.Path('results/r63_depth_confusion_20261030/GENERATED_MANIFEST.json').read_text());e=next(x for x in old['files'] if x['path'].endswith('/generated/vectors.json'));b=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/r63_depth_confusion_20261030/generated/vectors.json').read_bytes();assert len(b)==e['bytes'] and digest(b)==e['sha256']
(D/'PUBLIC_VECTOR_AUTH.json').write_text(json.dumps({'status':'PASS','books':books,'books_source':'644 committed manifest','historical_vectors':{'bytes':len(b),'sha256':e['sha256'],'source':'667 committed manifest'}},indent=2)+'\n')
print('pin checks PASS',len(files),len(books),flush=True)
