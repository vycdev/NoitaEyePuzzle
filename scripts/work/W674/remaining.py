"""Close the bounded public script gap. Uses just the initially omitted paths."""
from sources import R,G,read,desc,RAW,LUA,json,time,hashlib
from release import RELEASE,TREE
from lua import TAGS,strip,re
from positions import run,TARGETS
from pathlib import Path
import sys

def acquire():
    skipped={RAW+k:n for k,n in json.loads((R/'sources.json').read_text())['skipped'].items()}
    skipped.update(json.loads((R/'release.json').read_text())['skipped'])
    assert len(skipped)==20
    by_hash={}
    out={}
    for group,repo in [*LUA.items(),('release',RELEASE[:-1])]:
        name='/'.join(repo.split('/')[:2])
        sha=TREE if group=='release' else repo.split('/')[2]
        base=RAW+repo+('/scripts/' if group=='release' else '/')
        tree=json.loads(read('https://api.github.com/repos/'+name+'/git/trees/'+sha+'?recursive=1'))
        assert tree['sha']==sha and not tree['truncated']
        for d in tree['tree']:
            url=base+d['path']
            if url not in skipped:continue
            assert skipped[url]==d['size']<=421762
            p=Path('omitted')/group/d['path']
            if d['sha'] in by_hash:b=by_hash[d['sha']]
            elif url.endswith('perk_list.lua'):b=(G/'later_perk_list.lua').read_bytes()
            else:b=read(url,G/p)
            assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==d['sha']
            if not (G/p).exists():
                (G/p).parent.mkdir(exist_ok=True,parents=True)
                (G/p).write_bytes(b)
            by_hash[d['sha']]=b
            out[str(p)]=[url,*desc(b),d['sha']]
    assert len(out)==20
    return out

def inspect(b):
    return {tag:[1+b.count('\n',0,m.start()) for m in re.finditer(rx,b,re.M)]
            for tag,rx in TAGS.items() if re.search(rx,b,re.M)}

def main():
    if 'get' in sys.argv:
        t=time.monotonic()
        meta=acquire()
        (R/'omitted.json').write_text(json.dumps(dict(files=meta,seconds=time.monotonic()-t),indent=1)+'\n')
        return
    t=time.monotonic()
    mock='local r = Random\nfor i=82,1,-1 do\n j=math.floor(Random()*i+0.5)\n t[i],t[j]=t[j],t[i]\nend\n'
    s=inspect(strip(mock+'--[[\n'+mock+']]'))
    for tag in ('descending','swap','rounded','alias'):
        assert len(s[tag])==1
    sites={};pairs=set()
    for rel,meta in json.loads((R/'omitted.json').read_text())['files'].items():
        b=(G/rel).read_bytes()
        assert desc(b)==meta[1:3]
        raw=b.decode(errors='replace');code=strip(raw)
        sites[rel]=dict(raw=inspect(raw),stripped=inspect(code))
        for match in re.finditer(TAGS['literal'],code):pairs.add(tuple(map(int,match.groups())))
        print(rel,{k:v for k,v in sites[rel]['stripped'].items() if k not in ('procedural','variable')})
    new=sorted(pairs-set(map(tuple,json.loads((R/'lua.json').read_text())['pairs'])))
    if new:run('added_pairs',[(i,x,y,0,2**20) for i,(x,y) in enumerate(new)],TARGETS[:10],'small')
    info=dict(sites=sites,new_pairs=new,positive=s,seconds=time.monotonic()-t)
    (R/'extra_lua.json').write_text(json.dumps(info,indent=1)+'\n')
    print('new pairs',new)
if __name__=='__main__':main()
