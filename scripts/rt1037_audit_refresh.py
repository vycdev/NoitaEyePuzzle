"""Repair empty pathspec audit, before any fresh plant generation."""
from rt1037_common import *
import re

clock('reservation audit refresh before fresh plant admission')
subprocess.run(['git','fetch','origin','main'],check=True)
steps=[1004,*range(1006,1037)]
basenames=['*.json']
# Positive directory allowlist makes protected964 aliases impossible to return.
patterns=[f'results/*_{s}_*/{base}' for s in steps for base in basenames]
clones=[Path('/Users/vycdev/code/NoitaEyePuzzle'+('' if i==1 else f'-lane{i}')) for i in range(1,16)]
heads=[];files=[];fields=[];seen=set();candidates=set();refs=[]
for clone in clones:
    if not (clone/'.git').exists():continue
    git=['git','--git-dir='+str(clone/'.git'),'--work-tree='+str(clone)]
    head=subprocess.check_output(git+['rev-parse','HEAD'],text=True).strip()
    paths=subprocess.check_output(git+['ls-files','--',*patterns],text=True).splitlines()
    paths=[p for p in paths if not any(x in Path(p).name.upper() for x in ('EYE','MENU','INPUT','OUTPUT','ANSWER'))]
    candidates.update(paths);refs.append((clone,git,'HEAD',head,paths))
head=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()
refs.append((ROOT,['git'],'origin/main',head,sorted(candidates)))

def visit(v,meta,p=''):
    if isinstance(v,dict):
        for k,x in v.items():
            field=p+'/'+k
            if k in ('used_ids','books','fresh_books','book','book_id','gutenberg_id') or (('reserved' in k or 'used' in k) and ('ids' in k or 'books' in k)):
                fields.append(dict(**meta,field=field,value=x))
            visit(x,meta,field)
    elif isinstance(v,list):
        for i,x in enumerate(v):visit(x,meta,p+'/'+str(i))

for clone,git,ref,head,paths in refs:
    coverage=set();count=0
    for path in paths:
        assert not any(s in path.lower() for s in ('joint_long_964','jl964','longjob','long_job'))
        blob=subprocess.run(git+['rev-parse',head+':'+path],capture_output=True,text=True)
        if blob.returncode:continue
        coverage.update(int(x) for x in re.findall(r'(?<!\d)(10\d\d)(?!\d)',path) if int(x) in steps)
        count+=1;blob=blob.stdout.strip()
        if blob in seen:continue
        seen.add(blob)
        raw=subprocess.check_output(git+['cat-file','blob',blob])
        try:v=json.loads(raw.decode('utf-8-sig'))
        except (ValueError,UnicodeError):continue
        meta=dict(clone=str(clone),head=head,path=path,blob=blob)
        files.append(meta);visit(v,meta)
    heads.append(dict(clone=str(clone),ref=ref,head=head,metadata_files=count,numbered_coverage=sorted(coverage)))
assert files and fields
ids=[34916,38353,48197,75677]
mentions=[]
for row in fields:
    hits=[b for b in ids if re.search(r'(?<!\d)'+str(b)+r'(?!\d)',json.dumps(row['value']))]
    if hits:mentions.append(dict(path=row['path'],field=row['field'],ids=hits,head=row['head']))
bad=[x for x in mentions if 'skeleton_census_1034_' not in x['path']]
write(G/'AUDIT_REFRESH1037.json',dict(heads=heads,files=files,fields=fields,selected_mentions=mentions,unexpected_mentions=bad))
assert not bad,repr(bad[:3])
receipt=read(R/'RESERVATIONS1037.json')
hash_collisions=[]
for book in receipt['books']:
    hashes=[book['raw']['sha256'],book['normalized_sha256'],book['collapsed_sha256']]
    for row in fields:
        if 'skeleton_census_1034_' in row['path']:continue
        for h in hashes:
            if h in json.dumps(row['value']):
                hash_collisions.append(dict(book=book['book'],path=row['path'],field=row['field'],sha256=h))
assert not hash_collisions,repr(hash_collisions[:3])
receipt.update(audit=pin(G/'AUDIT_REFRESH1037.json'),heads=heads,metadata_files=len(files),explicit_source_fields=len(fields),
    original_empty_audit_superseded=True,correction='initial negative pathspec returned zero files; replaced with positive numbered-directory allowlist before fresh generation',
    numbered_coverage=sorted(set().union(*(set(x['numbered_coverage']) for x in heads))))
receipt['raw_normalized_collapsed_hash_collisions_outside1034']=hash_collisions
receipt['metadata_name_exclusions']='Eye/menu/input/output/answer named files; source/reservation/gate/model metadata retained'
assert set(steps)-{1009}<=set(receipt['numbered_coverage'])
write(R/'RESERVATIONS1037.json',receipt)
print(json.dumps(dict(metadata_files=len(files),explicit_source_fields=len(fields),heads=len(heads),selected_mentions=len(mentions))),flush=True)
clock('reservation audit corrected and complete')
