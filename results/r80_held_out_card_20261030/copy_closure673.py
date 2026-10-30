"""Copy only frozen, used 644 worker files and verified public book inputs."""
import hashlib,json,pathlib,shutil
root=pathlib.Path(__file__).resolve().parents[2];old=root/'results/r63_held_out_card_20261030';d=root/'results/r80_held_out_card_20261030';lane=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle');source=lane/old.relative_to(root)
freeze={v['path']:v['sha256'] for v in json.loads((old/'FREEZE_644.json').read_text())['files']};io=json.loads((source/'generated/timing/packets.jsonl.IO.json').read_text());out=[]
for path in io:
 p=pathlib.Path(path);rel=p.relative_to(source)
 if str(rel).startswith('generated/public/'):
  original=source/rel;dest=d/rel
  manifest=json.loads((old/'GENERATED_MANIFEST.json').read_text())['files'];oldpath=str(old.relative_to(root)/rel);entry=next(v for v in manifest if v['path']==oldpath);expected=entry['sha256']
 elif str(rel).startswith('reused611/'):
  original=old/rel;dest=d/rel;expected=freeze[str(original.relative_to(root))]
 else:continue
 data=original.read_bytes();assert hashlib.sha256(data).hexdigest()==expected
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data);out.append({'source':str(original),'destination':str(dest.relative_to(root)),'sha256':expected,'bytes':len(data)})
p=old/'worker621.cjs';assert hashlib.sha256(p.read_bytes()).hexdigest()==freeze[str(p.relative_to(root))]
s=p.read_text();assert s.count('644000000')==1;s=s.replace('644000000','673000000').replace('outside644 closure','outside673 closure');(d/'worker673.cjs').write_text(s)
out.append({'source':str(p),'destination':str((d/'worker673.cjs').relative_to(root)),'source_sha256':freeze[str(p.relative_to(root))],'destination_sha256':hashlib.sha256(s.encode()).hexdigest(),'adaptation':'rail-order namespace 644000000 -> 673000000; guard message only'})
(d/'COPIED_CLOSURE.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('copied',len(out))
