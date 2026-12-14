"""Small public HTML directory or commit views for independent discovery before API verification."""
import re
import json
import sys
from history import G,read,heads
from texts import fetch,oid


def page(repo,rev,kind,sub=''):
    label=repo+'.'+(('' if rev==heads[repo] else rev+'.')+kind if not sub else rev+'.'+sub.replace('/','_'))+'.html'
    url='https://github.com/gummikana/'+repo+'/'+kind+'/'+rev+('/'+sub if sub else '')
    buf=read(G/label,url)
    payload=next(a['payload'] for a in map(json.loads,re.findall('application/json[^>]*>([^<]{50,})</script>',buf.decode())) if 'payload' in a)
    if kind=='tree':
        root=payload['codeViewTreeRoute']
        assert root['refInfo']['currentOid']==rev
        assert root['tree']['totalCount']==len(root['tree']['items'])
        return root['tree']['items']
    root=payload['commitRoute']
    assert root['commit']['oid']==rev
    return root


def cache(repo,rev,p):
    buf=fetch(repo,rev,p)
    b=oid('blob',buf)
    (G/b).write_bytes(buf)
    print(p,b,flush=True)
    return b


if __name__=='__main__':
    repo='CardBackGenerator'
    pin=heads[repo]
    for sub in ['Source','Source/misc_utils','Source/gameplay_utils','Source/external','Build/VC9','poro/examples']:
        print(sub,[r['name'] for r in page(repo,pin,'tree',sub)])
    for p in ['Source/main.cpp','Source/procedural_triangles.h','Source/procedural_triangles.cpp',
              'Source/misc_utils/screenshotter.cpp','Source/misc_utils/debug_layer.cpp','Build/unity_build_game.cpp',
              'poro/source/utils/random/random.h','poro/source/utils/random/random.cpp',
              'poro/source/utils/vector_utils/vector_utils.h','poro/source/poro/run_poro.h',
              'poro/source/poro/desktop/event_recorder_impl.cpp','poro/source/poro/desktop/platform_desktop.cpp']:
        cache(repo,pin,p)
    old=page(repo,pin,'commit')['commit']['parents'][0]
    cache(repo,old,'Source/procedural_triangles.cpp')
    for p in ['source/main.cpp','source/include_poro.h']:
        cache('MemoBinTester',heads['MemoBinTester'],p)
