from depth import *
from math import lcm
from fractions import Fraction

def prices(name):
    x=json.loads((out/'prices.json').read_text())[name]
    w={int(i):Fraction(j).limit_denominator(10000) for i,j in x['dual'].items()}
    unit=lcm(*(x.denominator for x in w.values()))
    return unit,{i:int(t*unit) for i,t in w.items()}

class Classes:
    def __init__(self,a,unit,w,penalty=None):
        self.a=a
        self.unit=unit
        self.costs=w
        self.cuts=[sum(1<<j for j in c) for c in a.cuts]
        self.support=sum(1<<i for i in w if w[i])
        self.full=sum(1<<i for i in w)
        self.total=sum(w.values())
        self.classes={}
        self.count=[0,0]
        self.calls=0
        self.extended=0
        def extend(t,d,p,m,weight):
            for i in bits(p):
                p^=1<<i
                h=m|1<<i
                value=weight+w[i]
                c=self.peak(h)
                gap=self.unit*c-value if penalty is None else self.unit+penalty*c-value
                assert gap>=0
                self.count[t]+=1
                self.classes.setdefault(h,[]).append((t,c,gap))
                extend(t,d,p&~d[i],h,value)
        for t,d in enumerate(a.g):
            extend(t,d,self.support,0,0)
    def peak(self,m):
        return max(size(c&m) for c in self.cuts)
    def fill(self,groups,remaining):
        self.extended+=1
        if not remaining:return groups
        few=None
        for i in bits(remaining):
            opt=[]
            for j,(m,c,typ) in enumerate(groups):
                valid=[t for t in typ if not self.a.g[t][i]&m]
                if valid and self.peak(m|1<<i)<=c:opt.append((j,(m|1<<i,c,valid)))
            if not opt:return None
            if few is None or len(opt)<len(few):
                pivot=i
                few=opt
        for j,g in few:
            z=self.fill(groups[:j]+[g]+groups[j+1:],remaining^(1<<pivot))
            if z:return z
    def cover(self,k,ignore=False):
        self.calls=self.extended=0
        slack=k*self.unit-self.total
        bank={i:[] for i in bits(self.support)}
        for m,r in self.classes.items():
            t,c,g=r[0]
            if g>slack:continue
            for i in bits(m):bank[i].append((g,-size(m),m,c))
        for choices in bank.values():choices.sort()
        dead=set()
        def dfs(mask,left,path):
            self.calls+=1
            if hasattr(self,'penalty') and (len(path)>k or sum(p[1] for p in path)>30):return None
            if not mask:
                if ignore:return True
                return self.fill(path,self.full^self.support)
            if ignore and (mask,left) in dead:return None
            few=None
            for i in bits(mask):
                opt=[]
                for g,_,m,c in bank[i]:
                    if g>left:break
                    if m&mask==m:opt.append((g,m,c))
                    if few and len(opt)>=len(few):break
                if not opt:return None
                if not few or len(opt)<len(few):few=opt
            for g,m,c in few:
                z=dfs(mask^m,left-g,path+[(m,c,[t for t,_,_ in self.classes[m]])])
                if z:return z
            if ignore and len(dead)<300000:dead.add((mask,left))
        ans=dfs(self.support,slack,[])
        result=dict(k=k,calls=self.calls,extensions=self.extended,ok=bool(ans))
        if ans and not ignore:
            solution=sorted([(typ[0],c,list(bits(m))) for m,c,typ in ans])
            route={i:j for j,(_,_,v) in enumerate(solution) for i in v}
            route.update(dict.fromkeys(self.a.g[0].keys()-route.keys(),0))
            s=sum(t==0 for t,c,v in solution)
            ev=simulate(self.a.runs,route,s)
            assert ev['peak']==[c for t,c,v in solution]
            if hasattr(self,'penalty'):
                assert sum(ev['peak'])==30 and len(solution)<=k
            else:assert sum(ev['peak'])==k
            result.update(route=route,events=ev,s=s)
        return result

def controls():
    counts=Counter()
    for i in range(64):
        r=random.Random(int.from_bytes(hashlib.sha256(f'W653|cells|{i}'.encode()).digest(),'big'))
        z=[(j,0,[r.randrange(5) for _ in range(r.randint(8,16))]) for j in range(2)]
        a=Instance(z)
        v=sorted(set().union(*a.cuts))
        assert v
        n=len(v)
        best=n
        visited=0
        # Canonical recursion over every typed partition, then literal replay.
        def visit(j,s,q,assigned):
            nonlocal best,visited
            if j<n:
                for d in range(s+1):
                    visit(j+1,s+(d==s),q,assigned+[d])
                for d in range(q+1):
                    visit(j+1,s,q+(d==q),assigned+[-d-1])
                return
            route=dict.fromkeys(a.g[0],0)
            route.update(zip(v,[d if d>=0 else s-1-d for d in assigned]))
            ev=simulate(z,route,s)
            visited+=1
            if ev:best=min(best,sum(ev['peak']))
        visit(0,0,0,[])
        c=Classes(a,n,dict.fromkeys(v,1))
        assert c.cover(best,False)['ok']
        assert all(not c.cover(k,True)['ok'] for k in range(1,best))
        counts['assignments']+=visited
        counts[best]+=1
    return counts

if __name__=='__main__':
    data=dict(tiny=controls())
    for name,r in frames().items():
        if name=='M':continue
        inst=Instance(r)
        a=Classes(inst,*prices(name))
        rec=data[name]=dict(count=a.count,total=a.total,unit=a.unit,proofs=[])
        print(name,rec,flush=True)
        if name=='payload':
            z=data['body']['proofs'][-1]
            ev=simulate(r,z['route'],z['s'])
            assert sum(ev['peak'])==(a.total+a.unit-1)//a.unit
            rec['proofs'].append(dict(source='body',events=ev))
            (out/'packing.json').write_text(json.dumps(data,indent=1)+'\n')
            continue
        for k in range((a.total+a.unit-1)//a.unit,33):
            relaxed=budget(a.cover,k,True)
            print('relax',relaxed,flush=True)
            rec['proofs'].append(relaxed)
            if relaxed.get('ok'):
                z=budget(a.cover,k)
                print(z,flush=True)
                rec['proofs'].append(z)
                if z.get('ok'):break
            elif 'ok' not in relaxed:break
        (out/'packing.json').write_text(json.dumps(data,indent=1)+'\n')
