"""Usage: phase.py controls | A | B | compare"""
from common import *
from collections import Counter

def build_phase(variant):
    dest=TMP/('phase'+variant)
    subprocess.run(['clang++','-std=c++17','-Wall','-Wextra','-O3',
                    *(['-DPOSITION'] if variant=='B' else []),HERE/'phase.cpp','-o',dest],check=True)
    return dest

def practice(books):
    rng=stream('phase')
    rows=[]
    for lang,(b,starts,meta) in books.items():
        for j,(tag,d,s,e,_) in enumerate(settings()):
            for k,off in enumerate((0,6806,rng.randint(1,6805))):
                stop=STOPS[tag.split('.')[0]]
                t=stop+off
                start=rng.choice(starts)
                key=key_for(rng,len(meta['alphabet']))
                w=[]
                state=S*pow(G,t,P)%P
                deck=d
                seen=set()
                for l in b[start:start+32]:
                    codes=key.copy()
                    if k==2 and l in seen:codes[l]^=1
                    seen.add(l)
                    r,side=divmod(codes[l],2)
                    w.append(deck[r])
                    a=list(deck)
                    a[0],a[r]=a[r],a[0]
                    lo,hi=(r,83) if side else (1,r+1)
                    a[lo:hi]=inputs.replay.shuffled(state,a[lo:hi])
                    state=state*pow(G,hi-lo-1+e,P)%P
                    deck=bytes(a)
                rows.append([lang+str(k)+'.'+tag,e,t,t,*d,*w])
    return rows

def trials():
    panels,_=eyes()
    return [[tag,e,STOPS[name],STOPS[name]+6806+int(name=='D'),*d,*wires[0][:32]]
            for tag,d,s,e,wires in settings(panels)
            for name in [tag.split('.')[0]] if name!='D1']

def run(books,variant,rows,stem):
    data=''
    if variant=='B':
        for b,starts,meta in books.values():
            data+=' '.join(map(str,[len(starts),*starts]))+'\n'
    data+=str(len(rows))+'\n'+''.join(' '.join(map(str,row))+'\n' for row in rows)
    t=time.perf_counter()
    with (TMP/(stem+variant)).open('w') as f,(TMP/(stem+variant+'.log')).open('w') as e:
        subprocess.run([TMP/('phase'+variant)],cwd=TMP,input=data,stdout=f,stderr=e,text=True,check=True)
    print(variant,time.perf_counter()-t)

def compare(stem):
    a,b=[(TMP/(stem+v)).read_bytes().splitlines() for v in 'AB']
    common=min(len(a),len(b))
    assert a[:common]==b[:common]
    print('compared',common,len(a),len(b))
    return [line.decode().split() for line in a[:common]]

def summarize():
    rows=compare('sweep')
    base=json.loads((OUT/'full.json').read_text())['rows']
    hist={}
    visited=0
    for tag,i,n,dead,h1,h2,*x in rows:
        rec=hist.setdefault(tag,dict(phases=0,visits=0,dead=0,peak=0,longest=[Counter() for _ in range(4)]))
        assert int(i)==rec['phases']
        rec['phases']+=1
        visited+=int(n)
        rec['visits']+=int(n)
        rec['dead']+=int(dead)
        rec['peak']=max(rec['peak'],int(n))
        for j in range(4):
            rec['longest'][j][int(x[j])]+=1
            if j%2 and (i=='0' or (i=='1' and tag.startswith('D.'))):
                label=tag if i=='0' else tag.replace('D.','D1.')
                key='eye.'+('EN' if j==1 else 'FI')+'.'+label
                assert int(x[j])==base[key]['levels'][0]['local'][0]['last']
    print(visited,{k:[v['phases'],*[max(m) for m in v['longest']]] for k,v in hist.items()})
    save('phase',dict(per_cell=hist,checked=len(rows),visits=visited,
                      cpu=[(TMP/('sweep'+v+'.log')).read_text().splitlines()[-1] for v in 'AB']))

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='controls':
        books=load_books()
        tasks=practice(books)
        for v in 'AB':
            build_phase(v)
            run(books,v,tasks,'samples')
        checks=compare('samples')
        assert len(checks)==72
        for tag,i,n,dead,h1,h2,*x in checks:
            j=2*int(tag[:2]=='FI')+int(tag[2]!='2')
            assert int(x[j])==32
        save('phase_controls',checks)
    elif mode=='compare':summarize()
    else:
        assert mode in ('A','B') and len(json.loads((OUT/'phase_controls.json').read_text()))==72
        run(load_books(),mode,trials(),'sweep')
