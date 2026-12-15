"""A four-character gap anywhere among the 64 supplied positions."""
from base import *
from practice import draw
import sys
SLOW=False
ed=C.CDLL(str(TMP/'edits.dylib'))
ed.index_gap.argtypes=[ptr,vp,ip,ip,ip,ip,ip]
ed.index_gap.restype=vp
ed.drop_gap.argtypes=[vp];ed.drop_gap.restype=None
ed.edit.argtypes=[vp,ptr,ptr,ptr,ip,ip,ip,ptr,ip,vp,C.c_double]
ed.edit.restype=ip
class Gap:
    def __init__(self,a,b,starts,L,c,r,rem):
        tic=time.process_time()
        assert c<=L and max(starts)+L+4<=len(b)
        self.r=2 if r and SLOW else r
        self.ptr=ed.index_gap(b,(ip*len(starts))(*starts),len(starts),a,L,c,r)
        rem[r]-=time.process_time()-tic
    def __del__(self):
        if getattr(self,'ptr',None):
            ed.drop_gap(self.ptr)
    def run(self,m,w,rem):
        tic=time.process_time()
        s=(C.c_uint64*2)()
        route=int(bool(self.r))
        k=ed.edit(self.ptr,m.b,m.s,m.q,len(m.b),*m.steps,w,self.r,s,rem[route])
        rem[route]-=time.process_time()-tic
        if k<0 or rem[route]<0: raise TimeoutError
        return k,list(s)

def controls():
    tic=time.process_time()
    rand=rng('edits')
    rem=[30.,30.]
    count=Counter()
    for c in range(5):
        n=4
        m=Model('',*[bytes(rand.sample(range(n),n)) for _ in range(3)],rand.choice([(1,2),(-1,1)]))
        t=bytes([0,1,1,0])
        b=t[:c]+bytes(4)+t[c:]
        ix=[Gap(2,b,[0],4,c,r,rem) for r in range(2)]
        hits=set()
        moves=m.moves()
        for r,v in itertools.permutations(range(n),2):
            for d in (0,1):
                for mid in itertools.product(moves,repeat=4):
                    deck=m.b
                    w=[]
                    for i,x in enumerate(t):
                        if i==c:
                            for g in mid: deck=bytes(deck[j] for j in g)
                        w.append(deck[v if x else r])
                        deck=bytes(deck[j] for j in moves[2 if x else d])
                    hits.add(bytes(w))
        for w in itertools.product(range(n),repeat=4):
            w=bytes(w)
            full=w[:c]+bytes(4)+w[c:]
            u,v=[q.run(m,full,rem)[0] for q in ix]
            assert u==v and (u==4)==(w in hits)
            count['tiny']+=1
            count['positive']+=u==4
    for a,(book,starts,_) in books().items():
        for i,m in enumerate(menu()[0]*2):
            key=draw(m,a,rand)
            o=rand.choice(starts)
            c=[0,60,rand.randrange(61)][i%3]
            t=book[o:o+64]
            deck=m.b
            moves=m.moves()
            w=[]
            for j,x in enumerate(t):
                if c<=j<c+4:
                    w.append(rand.randrange(83))
                    g=rand.choice(moves)
                else:
                    slot,h=divmod(key[x]-1,2)
                    w.append(deck[slot])
                    g=moves[2 if x==a-1 else h]
                deck=bytes(deck[y] for y in g)
            for r in (0,1):
                assert Gap(a,t,[0],60,c,r,rem).run(m,bytes(w),rem)[0]==60
            count['plants']+=1
    result=dict(counts=count,cpu=time.process_time()-tic)
    save('editcheck',result)
    print(result,flush=True)

def run(mode,seconds):
    ref=json.loads((OUT/'screen.json').read_text())
    rows,_=old.common.messages()
    rem=[seconds,seconds]
    data={}
    for tag,rr,head in packets(rows):
        if mode=='controls' and tag in ('matched','full'): continue
        if mode!='controls' and tag!=mode: continue
        before=rem[:]
        cells={}
        for a,(book,starts,_) in books().items():
            subset=starts if tag=='full' else starts[:1000]
            tests={}
            for m in menu()[0]:
                if head is not None:
                    m=m._replace(b=bytes(m.b[j] for j in head)+m.b[74:])
                for f in (1,3):
                    name=f'{a}/{m.name}/c{f}'
                    tests[name]=m,rr[0][f:f+64],ref[tag]['cells'][name][0][0][0]
                    cells[name]=[]
            for c in range(max(t[2] for t in tests.values())+1):
                todo=[k for k,t in tests.items() if c<=t[2]]
                for L in (24,60):
                    if not todo: break
                    later=[]
                    for r in (0,1):
                        ix=Gap(a,book,subset,L,c,r,rem)
                        for name in todo:
                            m,w,limit=tests[name]
                            mx,stats=ix.run(m,w,rem)
                            if r==0: cells[name].append([c,L,mx,stats])
                            else:
                                assert cells[name][-1][:3]==[c,L,mx]
                                cells[name][-1].append(stats)
                                if mx==L: later.append(name)
                        del ix
                    todo=later
                if tag in ('matched','full'):
                    print(a,c,len(todo),rem,flush=True)
        cpu=[x-y for x,y in zip(before,rem)]
        data[tag]=dict(cpu=cpu,cells=cells)
        save('edit_'+mode,data)
        print(tag,cpu,rem,max(v[2] for ary in cells.values() for v in ary),flush=True)

if __name__=='__main__':
    SLOW='slow' in sys.argv
    if sys.argv[1]=='practice':
        controls()
    else:
        run(sys.argv[1],float(sys.argv[2]))
