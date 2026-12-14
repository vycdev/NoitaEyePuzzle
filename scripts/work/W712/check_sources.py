"""Cross-check full history ancestry, classify version changes and raw file integrity.
Reads metadata from exact OA1347 and W712 paths. No text execution.
"""
import collections
import hashlib
import json
import re
import sys
import time
from history import G,R,OA,NAMES,heads,CUT,oid,save
from texts import decode
from linked import project,PIN


def clean(src):
    # For display of source anchors only. The keyword screen in texts.py retains comments.
    return re.sub(r'//[^\n]*|/\*.*?\*/',lambda m:'\n'*m[0].count('\n'),src,flags=re.S)


def anchors(src):
    s=clean(src)
    return dict((key,[i for i,line in enumerate(s.splitlines(),1) if re.search(pat,line)])
        for key,pat in {
        'viewer':r'RunPoro<\s*DeckViewerApp\b','pile':r'RunPoro<\s*PileCreatorApp\b',
        'shuffle':r'\b(?:std::)?random_shuffle\s*\(',
        'push':r'mDeckFaceDown\.push_back','pop':r'mDeckFaceDown\.pop_back',
        'jitter':r'ceng::Randomf\s*\(','sel':r'ceng::Random\s*\(',
        'seed':r'\bSetRandomSeed\s*=','rhandler':r'key\s*==\s*SDLK_r',
        'room':r'^\s*TriangleRooms\s*\(\)\s*;','stripes':r'^\s*DoStripes\s*\(\)\s*;'
        }.items() if re.search(pat,s,re.M))


def files(repo):
    rows=json.loads((G/(repo+'.paths')).read_text())
    return {(p,b):cs for p,b,n,m,cs in rows}


def source(b):
    return decode((G/b).read_bytes())


def check(repo):
    data=json.loads((R/(repo+'.json')).read_text())
    for b,(digest,lines) in data['blobs'].items():
        buf=(G/b).read_bytes()
        assert oid('blob',buf)==b and hashlib.sha256(buf).hexdigest()==digest
    log=json.loads((G/(repo+'.json')).read_text())
    commits={r['sha']:r for r in log}
    paths=files(repo)
    cversions=collections.defaultdict(dict)
    for (p,b),cs in paths.items():
        for c in cs:
            assert p not in cversions[c]
            cversions[c][p]=b
    # Rebuild each root independently from path sets, rather than API subtrees.
    meta={(p,b):(size,mode) for p,b,size,mode,cs in json.loads((G/(repo+'.paths')).read_text())}
    def tree_id(flat):
        dirs={}
        pieces=[]
        for name,(b,mode) in flat.items():
            first,sep,last=name.partition('/')
            if not sep:
                pieces.append((name,mode.lstrip('0'),b))
            else:
                dirs.setdefault(first,{})[last]=(b,mode)
        for folder,children in dirs.items():
            pieces.append((folder+'/','40000',tree_id(children)))
        return oid('tree',b''.join((mode+' '+name.rstrip('/')).encode()+b'\0'+bytes.fromhex(b)
                     for name,mode,b in sorted(pieces)))
    for c,record in commits.items():
        assert record['commit']['committer']['date']<CUT
        assert tree_id({p:(b,meta[p,b][1]) for p,b in cversions[c].items()})==record['commit']['tree']['sha']
    bindings=sum(mode!='160000' for n,mode in meta.values())
    old=json.loads((OA/'coverage_verification.json').read_text())
    old=next(r for values in old.values() if isinstance(values,list) for r in values
             if isinstance(r,dict) and r.get('repo')=='gummikana/'+repo)
    assert old['eligible_snapshots_replayed']==len(commits) and old['path_blob_bindings']==bindings
    selected={}
    for p,b,n,c,k,status in data['rows']:
        assert len(paths[p,b])==k and c==paths[p,b][0]
        if status=='text':
            x=anchors(source(b))
            if x:
                selected[b]=[p,x]
    summary=dict(head=heads[repo],commits=len(log),
        authors=collections.Counter(c['commit']['author']['name'] for c in log),
        bindings=bindings,unique_blobs=len({b for (p,b),(n,m) in meta.items() if m!='160000'}),
        text_blobs=len(data['blobs']),text_bytes=sum((G/b).stat().st_size for b in data['blobs']),
        scanned_bindings=sum(r[-1]=='text' for r in data['rows']),
        all_occurrences=sum(len(v) for v in cversions.values()),
        excluded=collections.Counter(r[-1] for r in data['rows'] if r[-1]!='text'),anchors=selected)
    if repo=='CardCreator':
        runs=[]
        for c,fs in cversions.items():
            if 'Source/deckviewer_app.cpp' not in fs:
                continue
            b=fs['Source/deckviewer_app.cpp']
            s=clean(source(b))
            calls=[''.join(line.split()) for line in s.splitlines() if 'random_shuffle' in line]
            assert calls==['std::random_shuffle(m_deck.begin(),m_deck.end());']*2
            assert fs['poro']==PIN
            assert s.count('ceng::Randomf(')==6
            assert 'DeckViewerApp::ShuffleTheDeck' not in s
            assert all(x in s for x in ('mDeckFaceDown.back()', 'mDeckFaceDown.pop_back()', 'mDeckFaceUp.push_back( s )'))
            row=[c,b]
            for p in ('Source/main.cpp','Source/main_deckviewer.cpp'):
                active=re.findall(r'RunPoro<\s*(\w+)',clean(source(fs[p])))
                assert len(active)==1
                row.extend([active[0],fs[p]])
            proj=fs.get('Build/VC9/deck_viewer.vcproj')
            row.append(proj)
            if proj:
                for file in ['main_deckviewer.cpp','deckviewer_app.cpp','random.cpp']:
                    assert file in source(proj)
                row.append('pilecreator_app.cpp' in source(proj))
            runs.append(row)
        summary['dispatch']=runs
    print(repo,{k:v for k,v in summary.items() if k not in ('anchors','dispatch')})
    return summary


def linked():
    data=json.loads((R/'linked.json').read_text())
    assert not data['missing']
    assert set(project())<=data['records'][PIN].keys()
    for c,entries in data['records'].items():
        for name,(b,dig,n,_,_) in entries.items():
            buf=(G/(c+'_'+name.replace('/','_'))).read_bytes()
            assert len(buf)==n and oid('blob',buf)==b and hashlib.sha256(buf).hexdigest()==dig
    return sum(map(len,data['records'].values()))


if __name__=='__main__':
    start=time.monotonic()
    report={k:check(k) for k in sys.argv[1:] or NAMES}
    report['linked_texts']=linked()
    if not sys.argv[1:]:
        save(R/'audit.json',report)
    print('elapsed',time.monotonic()-start)
