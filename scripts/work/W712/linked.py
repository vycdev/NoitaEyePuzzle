"""Audit Poro links, the compiled viewer's project files and the W688 controls."""
import hashlib
import json
import re
import time
from pathlib import Path
from texts import G,R,oid,save,decode,fetch,KEY

W=Path('results/work/W688')
PIN='4b8a99ad84f04e5eeb4f6f7198da08b32d90cdbd'
rx=re.compile(r'rand|shuffle|seed|16807|2147483647|\brng\b|\blgm\b',re.I)


def project():
    paths=set()
    for path,b,n,m,cs in json.loads((G/'CardCreator.paths').read_text()):
        if path=='Build/VC9/deck_viewer.vcproj':
            text=decode((G/b).read_bytes()).replace('\\','/')
            assert 'CENG_USE_' not in text
            paths.update(re.findall(r'RelativePath="\.\./\.\./poro/(source/[^"]+\.(?:cpp|h|c|hpp|inl))"',text))
    assert paths
    return sorted(paths)


def main():
    source=json.loads((W/'source.json').read_text())
    timeline=json.loads((W/'timeline.json').read_text())
    controls=['217562cf','1036cad2']
    refs=[k for k in source['files'] if k[:8] in controls]
    assert len(refs)==2
    for c in refs:
        assert source['files'][c]==timeline['snapshots'][c]
    pins=[b for p,b,n,m,cs in json.loads((G/'CardCreator.paths').read_text()) if m=='160000']
    common=list(source['files'][refs[0]])
    records={}
    missing=[]
    for pin in pins+refs:
        entries=records[pin]={}
        paths=sorted(set(common+project())) if pin==PIN else common
        print(pin,len(paths),flush=True)
        for f in paths:
            try:
                buf=fetch('poro',pin,f)
            except OSError as e:
                print(e,flush=True)
                missing.append([pin,f])
                continue
            h=oid('blob',buf)
            digest=hashlib.sha256(buf).hexdigest()
            lines=[i for i,s in enumerate(decode(buf).splitlines(),1) if rx.search(s)]
            matching=[]
            if f in common:
                matching=[c for c,r in timeline['snapshots'].items() if r[f] and r[f]['blob']==h]
                assert matching and all(timeline['snapshots'][c][f]['sha256']==digest for c in matching)
            entries[f]=[h,digest,len(buf),lines,matching]
    save(R/'linked.json',dict(records=records,missing=missing))
    print(len(missing),'missing')


if __name__=='__main__':
    start=time.monotonic()
    main()
    print('elapsed',time.monotonic()-start)
