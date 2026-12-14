"""Public release, port and perk text supplement."""
from sources import read,desc,G,R,LUA,RAW,json,time,hashlib
from pathlib import Path
RELEASE='WUOTE/noita-builds-data/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/'
TREE='b6926d8dd1841cd4fcda9d606a2e11a7c339fd12'
TELE='Lymm37/noita-telescope/9e8b8a085649115630225b1b74563f91a53c02b4/js/'
RUST='vitaminmoo/noita-tools/5fc3513393dea45efabf33e57b1a61d03e6a02b8/crates/noita-rng/src/'
BIN='https://gitlab.com/realgonzogames/lymms-binoculars/-/raw/96e233eccdb6738485cd17f0f7ad6a498501643d/lymmsbinoculars.py'
def main():
    start=time.monotonic()
    files={}; skipped={}; errors=[]
    for base,names in [(TELE,['nolla_prng.js','utils.js','perks.js','temple_generation.js']),(RUST,['rng.rs','batch.rs'])]:
        for name in names:
            files[RAW+base+name]=desc(read(RAW+base+name,G/name))
    files[BIN]=desc(read(BIN,G/'lymmsbinoculars.py'))
    url=RAW+LUA['later']+'/scripts/perks/perk_list.lua'
    b=read(url,G/'later_perk_list.lua')
    assert len(b)<=131072
    files[url]=desc(b)
    prior=json.loads((R/'sources.json').read_text())['files']
    known={d[2]:G/group/key[len(base)+1:] for group,base in LUA.items() for key,d in prior.items() if key.startswith(base)}
    tree=json.loads(read('https://api.github.com/repos/WUOTE/noita-builds-data/git/trees/'+TREE+'?recursive=1'))
    assert tree['sha']==TREE and not tree['truncated']
    for entry in tree['tree']:
        path=entry['path']
        if not path.endswith('.lua'):continue
        url=RAW+RELEASE+'scripts/'+path
        if entry['size']>65536 and not (path=='perks/perk_list.lua' and entry['size']<=131072):
            skipped[url]=entry['size']
            continue
        dest=G/'release/scripts'/path
        if not dest.exists() and entry['sha'] in known:
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(known[entry['sha']].read_bytes())
        try:b=read(url,dest)
        except Exception as e:
            errors.append(str(e));continue
        assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==entry['sha']
        files[url]=desc(b)+[entry['sha']]
    result=dict(files=files,skipped=skipped,errors=errors,seconds=time.monotonic()-start)
    print(len(files),len(skipped),errors)
    (R/'release.json').write_text(json.dumps(result,indent=1)+'\n')
if __name__=='__main__':main()
