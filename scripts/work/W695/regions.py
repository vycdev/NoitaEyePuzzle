"""Follow-up 4. No continuous key estimation. Check all sign regions for feasibility."""
from collections import defaultdict
import itertools
import subprocess
from rewind import P,G,S,inputs,save,ph,prose,sc
from period import BULK

MASK=2**64-1


def mix(x):
    x=((x^(x>>30))*0xbf58476d1ce4e5b9)&MASK
    x=((x^(x>>27))*0x94d049bb133111eb)&MASK
    return x^(x>>31)


def encode_input(rows):
    return ''.join(' '.join(map(str,[len(msg),*msg]))+'\n' for msg in rows)


def boundaries(stride,horizon,a,b,d):
    tag=0
    decks=[]
    for k in range(horizon+1):
        v=S*pow(G,-k*stride,P)%P
        deck=list(range(83))
        for i in range(82,0,-1):
            v=ph.step(v)
            j=((i*d+a)*v+b*P)//(P*d)
            high=j-i*v//P
            assert high in [0,1]
            if high:
                tag ^= mix(1+k*82+82-i)
            deck[i],deck[j]=deck[j],deck[i]
            if k==0 and i==74:
                d9=bytes(deck)
        decks.append(bytes(deck))
    return tag,d9,decks[0],decks[1:]


def plant(stride,inv,variant):
    horizon=43
    # Off the nearest rule also check a deliberate tie in a proposal.
    a,b,d=0,1,2
    if variant:
        values=[]
        for k in range(1,horizon+1):
            x=S*pow(G,-k*stride,P)%P
            for i in range(82,0,-1):
                x=x*G%P
                values.append(P-i*x%P)
        b=min(values,key=lambda v:abs(2*v-P))
        d=P
    tag,d9,deck,back=boundaries(stride,horizon,a,b,d)
    assert d9[74:]==sc.D[74:]
    size=(30 if inv else 27) if stride==83 else 5
    def bank(k):
        rows={}
        for i in range(k,0,-1):
            q=back[i-1]
            if inv:
                q=sc.inverse(q)
            if q[0] and q[0] not in rows:
                rows[q[0]]=(i,q)
        return list(rows.values())
    candidates=[(k,bank(k)) for k in range(1,horizon+1)]
    k,rows=next((k,r) for k,r in candidates if len(r)==size and r[-1][0]==1)
    dk=int(inv)
    f=1+2*inv
    book=sc.BOOKS[inv*2]
    text=prose()[inv]
    msgs=[]
    want=[]
    for i,n in enumerate(sc.LENS):
        pt=[book.index(x)%size for x in text[5000+123*i:5000+123*i+n-f]]
        head=bytes([deck[74+i],66,5][:f])
        body=ph.encrypt((d9,deck)[dk],[r[1] for r in rows],pt)
        msgs.append(head+body)
        want.append([tag,inv,k,size,dk,f,i]+[rows[x][0] for x in pt])
    return horizon,msgs,tag,want,(a,b,d)


def evaluate(binary,stride,horizon,msgs,tag=None):
    f=BULK/'panels.txt'
    f.write_text(encode_input(msgs))
    cmd=[str(BULK/binary),str(stride),str(horizon),str(f)]
    if tag is not None:
        cmd.append(str(tag))
    r=subprocess.run(cmd,capture_output=True,text=True,timeout=900)
    if r.returncode:
        raise RuntimeError([cmd,r.returncode,r.stderr])
    out=defaultdict(list)
    for line in r.stdout.splitlines():
        field,*v=line.split()
        out[field].append(list(map(int,v)))
    for field in out:
        out[field].sort()
    return dict(out),float(r.stderr)


def run():
    controls=[]
    for stride,inv,variant in itertools.product((82,83),(0,1),(0,1)):
        horizon,msgs,tag,want,params=plant(stride,inv,variant)
        out,secs=evaluate('vertices',stride,horizon,msgs,tag)
        alt,secs2=evaluate('polygons',stride,horizon,msgs,tag)
        assert out==alt and all(w in out['full'] for w in want)
        controls.append([stride,inv,params,want[0][:6],len(want),secs,secs2])
        print('plant',controls[-1],flush=True)
    save('region_controls',controls)
    _,data=inputs()
    for stride in (82,83):
        horizon=96
        while True:
            out,secs=evaluate('vertices',stride,horizon,data)
            print('by corners',stride,horizon,out['totals'],secs,flush=True)
            alt,secs2=evaluate('polygons',stride,horizon,data)
            print('by clipping',stride,horizon,alt['totals'],secs2,flush=True)
            assert out==alt
            cells,decks,limit,cap,packets,complete,*_=out['totals'][0]
            assert decks==31 and cells>0
            assert sum(v for a,v in out['width'])*4==packets
            assert sum(v for code,x,v in out['depth'])==packets*9
            assert sum(v for code,v in out['cut'])*4==packets
            print('max depths',[(a,max((x for code,x,v in out['depth']
                                           if a==0 or code%1000//10==a),default=None))
                                for a in [0,27,30]],flush=True)
            out.update(horizon=horizon,stride=stride,seconds=[secs,secs2])
            save('regions'+str(stride),out)
            if complete:
                print(out['full'])
                return
            if not cap:
                break
            horizon*=2
            assert horizon<=255, 'switch byte row indexes to a wider type before larger runs'


if __name__=='__main__':
    run()
