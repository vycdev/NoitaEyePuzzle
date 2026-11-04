"""Hash owned ignored outputs into bounded compact receipt shards."""
from wm1021_common import *

def main():
    clock('stage5_manifest_before')
    files=[]
    for p in sorted(G.rglob('*')):
        if p.is_file():
            files.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
    shards=[]
    for j in range(0,len(files),1200):
        p=R/f'BULK_MANIFEST1021_{j//1200:02}.json'
        write(p,files[j:j+1200]);assert p.stat().st_size<1024*1024
        shards.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),files=len(files[j:j+1200])))
    write(R/'ARTIFACTS1021.json',dict(ignored_root=str(G.relative_to(ROOT)),files=len(files),
        bytes=sum(p['bytes']for p in files),shards=shards,
        regeneration_components=[p.name for p in sorted((ROOT/'scripts').glob('wm1021_*.py'))],
        lifecycle='Freeze protocols and publish before fresh gate plants. Eye entry is conditional and one-shot; do not rerun it to reconstruct bulk.',
        compact_receipts='Source-only code, protocols, pins, null certificates, sealed-output hashes, grade summaries and this sharded inventory.',
        supplied_packages='Python3.12,numpy,scipy; Apple clang++; no global installation or package changes.'))
    clock('stage5_manifest_checkpoint',files=len(files),bytes=sum(p['bytes']for p in files))

if __name__=='__main__':main()
