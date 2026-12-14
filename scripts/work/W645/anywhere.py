"""Find a longest internal match and certify its upper bound."""
from margins import *
from random import Random


class Engine:
    def __init__(self,sections,mode):
        self.mode=mode
        self.proc=subprocess.Popen([TMP/'anywhere']+(['alt'] if mode else []),
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.proc.stdin.write(str(len(sections))+'\n')
        for words in sections:
            line=' '.join(words)
            encoded=''.join(str(V.index(c)+1) if c in V else c for c in line)
            self.proc.stdin.write(encoded+'\n')
        self.nodes=self.paths=self.margin=self.tests=0

    def query(self,y):
        self.tests+=1
        self.proc.stdin.write(str(35000000000-self.nodes)+' '+' '.join(map(str,y))+'\n')
        self.proc.stdin.flush()
        for row in self.proc.stdout:
            if row.startswith('END'):
                _,n,k=row.split()
                self.nodes+=int(n)
                self.paths+=int(k)
                return
            if row.startswith('CAP'):
                raise OverflowError('projection cap')
            r,s,w=row.split()
            yield int(r),int(s),w
        raise RuntimeError('missing completion')

    def check(self,layouts,y):
        hit=None
        count=Count()
        for r,s,w in self.query(y):
            if hit:
                continue
            k=list(map(int,w))
            layout=layouts[r]
            if self.mode:
                assert not other(layout,y,s,k,count)
            else:
                choice=solve(y,layout.domains(s,k),count)
                if choice:
                    cert=witness(layout,y,s,k,choice,len(y))
                    hit=dict(runo=r+1,offset=s,widths=w,witness=cert)
            if count.nodes+self.margin>50000000:
                raise OverflowError('margin cap')
        self.margin+=count.nodes
        return hit

    def finish(self):
        self.proc.stdin.close()
        assert self.proc.wait()==0
        return dict(nodes=self.nodes,paths=self.paths,margin=self.margin,tests=self.tests)


def tiny(mode):
    rng=Random(int.from_bytes(hashlib.sha256(b'W645|anywhere|0').digest(),'big'))
    sections=[['A'+''.join(rng.choices('TAEI',k=3))+'E' for _ in range(2)] for _ in range(24)]
    engine=Engine(sections,mode)
    expected=defaultdict(set)
    for r,words in enumerate(sections):
        text=''.join(words)
        for mask in range(256):
            ends=[0,5,10]+[k for j,k in enumerate([1,2,3,4,6,7,8,9]) if (mask>>j)&1]
            ends.sort()
            parts=[text[l:h] for l,h in zip(ends,ends[1:])]
            groups=[re.findall('['+V+']+',w) for w in parts]
            if any(len(g)!=1 for g in groups):
                continue
            for i in range(len(parts)):
                start=sum(len(g[0]) for g in groups[:i])
                for flag in (0,1):
                    tokens=[(parts[i],flag)]
                    for j in range(i+1,min(i+6,len(parts))):
                        tokens.append((parts[j],int(tokens[-1]==(parts[j],0))))
                        widths=''.join(str(len(g[0])) for g in groups[i:j+1])
                        expected[tuple(code(tokens))].add((r,start,widths))
    layouts=[Layout(w) for w in sections]
    for pattern,want in expected.items():
        seen=set()
        y=list(pattern)
        for r,s,w in engine.query(y):
            widths=list(map(int,w))
            if mode:
                ok=other(layouts[r],y,s,widths,Count())
            else:
                ok=solve(y,layouts[r].domains(s,widths),Count())
            if ok:
                seen.add((r,s,w))
        assert want==seen,(pattern,want-seen,seen-want)
    return engine.finish()


def trials(eyes,h):
    return sorted((h-len(set(y[i:i+h])),idx,i) for idx,y in enumerate(eyes)
                  for i in range(len(y)-h+1))


def main():
    before=time.monotonic()
    mode=int(sys.argv[1])
    controls=tiny(mode)
    print('tiny',controls,flush=True)
    sections=[[w for w,_ in r] for r in book()]
    layouts=[Layout(words) for words in sections]
    engine=Engine(sections,mode)
    wire=read_eyes()
    best=None
    h=int(sys.argv[2]) if mode else 46
    rejected=set()
    history=[]
    # Probe the easiest places first, preserving every negative as a
    # subinterval certificate that remains valid in a longer window.
    while True:
        found=False
        for excess,idx,i in trials(wire,h):
            if any(p==idx and i<=j and j+k<=i+h for p,j,k in rejected):
                continue
            y=wire[idx][i:i+h]
            hit=engine.check(layouts,y)
            if engine.tests%50==0:
                print(h,engine.tests,engine.nodes,engine.paths,engine.margin,flush=True)
            if hit:
                best=dict(panel=NAMES[idx],payload=i,length=h,excess=excess,**hit)
                print('witness',h,idx,i,flush=True)
                found=True
                break
            rejected.add((idx,i,h))
        history.append([h,engine.tests,engine.nodes,engine.margin,engine.paths])
        if mode or (not found and best):
            break
        if found:
            h+=1
        elif (h==46 or h<46):
            h-=1
        else:
            raise AssertionError
    stats=engine.finish()
    for _,p,i in trials(wire,h):
        assert any(p==q and i<=j and j+k<=i+h for q,j,k in rejected)
    stats.update(witness=best,first_impossible=h,controls=controls,history=history,
                 rejected=sorted(rejected),seconds=time.monotonic()-before)
    print(stats['history'],stats['seconds'])
    (OUT/('upper.json' if mode else 'anywhere.json')).write_text(json.dumps(stats)+'\n')

if __name__=='__main__':
    main()
