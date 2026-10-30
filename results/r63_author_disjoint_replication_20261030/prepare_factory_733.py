"""Copy only authenticated 644 closure and adapt corpus sites; no reducer imported."""
import json, pathlib, hashlib, shutil, datetime
D=pathlib.Path(__file__).resolve().parent
oldroot=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle'); old=oldroot/'results/r63_held_out_card_20261030'
books=json.loads((D/'NORMALIZATION.json').read_text())['books']
assert len(books)==12 and all(b['status']=='LENGTH_PASS' for b in books)
target=D/'generated/factory';target.mkdir()
for item in json.loads((old/'FREEZE_644.json').read_text())['files']:
 src=oldroot/item['path'];assert hashlib.sha256(src.read_bytes()).hexdigest()==item['sha256'];dst=target/src.relative_to(old);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
public=target/'public/texts';public.mkdir(parents=True)
for b in books: shutil.copyfile(D/b['path'],public/f"pg{b['id']}.txt")
changes=[]
def replace(rel,a,b,count=None):
 p=target/rel;s=p.read_text();n=s.count(a);assert n and (count is None or count==n),(rel,n);p.write_text(s.replace(a,b));changes.append({'path':rel,'before':a,'after':b,'count':n})
v='reused611/vendor/'
for f in ('fingerprint_catalogue_20261029.cjs','repetition_structure_20261029.cjs','post_divergence_returns_20261029.cjs','mixing_dial_confirmation_20261029.cjs'):
 rel=v+'scripts/'+f
 if '[trial%9]' in (target/rel).read_text():replace(rel,'[trial%9]','[trial%12]')
s=v+'results/marathon31_delayed_commit_20261030/source.cjs'
replace(s,'[q.source_trial%9]','[q.source_trial%12]',1)
replace(s,'module.exports={packet,forks}','module.exports={packet,forks,editedSource}',1)
replace(s,"q.trial%9<3?'en':'fi'","q.trial%12<6?'en':'fi'",1)
replace('worker621.cjs',"q.trial%9<3?'en':'fi'","q.trial%12<6?'en':'fi'",1)
p=target/v+'results/fingerprint_catalogue_20261029/PROTOCOL.json' if False else target/(v+'results/fingerprint_catalogue_20261029/PROTOCOL.json')
j=json.loads(p.read_text());j['source']['books']=[{'language':b['language'],'book':b['id'],'path':f"texts/pg{b['id']}.txt",'bytes':b['bytes'],'sha256':b['sha256']} for b in books];p.write_text(json.dumps(j,indent=2)+'\n');changes.append({'path':str(p.relative_to(target)),'field':'source.books','ids':[b['id'] for b in books]})
(D/'FACTORY_PREP.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'authenticated_closure_files':84,'changes':changes,'status':'PREPARED_NOT_PROVEN','qualification':'Eight excluded historical complete-object comparisons remain required before use.'},indent=2)+'\n')
