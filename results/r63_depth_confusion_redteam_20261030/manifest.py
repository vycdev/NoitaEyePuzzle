import pathlib,hashlib,json
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';entries=[]
for p in sorted(G.rglob('*')):
    if not p.is_file():continue
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
    entries.append({'path':str(p.relative_to(D)),'bytes':p.stat().st_size,'sha256':h.hexdigest()})
(D/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':entries,'bytes':sum(x['bytes'] for x in entries),'count':len(entries)},indent=2,sort_keys=True)+'\n')
print('generated manifest',len(entries),sum(x['bytes'] for x in entries),flush=True)
