"""All shuffle stops after the deal. Input to native searches grouped by book."""
from base import *
from practice829 import direct
import resource

def schedule():
    decks={};pos=list(range(83));states=[]
    for j in range(1,83):
        s=W.S0*pow(W.G,j,W.P)%W.P
        slot=83-j
        q=(2*s*slot+W.P)//(2*W.P)
        pos=[slot if y==q else q if y==slot else y for y in pos]
        if j<9:continue
        B,state=W.deal(j)
        assert s==state and B==sorted(range(83),key=lambda c:pos[c]) and B[74:]==W.C0
        decks.setdefault(tuple(B),[]).append(j)
        states.append(state)
    assert list(decks)[0]==W.decks()['D9'] and list(decks)[-1]==W.decks()['D']
    return decks

class Engine:
    def __init__(self,route):
        self.p=subprocess.Popen([GEN/('ordered' if sys.argv[1]=='ordered' else 'stops'),route],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    def batch(self,pack,n=82,k=83):
        self.k=k
        self.pack=pack
        lines=[f'{n} {k} {len(pack)}']
        for ev in pack:
            lines.append(str(len(ev)))
            lines.extend('%d %d %d'%tuple(e) for e in ev)
        self.p.stdin.write('\n'.join(lines)+'\n')
    def book(self,word,which,limit):
        self.p.stdin.write(f'{limit}\n'+' '.join(map(str,form(word)))+'\n'+str(len(which))+'\n'+' '.join(map(str,which))+'\n')
        self.p.stdin.flush()
        out=[]
        for i in which:
            row=self.p.stdout.readline().split()
            code,nodes,used=int(row[0]),int(row[1]),float(row[2])
            if code==1:
                turn=list(map(int,row[3:]))
                assert len(turn)==self.k
                replay(self.pack[i],turn,word)
            else:assert code in (0,2) and len(row)==3
            out.append((code,nodes,used))
        return out
    def end(self):
        self.p.stdin.write('0\n')
    def close(self):
        self.p.stdin.close();assert self.p.wait()==0

def controls():
    t=time.monotonic()
    ordered=sys.argv[1]=="ordered"
    stats=Counter()
    r=rng('stops/tiny')
    engines=[Engine(route) for route in ('pairs','powers')]
    for n in range(2,7):
        words=list(M.old.partitions(n))
        pack=[sorted(set((r.randrange(3),r.randrange(n),r.randrange(4)) for i in range(r.randrange(4,17))))
              for j in range(3)]
        for R in engines:R.batch(pack,n,3)
        for word in words:
            expected=[int(any(direct(ev,a,word) for a in itertools.product(range(n),repeat=3))) for ev in pack]
            stats.update('yes' if x else 'no' for x in expected)
            for R in engines:assert [x[0] for x in R.book(word,range(3),1)]==expected
        for R in engines:R.end()
    decks=list(schedule())[1:-1]
    practice=[]
    for lang in (0,1):
        txt=M.old.P.kal(lang);r=rng('stops/full/'+str(lang))
        for i in range(24):
            B=r.choice(decks)
            idx,_,f,_,label,a,N=sample('free',lang,i,r)
            word=books()[label]
            ws=[];roots={}
            for j,n in enumerate(M.old.P.LENS):
                z=r.randrange(len(txt)-200)
                letters=txt[z:z+n-f]
                if j//3!=1:
                    share=(24 if j<3 else 20)-f+1
                    letters=roots.setdefault(j//3,letters[:share])+letters[share:]
                xs=encode(B,f,word,a,N,letters)
                w=[W.C0[j],66,5][:f]+xs
                assert verify(B,f,word,a,N,w)==(None,letters)
                ws.append(w)
            ev,full=M.ranks(ws,B,f)
            # Keep unpinned attempts separate from direct known-turn replay.
            replay(ev,a,word,N)
            rows=[]
            for R,visits in zip(engines,(ev,[e for msg in full for e in msg])):
                R.batch([visits]);row=R.book(word,[0],1 if ordered else .04)[0];R.end()
                assert row[0]!=0
                rows.append(row)
            practice.append([lang,i,label,rows])
    for R in engines:R.close()
    print(stats,Counter(x[0] for r in practice for x in r[-1]),flush=True)
    save('ordered_controls' if ordered else 'stops_controls',dict(tiny=stats,fields='lang i label two_routes',rows=practice,elapsed=time.monotonic()-t))

def stream(part,route):
    rnghead=rng('heads')
    order=schedule()
    remaining=list(order)[1:-1]
    for name,ws,D in packets():
        if (part=='eyes')!=(name=='eye'):continue
        head=list(range(74))
        if name[0]=='d':rnghead.shuffle(head)
        def alter(B):
            return tuple(B[i] for i in head)+B[74:]
        assert all(alter(b)==D[d] for d,b in W.decks().items())
        pack=[];barred=[]
        # Inverse-position arithmetic and explicit physical deletion. Avoid
        # reconstructing the unchanged rows a second time for each stop.
        for B in remaining:
            deck=alter(B)
            if deck[0]==ws[0][1]:barred.append(order[B][0])
            assert len({tuple(w[1:3]) for w in ws})==1 and ws[0][1]!=ws[0][2]
            physical=lists(deck)
            pos=[deck.index(i) for i in range(83)]
            records=[]
            for w in ws:
                for t,(g,x) in enumerate(zip(w[2:],w[3:])):
                    y=pos[x]-int(pos[g]<pos[x])
                    assert physical[g][y]==x and x!=g
                    records.append((g,y,t))
            pack.append(sorted(set(records)) if route=='pairs' else records)
        yield name,pack,barred

def run(route,part,limit,prior=None):
    start=time.monotonic();parent=time.process_time();used=0.
    decks=schedule()
    labels=list(patterns())
    alias=list(decks.values())
    rows=[];missing={};eligible={}
    if prior:
        for path in prior.split(','):
            data=json.loads((OUT/(path+'.json')).read_text())
            assert data['route']==route and data['part']==part
            for name,barred,entries in data['rows']:
                for label,row in zip(labels,entries):
                    for j,code in enumerate(row):
                        if code!='.':eligible[name,label,j]=code
    budget=150 if part=='null' else 200
    R=Engine(route)
    for name,pack,barred in stream(part,route):
        R.batch(pack)
        grid=[];stats=Counter()
        for label in labels:
            which=[j for j in range(len(pack)) if eligible.get((name,label,j),'2')=='2']
            if used+limit*len(which)>budget:which=[]
            row=['.']*len(pack)
            result=R.book(books()[label],which,limit)
            for j,(code,nodes,cpu) in zip(which,result):
                row[j]=str(code)
                stats[code]+=1;used+=cpu
                if code==2:missing.setdefault(name,[]).append([label,alias[j+1][0],nodes])
            grid.append(''.join(row))
        rows.append([name,barred,grid])
        R.end()
        print(name,stats,used,flush=True)
    R.close()
    child=resource.getrusage(resource.RUSAGE_CHILDREN)
    save('stops_'+route+'_'+part+('_'+str(limit) if prior else ''),dict(
        route=route,part=part,prior=prior,limit=limit,aliases=alias,books=labels,
        fields='packet c1_barred_representatives decisions_by_book_across_interior_decks',
        code='0 no 1 yes 2 cap . skipped',rows=rows,inner_cpu=used,cpu=child.ru_utime+child.ru_stime,
        parent=time.process_time()-parent,elapsed=time.monotonic()-start,
        missing=missing if part=='eyes' else {}))
if __name__=='__main__':
    if sys.argv[1] in ('controls','ordered'):controls()
    else:run(sys.argv[1],sys.argv[2],float(sys.argv[3]),*sys.argv[4:])
