"""Enumerate GitHub path histories. Only fetch small public text, never execute it."""
from history import API, RAW, FILES, R, G, read, pin, json, sources
from pathlib import Path
import re


def histories():
    paths = {}
    tips = {}
    events = {}
    # Reproduction uses the observed branch tips, even if branches later move.
    snapshot=R/'timeline.json'
    if snapshot.exists():
        tips.update(json.loads(snapshot.read_text())['tips'])
    for kind in (() if tips else ('branches','tags')):
        data = json.loads(read(kind+'.json',f'{API}/{kind}?per_page=100'))
        assert len(data)<100
        for item in data:
            tips[kind+'/'+item['name']] = item['commit']['sha']
    # Preserve the requested scope even if the branches move.
    tips['fixed'] = 'fa1c1e615161b9125f9c3988b8914de27928b8cb'
    for ref, sha in sorted(tips.items(),key=lambda i:(i[0]!='fixed',i[0]!='branches/master')):
        if sha in paths:
            continue
        paths[sha] = {}
        for file in FILES:
            name = sha[:8]+'_'+Path(file).name+'.log'
            url = f'{API}/commits?sha={sha}&path={file}&per_page=100'
            log = json.loads(read(name,url))
            assert len(log)<100
            ids = [row['sha'] for row in log]
            paths[sha][file]=ids
            for row in log:
                key = row['sha']
                event = events.setdefault(key,dict(date=row['commit']['committer']['date'],
                                parents=[p['sha'] for p in row['parents']], touched=[]))
                if file not in event['touched']:
                    event['touched'].append(file)
        print(ref, [len(l) for l in paths[sha].values()],len(events),flush=True)
    return dict(tips=tips,logs=paths,events=events)


def active(buf):
    # For the three paths only. Omit block/line comments, then collapse whitespace.
    return re.sub(r'\s+','',re.sub(r'/\*.*?\*/|//[^\n]*','',buf,flags=re.S))


def classify(sha, files):
    def src(f):
        return active((G/(sha[:8]+'_'+Path(f).name)).read_bytes().decode('latin1')) if files[f] else ''
    h,cpp,v=map(src,FILES)
    def sub(one,start,end):
        return one.split(start,1)[-1].split(end,1)[0] if start in one else ''
    body = sub(cpp,'intRandom(intlow,inthigh){','}')
    if '#else' in body:
        body = body.split('#else')[-1]
    default = ('global' if 'Global_LGMRandom::Random(' in body else
               'fast' if 'FastRandom(' in body or 'fastrand()' in body else
               'C' if 'rand()' in body else '?')
    if 'Global_LGMRandom::LGMRandom(' in body:
        assert 'staticintLGMRandom(' not in h
        default='unresolved_member'
    if 'returnLGMRandom(low,high);' in body:
        assert 'inlineintLGMRandom(intlow,inthigh){returnceng::Global_LGMRandom::Random' in h
        default='global'
    assert default != '?'
    cls = 'CLGMRandom' if 'classCLGMRandom' in h else 'LGMRandom'
    loc = sub(cpp, 'void'+cls+'::SetSeed(', '}') if 'classGlobal_LGMRandom' in h else ''
    glob = sub(cpp,'voidGlobal_LGMRandom::SetSeed(','}') or sub(cpp,'voidLGMRandom::SetSeed(','}')
    methods = re.findall(r'intRandom\(intlow,inthigh\)\{returnlow\+\(int\)([^;]*);',h)
    t = sub(h,'TTemplateRandom(','}')
    return dict(default=default,pm=methods,template=t.split('return')[-1],
                warm_local=('Next()' in loc) if loc else None,
                warm_global=('Next()' in glob) if glob else None, half='s/2.0' in glob,
                vector=[f for f in ('VectorRemove','VectorRandomElement','VectorShuffle') if f+'(' in v],
                named=sub(v,'voidVectorShuffle(','}'),
                pick=sub(v,'TVectorRandomElement(','}'),
                scale=cpp.count('returnseed*4.656612875e-10;'),
                fast_xor='g_seed=seed^13-1' in cpp,
                macro_include='poro/poro_macros.h' in cpp)


def main():
    report=histories()
    fixed = json.loads((R/'source.json').read_text())['files']
    allfiles = dict(fixed)
    for sha in [*report['events'],*report['logs']]:
        if sha not in allfiles:
            allfiles[sha]=sources(sha)
    macro = {}
    profiles={}
    for s,files in allfiles.items():
        p=classify(s,files)
        profiles[s]=p
        if p['macro_include']:
            path = 'source/poro/poro_macros.h'
            b=read(s[:8]+'_macros.h',f'{RAW}/{s}/{path}')
            assert b'CENG_USE_' not in b
            macro[s]=pin(b)
        print(s[:8],p['default'],len(p['pm']),p['template'],p['warm_local'],p['vector'],flush=True)
    for p in profiles.values():
        assert p['warm_global'] is False
        assert p['scale']==1+bool(p['pm'])
        if p['pm']:
            assert len(p['pm'])==2 and len(set(p['pm']))==1
            assert ('+0.5' in p['pm'][0])==('+0.5' in p['template'])
        if p['pick']:
            assert p['default']=='global' and 'high-low+1' in p['pm'][0]
            assert 'ceng::Random(0,container.size()-1)' in p['pick']
        if p['named']:
            assert p['warm_local'] and 'high-low+1' in p['pm'][0]
            assert 'CLGMRandomrandomizer((double)seed)' in p['named']
            assert 'i>=0;--i){intj=randomizer.Random(0,i)' in p['named']
    report.update(profiles=profiles,include=macro,snapshots=allfiles)
    (R/'timeline.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    main()
