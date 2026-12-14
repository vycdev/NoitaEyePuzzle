"""Public text only. Fetch to ignored storage and check git object IDs."""
from pathlib import Path
import hashlib, json, subprocess, time, sys

G = Path('generated/work_W674')
R = Path('results/work/W674')
NT = 'TwoAbove/noita-tools/d9d6137d22d6970a685e797bcb585bfd875fc017/src/services/SeedInfo/'
LUA = dict(early='defektu/noita-early-access-data/a3937039fbdb2b743672bebe11088e4c694c4b4a',
           later='oshinop/noita-data/c3f3395ed51aad825cf63b40e0f6bba5d3a7c17c')
RAW = 'https://raw.githubusercontent.com/'
def read(url, dest=None):
    if dest and dest.exists():
        return dest.read_bytes()
    data = subprocess.check_output(['curl','-q','--fail','--silent','--show-error','--retry','2',
                                    '--max-time','20','--location',url])
    if dest:
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(data)
    return data

def desc(b):
    return [len(b),hashlib.sha256(b).hexdigest()]

def fetch():
    start = time.monotonic()
    files, skipped, errors, seen = {}, {}, [], {}
    for p in ['data/temple-locations.json','wasm/core/nolla_prng.zig','noita_random/src/noita_random.cpp',
              'infoHandler/InfoProviders/Map/impl/Templealtar.ts']:
        b = read(RAW+NT+p,G/Path(p).name)
        files[NT+p] = desc(b)
    for group, repo in LUA.items():
        name, sha = repo.rsplit('/',1)
        tree=json.loads(read('https://api.github.com/repos/'+name+'/git/trees/'+sha+'?recursive=1'))
        assert tree['sha']==sha and not tree['truncated']
        paths = [x for x in tree['tree'] if x['path'].startswith(('scripts/','data/scripts/')) and x['path'].endswith('.lua')]
        paths.sort(key=lambda x:('perk.lua' not in x['path'] and 'gun.lua' not in x['path'] and 'utilities.lua' not in x['path'],x['path']))
        for i,x in enumerate(paths):
            path = x['path']
            if i%100==0: print(group,i,len(paths),time.monotonic()-start,flush=True)
            if x['size']>65536:
                skipped[repo+'/'+path]=x['size']
                continue
            local = G/group/path
            if x['sha'] in seen and not local.exists():
                local.parent.mkdir(exist_ok=True,parents=True)
                local.write_bytes(seen[x['sha']].read_bytes())
            try:
                b=read(RAW+repo+'/'+path,local)
            except subprocess.CalledProcessError:
                errors.append([group,path])
                continue
            assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==x['sha'],path
            seen[x['sha']]=local
            files[repo+'/'+path] = desc(b)+[x['sha']]
    (R/'sources.json').write_text(json.dumps(dict(files=files,skipped=skipped,errors=errors,seconds=time.monotonic()-start),indent=1)+'\n')
    print(len(files),errors)
if __name__=='__main__': fetch()
