"""Reorder open anonymous digit searches. No changes to satisfying assignments."""
from digits import *

class Rerun:
    def __init__(self):
        self.pair=subprocess.Popen([GEN/'guide','pairs'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.alt=Digits()
        self.cpu=0.
    def close(self):
        self.pair.stdin.close()
        assert self.pair.wait()==0
        self.alt.close()
    def trial(self,ev,b,mode,k=83,full=None,seconds=.28):
        T=1+max(t for g,y,t in ev)
        base=f'{len(b)} {k} {T} {len(ev)} {mode*2} {seconds}\n'+' '.join(map(str,form(b)))+'\n'
        self.pair.stdin.write(base+''.join('%d %d %d\n'%e for e in ev))
        self.pair.stdin.flush()
        fields=self.pair.stdout.readline().split()
        assert fields[0] in ('yes','no','cap')
        cpu=float(fields[4])
        self.cpu+=cpu
        if fields[0]=='yes':
            a=list(map(int,fields[5:]))
            assert len(a)==k and all(0<=v<len(b) for v in a)
            check(ev,b,a)
            if full:check(full,b,a)
            assert self.alt.trial(ev,b,k,truth=a,full=full,which=(1,))[0][0]=='yes'
        return [fields[0],*map(int,fields[1:4]),cpu]
    def decide(self,ev,b,full=None):
        out=[]
        for mode in (0,1):
            v=self.trial(ev,b,mode,full=full)
            out.append(v)
            if v[0]!='cap':break
        return out

def main():
    before=time.monotonic()
    E=Rerun()
    r=rng('priority')
    stats=Counter()
    for n in range(2,6):
        for b in old.partitions(n):
            ev=[(r.randrange(3),r.randrange(n),r.randrange(5)) for i in range(r.randrange(4,21))]
            expected=any(direct(ev,b,a) for a in product(range(n),repeat=3))
            for mode in (0,1):
                q=E.trial(ev,b,mode,k=3)
                assert q[0]==('yes' if expected else 'no')
                stats[q[0]]+=1
    plants=[]
    for ev,b,a in trials():
        result=E.decide(ev,b)
        assert result[-1][0]!='no'
        plants.append(result)
    print('positive',stats,Counter((j//24,len(row),row[-1][0]) for j,row in enumerate(plants)),E.cpu,flush=True)
    prev=json.loads((OUT/'digits.json').read_text())
    records=[]
    packets={(n,d):(ev,full) for n,d,ev,full in alltraces()}
    for n,d,label,x,y in prev['rows']:
        if x[0]==y[0]!='cap':continue
        ev,full=packets[n,d]
        if x[0]=='yes':
            # Re-obtain a positive and supply it to the independent checker when the latter timed out.
            runs=[E.trial(ev,books()[label],0,full=full)]
            if runs[0][0]=='cap':runs.append(E.trial(ev,books()[label],1,full=full))
            assert runs[-1][0]!='no'
        else:
            runs=E.decide(ev,books()[label],full)
        records.append([n,d,label,runs])
        if len(records)%20==0:
            print(len(records),n,d,label,Counter(v[-1][0] for _,_,_,v in records),E.cpu,E.alt.cpu,flush=True)
            save('guided.json',dict(tiny=stats,plants=plants,rows=records,cpu=[E.cpu,E.alt.cpu[1]],elapsed=time.monotonic()-before))
    E.close()
    save('guided.json',dict(tiny=stats,plants=plants,rows=records,cpu=[E.cpu,E.alt.cpu[1]],elapsed=time.monotonic()-before))
if __name__=='__main__':main()
