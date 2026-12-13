"""Fresh key-level learning curves. Each row represents one independent key."""
from transfer import (D,L,OUT,PAIRS,F,verse,draw,rng,pools,table,direct,residual,
                      aliases,select)
import sys,time,json
from operator import itemgetter
S=(1,4,8)

def sources(poems,group,tag,i):
    r=rng(tag,i)
    packet=[]
    for n,k in zip(L,r.sample(group,9)):
        start=r.randint(0,len(poems[k])-n+1)
        packet.append(poems[k][start:start+n-1])
    return packet

def panelsets(lang,book,i,namespace='scale'):
    poems,seats=book
    tag=namespace+'-'+lang
    g,k=pools(seats,tag+'-key',i)
    h,other=pools(seats,tag+'-other',i)
    groups=rng(tag+'-split',i).sample(range(16,50),34)
    for j in range(8):
        u=8*i+j
        a=sources(poems,groups[:17],tag+'-A',u)
        b=sources(poems,groups[17:],tag+'-B',u)
        yield u,a,b,(g,k),(h,other)

def make(y,tag,u,held):
    t=table(y,tag+'-base',u)
    assert direct(y)==t[0]
    r=residual(t)
    if not held: return r
    z=table(y,tag+'-test',u)
    assert t[0]==z[0]
    return r,z

def sumlist(vecs):
    return [sum(col) for col in zip(*vecs)]

def aggregate(data,idx):
    # Return test vector and centered numerator for each stage.
    acc=[0]*200
    num=0
    values={}
    grab=itemgetter(*idx) if idx else None
    for j,(r,t) in enumerate(data,1):
        if idx:
            v=[sum(grab(row)) for row in t] if len(idx)>1 else list(map(grab,t))
            acc=[x+y for x,y in zip(acc,v)]
            num+=sum(r[q] for q in idx)
        if j in S:
            values[j]=[sum(v>=acc[0] for v in acc[1:]),num,acc[0]]
            assert acc[0]==sum(t0[0][q] for q in idx for _,t0 in data[:j])
    return values,acc

def check():
    v=[([199,398,1],[[1,2,3]]+[[0,1,3] for _ in range(199)]) for _ in range(8)]
    assert aggregate(v,[])[0][8]==[199,0,0]
    assert aggregate(v,[0,1])[0][8]==[0,4776,24]
    v[-1][1][42][0]+=16
    assert aggregate(v,[0,1])[0][8]==[1,4776,24]
    assert aggregate(v,[0,1])[0][4]==[0,2388,12]

def trial(lang,book,i,mode):
    tag='scale-'+lang+'-'+mode
    data={name:[] for name in 'AUBCV'}
    for u,a,b,(g,key),(h,other) in panelsets(lang,book,i):
        for name,src,group,k in [('A',a,g,key),('B',b,g,key),('C',b,h,other)]:
            y=verse.encode(src,group,k,rng(tag+'-'+name,u),mode=='cycle')
            data[name].append(make(y,tag+'-'+name,u,name!='A'))
            if name in 'AB':
                twin='U' if name=='A' else 'V'
                z=draw(y,F,rng(tag+'-twin'+name,u))
                data[twin].append(make(z,tag+'-'+twin,u,name=='B'))
    flags=aliases(key)
    oracle=rng('scale-'+lang+'-oracle',i).sample([q for q in range(D) if flags[q]],34)
    row=dict(i=i,mode=mode,oracle=aggregate(data['B'],oracle)[0],sizes={})
    for n in S:
        idx,twin=[select(sumlist(data[z][:n])) for z in 'AU']
        same=[q for q in idx if flags[q]]
        diff=[q for q in idx if not flags[q]]
        whole,allv=aggregate(data['B'],idx)
        true,tv=aggregate(data['B'],same)
        false,fv=aggregate(data['B'],diff)
        assert allv==[a+b for a,b in zip(tv,fv)]
        assert all(whole[j][1]==true[j][1]+false[j][1] for j in S)
        row['sizes'][n]=dict(hits=len(same),twinHits=sum(flags[q] for q in twin),
                shared=whole,same=true,diff=false,changed=aggregate(data['C'],idx)[0],
                twin=aggregate(data['V'],twin)[0])
    return row

def run(lang):
    check()
    start=time.monotonic()
    book=verse.book(lang)
    rows=[]
    for i in range(64):
        for mode in ('cycle','iid'):
            rows.append(trial(lang,book,i,mode))
        if (i+1)%4==0:
            print(lang,i+1,round(time.monotonic()-start,2),flush=True)
    (OUT/('scale_'+lang+'.json')).write_text(json.dumps(
        dict(seconds=time.monotonic()-start,rows=rows),separators=(',',':'))+'\n')
if __name__=='__main__':
    for lang in sys.argv[1:]: run(lang)
