"""Small public source probes on the last pre-fix snapshot and the 2020 snapshot."""
import re
from history import API,RAW,read,pin,G,R,json,Path,FILES

REVS=['217562cf79fab3b9263bddef0f11ad5b4b40a8d9','fa1c1e615161b9125f9c3988b8914de27928b8cb']


def listing(s):
    url=API+'/git/trees/'
    root=json.loads(read(s[:8]+'_root.tree',url+s))
    out={}
    for x in root['tree']:
        name=x['path']
        if name in ('source','examples'):
            data=json.loads(read(s[:8]+'_'+name+'.tree',url+x['sha']+'?recursive=1'))
            assert data['sha']==x['sha'] and not data['truncated']
            for row in data['tree']:
                if row['type']=='blob' and row['path'].lower().endswith(('.cpp','.h','.hpp','.c','.cc','.inl')):
                    out[name+'/'+row['path']]=row
    return out


if __name__=='__main__':
    for s in REVS:
        paths=listing(s)
        print(s,len(paths),sum(v['size'] for v in paths.values()))
        for name,v in paths.items():
            if re.search('random|vector_utils|deck|card|shuffle|lottery|bag_|/bag|permutation|/draw_',name,re.I):
                print(name,v['size'])


def selected(path):
    return bool(re.search(r'^examples/[^/]+/source/[^/]+$|^source/utils/(?:random|vector_utils|'
                          r'autolist|levellist|maphelper|staticarray|safearray|array2d)/|'
                          r'^source/utils/math/(?:tests/)?(?:math_|cstatisticshelper|caverager)|'
                          r'^source/game_utils/(?:particle/|actionscript/tests/vector_test)|'
                          r'deck|card|shuffle|lottery|bag_|/bag|permutation|/draw_',path,re.I))


def callers():
    rows=[]
    for s in REVS:
        paths=listing(s)
        for name,obj in sorted(paths.items()):
            if not selected(name):
                continue
            b=obj['sha']
            fn=s[:8]+'_'+Path(name).name if name in FILES else b+'.public'
            data=read(fn,f'{RAW}/{s}/{name}')
            assert pin(data)['blob']==b
            lines=data.decode('latin1').splitlines()
            marks=[i for i,line in enumerate(lines,1)
                   if re.search(r'andom|huffle|SetSeed|\brand\s*\(|fastrand|VectorRemove|pop_back|LGM',line)]
            pairs=[i for i in marks if re.search(r'andom|huffle|LGM|SetSeed',lines[i-1])]
            if marks and name not in FILES:
                print(s[:8],name,len(marks),len(pairs),flush=True)
            rows.append(dict(commit=s,path=name,text=pin(data),matches=marks,cache=fn))
    (R/'callers.json').write_text(json.dumps(rows,indent=2)+'\n')


if __name__=='__main__':
    callers()
