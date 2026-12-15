"""One-exchange extension and reusable grouped trials. No anonymous assignments saved."""
from collections import defaultdict
from itertools import product,combinations
import hashlib
import time
from model import *

def mixed(ev,turn,b,mode):
    by=defaultdict(list)
    for g,y,t in ev:
        a=turn[g]
        seq=b[a:]+b[:a]
        x=seq[y]
        by[t].append((seq.count(x),seq[:y].count(x)))
    for visits in by.values():
        u=0
        for m,o in visits:
            u=max(u,min(C.bins(m,o,s)[0] for s in mode))
        for m,o in visits:
            if not any(o==int(m*u if s=='F' else (m-1)*u+Fraction(1,2)) for s in mode):return False
    return True

class Engine:
    def __init__(self):
        self.runs=[subprocess.Popen([GEN/'batch',method],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
                   for method in ('pair','tape')]
        self.cpu=[0,0]
    def close(self):
        for p in self.runs:
            p.stdin.close()
            assert p.wait()==0
    def solve(self,packets,menu,s,k=83,limit=1300):
        mode='M' if s=='RF' else s
        header=f'{len(menu[0])} {k} {len(packets)} {len(menu)} {mode} {limit}\n'
        src=[''.join([str(len(events))+'\n']+['%d %d %d\n'%e for e in events]) for events in packets]
        for j,p in enumerate(self.runs):
            data=header+''.join(src)
            if j:
                data=header+''.join(''.join([str(len(ev))+'\n']+['%d %d %d\n'%e for e in reversed(ev)]) for ev in packets)
            data+=''.join(' '.join(map(str,form(b)))+'\n' for b in menu)
            p.stdin.write(data)
            p.stdin.flush()
        outcomes=[]
        for i,p in enumerate(self.runs):
            rows=[]
            checked=set()
            while True:
                tok=p.stdout.readline().split()
                assert tok
                if tok[0]=='end':
                    assert int(tok[1])==len(rows)
                    self.cpu[i]=float(tok[3])
                    break
                if tok[0]=='Y':
                    j,h=map(int,tok[1:3])
                    a=list(map(int,tok[3:]))
                    assert len(a)==k and all(0<=v<len(menu[j]) for v in a)
                    assert mixed(packets[h],a,menu[j],s)
                    if mode!='M':replay(packets[h],a,menu[j],s,k)
                    checked.add((j,h))
                else:
                    assert tok[0]=='C' and int(tok[1])==len(rows) and len(tok[2])==len(packets)
                    if '3' in tok[2]:
                        for j,z in enumerate(tok[2]):
                            assert (z=='3')==((len(rows),j) in checked)
                    rows.append(tok[2])
            outcomes.append(rows)
        done=min(map(len,outcomes))
        verified=[]
        for j in range(done):
            x,y=[q[j] for q in outcomes]
            assert [('3'==v,'0'==v) for v in x]==[('3'==v,'0'==v) for v in y]
            verified.append((x,y))
        return verified

def test(E):
    r=rng('edge')
    stats=Counter()
    for n in range(2,6):
        menu=list(old.partitions(n))
        packets=[[(r.randrange(3),r.randrange(n),r.randrange(4)) for i in range(10)] for j in range(3)]
        for s in ('R','F','RF'):
            rows=E.solve(packets,menu,s,3)
            assert len(rows)==len(menu)
            for b,(x,y) in zip(menu,rows):
                for events,z in zip(packets,x):
                    expect=False
                    for a in product(range(n),repeat=3):
                        if s!='RF':q=old.direct(events,a,b,s,None)
                        else:
                            q=True
                            for t in range(4):
                                opts=[]
                                for g,j,u in events:
                                    if t!=u:continue
                                    seq=b[a[g]:]+b[:a[g]]
                                    c=seq[j]
                                    opts.append((seq.count(c),seq[:j].count(c)))
                                if not any(all(o in (m*v//120,((m-1)*v+60)//120) for m,o in opts) for v in range(120)):
                                    q=False;break
                        if q:
                            expect=True;break
                    assert expect==(z=='3')
                    stats['tiny_'+s+'_'+str(expect)]+=1
    from practice import material
    for lang in range(2):
        r=rng('exchange/'+str(lang))
        for j in range(24):
            idx,B,f,s,b,a,dr=material('free',lang,j,r)
            b=list(b)
            i,h=r.choice([(i,h) for i,h in combinations(range(82),2) if b[i]!=b[h]])
            b[i],b[h]=b[h],b[i]
            b=''.join(b)
            ws=[]
            for l,length in enumerate(old.P.LENS):
                z=r.randrange(len(old.P.kal(lang))-200)
                msg=old.P.kal(lang)[z:z+length-f]
                xs=old.encode(B,f,s,b,a,dr,msg)
                ws.append([W.C0[l],66,5][:f]+xs)
            ev,full=ranks(ws,B,f)
            for mode in (s,'RF'):
                assert E.solve([ev],[b],mode)==[('3','3')]
                stats['plant_'+mode]+=1
    return stats

def traces():
    groups=[];names=[]
    for name,w,D in packets():
        for d in D:
            ev,full=ranks(w,D[d],3)
            if ev is None:continue
            v,other=ranks(w,D[d],1)
            assert all(seq[2:]==[(g,y,t+2) for g,y,t in tail] for seq,tail in zip(other,full) if seq)
            groups.append(ev)
            names.append([name,d])
    return groups,names

def variants():
    known=set()
    for label,b in books().items():
        fresh=[]
        count=0
        for j,h in combinations(range(82),2):
            if b[j]==b[h]:continue
            count+=1
            q=b[:j]+b[h]+b[j+1:h]+b[j]+b[h+1:]
            key=bytes(form(q))
            if key not in known:
                known.add(key)
                fresh.append(key)
        yield label,count,fresh

def main():
    before=time.monotonic()
    E=Engine()
    stats=test(E)
    print(stats,E.cpu,flush=True)
    pack,names=traces()
    data=[]
    fields='book named unique done combined_hist strict_rechecks'
    for label,count,fresh in variants():
        hists=[Counter() for v in names]
        done=0; strict=[]
        for start in range(0,len(fresh),100):
            batch=fresh[start:start+100]
            paired=E.solve(pack,batch,'RF')
            for j,(x,y) in enumerate(paired):
                for h,(v,w) in enumerate(zip(x,y)):
                    hists[h][v+w]+=1
                    if v=='3':
                        for s in 'RF':
                            ret=E.solve([pack[h]],[batch[j]],s)
                            if not ret:raise RuntimeError('strict cap')
                            strict.append([start+j,h,s,*ret[0]])
                done+=1
            if len(paired)<len(batch):break
        row=[label,count,len(fresh),done,hists,strict]
        data.append(row)
        print(label,count,len(fresh),done,hists[:2],len(strict),E.cpu,flush=True)
        save('exchange.json',dict(controls=stats,fields=fields,packets=names,rows=data,cpu=E.cpu,elapsed=time.monotonic()-before))
        if done!=len(fresh):break
    E.close()

if __name__=='__main__':main()
