"""Cross-check compact receipts and the quantitative tables in the report."""
from screen import OUT, NAMES, RULES, Path, json, hashlib
from prepare import TMP
from screen import read_eyes, V
from replay import source
import re


def load(name):
    return json.loads((OUT/(name+'.json')).read_text())


def rows(name):
    return [s.split() for s in (OUT/(name+'.txt')).read_text().splitlines()]


def check():
    a=load('screen')
    b=load('replay')['trials']
    c=load('paths')
    d=rows('splice')
    note=Path('notes/work/WORK_W645.md').read_text()
    table=[line.split('|')[1:-1] for line in note.splitlines() if line.startswith('| ') and line[2:4] in NAMES and line.count('|')==11]
    assert len(table)==9
    for name,value in a['hashes'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==value
    for key,rec in a['rules'].items():
        for j in range(2):
            assert b[key][j]==sum(v[j]['n'] for v in rec['panels'].values())
    assert len(load('controls')['cases'])==24
    for i,name in enumerate(NAMES):
        m=a['lengths'][i]
        expected=[name,str(m)]
        for rule in RULES:
            pair=a['rules']['_'.join(rule)]['panels'][name]
            for z in pair:
                assert not z['hits'] and z['best']<m
                assert z['conflict'][1]==z['best']
                assert z['hist'][str(z['best'])]==z['ties']
            expected.append('/'.join(str(z['best']) for z in pair))
        p,q=[v['length'] for v in c[2*i:2*i+2]]
        s=d[i]
        left=list(map(int,s[:s.index('|')]))
        right=list(map(int,s[s.index('|')+1:-2]))
        assert (p,q)==(left[0],right[0]) and sum(left)==sum(right)==m
        assert len(left)==len(right) and m-p-q==int(s[-1])
        expected.extend(map(str,[p,q,len(left),m-p-q]))
        assert expected==[v.strip() for v in table[i]]
    expected=[]
    for i,m in enumerate(a['lengths']):
        p,q=[v['length'] for v in c[2*i:2*i+2]]
        for cut in ([p,p+1] if p+q+1==m else [(p+m-q)//2]):
            expected.append([i,cut])
    for names in [('forward','backward'),('features','subsets'),('shifts','variants'),('joined','rejoined')]:
        u,v=map(rows,names)
        assert [x[:-2] for x in u]==[x[:-2] for x in v]
        if names[0]=='shifts':
            want=expected
        elif names[0]=='forward':
            want=[[i,m//20] for i,m in enumerate(a['lengths'])]
        else:
            want=[[j,i] for j in (0,1) for i in range(9)]
        assert [list(map(int,x[:2])) for x in u]==want
        for name,data in zip(names,(u,v)):
            print(name,sum(int(x[-2]) for x in data),round(sum(float(x[-1]) for x in data),3),
                  [int(x[-3]) for x in data])
    assert max(f.stat().st_size for f in OUT.iterdir())<2**20
    assert sum(f.stat().st_size for f in OUT.iterdir())<5*2**20
    fixed=rows('fixed')
    core=rows('core')
    replay=rows('core_check')
    assert len(fixed)==36 and len(core)==len(replay)==9
    assert sum(int(r[2]) for r in fixed)==796853752
    assert [r[:3] for r in core]==[r[:3] for r in replay]
    openings=load('openings')
    for i,name in enumerate(NAMES):
        history=openings['panels'][name]
        opening=history[-1]
        h=opening['length']
        assert len(opening['witness']['chunk_lengths'])==h==len(opening['widths'])
        assert all(v['length']==c[2*i]['length']-j for j,v in enumerate(history))
        assert opening['replay_visits']>0 and history[-2]['length']==h+1
        assert int(core[i][1])>=max(z['length'] for z in c[2*i:2*i+2])
        print(name,*[r[3] for r in fixed if int(r[1])==i],core[i][1],h,history[-2]['projected'])
        line='| '+' | '.join(map(str,[name,*[r[3] for r in fixed if int(r[1])==i],core[i][1],h,history[-2]['projected']]))+' |'
        assert line in note
    print('Opening seconds',openings['seconds'])
    anywhere=load('anywhere')
    upper=load('upper')
    assert anywhere['first_impossible']==upper['first_impossible']==44
    intervals={(i,s,44) for i,m in enumerate(a['lengths']) for s in range(m-43)}
    assert len(intervals)==631
    for attempt in (anywhere,upper):
        assert intervals<=set(map(tuple,attempt['rejected']))
    for filename in ('repeat','repeat_review'):
        attempt=load(filename)
        assert not attempt['hits'] and not attempt['relaxed'] and attempt['tests']==640
    proof=anywhere['witness']
    assert proof['length']==43 and proof['payload']==43 and proof['panel']=='E3'
    source_words=list(source())
    wire=read_eyes()
    for rec in [opening[-1] for opening in openings['panels'].values()]+[proof]:
        i=NAMES.index(rec['panel']) if 'panel' in rec else next(j for j,p in enumerate(NAMES)
                   if openings['panels'][p][-1]==rec)
        y=wire[i][rec.get('payload',0):][:rec['length']]
        w=rec['witness']
        words=source_words[rec['runo']-1]
        text=''.join(words)
        p=w['first_letter']
        assert sum(c in V for c in text[:p])==rec['offset']
        covered={p}
        bank=[]
        for j,k in enumerate(w['chunk_lengths']):
            raw=text[p:p+k]
            assert list(map(len,re.findall('['+V+']+',raw)))==[int(rec['widths'][j])]
            f=w['first_flag'] if j==0 else int(bank[-1]==(raw,0))
            bank.append((raw,f))
            p+=k
            covered.add(p)
        assert p==w['last_exclusive']
        edge=0
        for word in words:
            edge+=len(word)
            if w['first_letter']<edge<p:
                assert edge in covered
        assert all((bank[j]==bank[k])==(y[j]==y[k]) for j in range(len(y)) for k in range(j))
    print('All witness spans and both tables agreed.')
    manifest={}
    for name in ('tapes','log','recheck','merged','fixed_input','small','success'):
        raw=(TMP/name).read_bytes()
        manifest[name]=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
    (OUT/'generated.json').write_text(json.dumps(manifest,indent=1)+'\n')

if __name__=='__main__':
    check()
