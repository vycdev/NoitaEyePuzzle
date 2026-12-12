"""Validate the single changed cell and inventory all local artifacts."""
from bench import G,R,S,read,pin,write,utc,verify,ROOT,digest
from grade import decode

grades=read(R/'grades.json')['rows']
readings=read(R/'readings.json')
results=list(read(R/'diagnostic.json')['last'].values())
for row in grades.values():
    results.extend(v for k,v in row.items() if k.startswith(('main_','delay_')))
assert len(results)==12
assert sum(g['selected'] for group in results for g in group.values())==17
for group in results:
    for g in group.values():
        assert g['structural_qualification']==g['selected']
        if not g['selected']:
            continue
        if 'display' in g:
            assert readings[digest(g['display'])]==g['display']
        if g['correct']==1027:
            continue
        assert g['differences']==[[5,31,'z','x']]
        w=g['witness']
        a,b=w['plant'],w['selected']
        s=a['sites'][26]
        assert a['physical'][s:]+a['physical'][:s]==b['physical']
        assert all((a['row'][(i+s)%83]-s)%83==y for i,y in enumerate(b['row']))
        diff=[(chr(i+97),(x-s)%83,y) for i,(x,y) in enumerate(zip(a['sites'],b['sites'])) if (x-s)%83!=y]
        assert diff==[('q',50,9),('x',53,40),('z',40,18)]
        packet=next(read(ROOT/t['packet']['path']) for t in read(R/'inputs.json')['tickets'].values()
                    if digest(read(ROOT/t['packet']['path'])['glyphs'])==w['wire_sha256'])
        selected=decode(b,packet['glyphs'])
        selected[4][30]=25
        assert selected==decode(a,packet['glyphs'])
files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and p.name!='inventory.json']
write(G/'inventory.json',files)
write(R/'receipt.json',dict(utc=utc(),bulk=pin(G/'inventory.json'),count=len(files),
                            bytes=sum(r['bytes'] for r in files),changed_readers=diff,
                            scripts=[pin(p) for p in sorted(S.rglob('*.py'))],
                            results=[pin(p) for p in sorted(R.iterdir()) if p.name!='receipt.json']))
