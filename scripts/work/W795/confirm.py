"""Supply any one-route compatible turns directly to the other implementation in memory."""
from digits import *

class Confirmation(Digits):
    def one(self,ev,b,full,seconds):
        head=f'{len(b)} 83 {1+max(t for g,y,t in ev)} {len(ev)} 0 {seconds}\n'+' '.join(map(str,form(b)))+'\n'
        src=head+''.join('%d %d %d\n'%v for v in ev)
        self.p[0].stdin.write(src)
        self.p[0].stdin.flush()
        out=self.p[0].stdout.readline().split()
        self.cpu[0]+=float(out[4])
        if out[0]=='yes':
            a=list(map(int,out[5:]))
            check(ev,b,a);check(full,b,a)
            assert self.trial(ev,b,truth=a,full=full,which=(1,))[0][0]=='yes'
        return [out[0],int(out[1]),float(out[4])]

def main():
    before=time.monotonic()
    E=Confirmation()
    rows=[]
    d=json.loads((OUT/'digits.json').read_text())
    packets={(n,k):(v,w) for n,k,v,w in alltraces()}
    for n,k,label,x,y in d['rows']:
        if x[0]==y[0]!='cap' or not label.startswith('FI'):continue
        ev,full=packets[n,k]
        b=books()[label]
        v=E.one(ev,b,full,1 if x[0]=='yes' else 10)
        assert v[0]!='no'
        rows.append([n,k,label,v])
    E.close()
    print('independent',Counter(v[0] for n,k,label,v in rows),E.cpu,flush=True)
    save('confirmed.json',dict(rows=rows,cpu=E.cpu,elapsed=time.monotonic()-before))
def rotate():
    # A cyclic shift changes only value traversal under free turns. No new menu entry.
    before=time.monotonic()
    E=Confirmation()
    r=rng('rotation')
    prev=json.loads((OUT/'confirmed.json').read_text())
    packets={(n,k):(v,w) for n,k,v,w in alltraces()}
    rows=[]
    for n,k,label,result in prev['rows']:
        if result[0]!='cap':continue
        ev,full=packets[n,k];b=books()[label]
        attempts=[]
        for shift in r.sample(range(1,82),24):
            if E.cpu[0]>35:break
            v=E.one(ev,b[shift:]+b[:shift],full,1.5)
            attempts.append([shift,v])
            if v[0]!='cap':break
        rows.append([n,k,label,attempts])
    E.close()
    print(rows,E.cpu)
    save('rotated.json',dict(rows=rows,cpu=E.cpu,elapsed=time.monotonic()-before))

# A pure row permutation changes the tie order, and a circular rotation changes
# the first candidate in the explicit digit traversal. Replay on the original labels.
def reorder():
    before=time.monotonic()
    E=Digits()
    records=[]
    r=rng('tie_breaks')
    packets={(n,k):(v,w) for n,k,v,w in alltraces()}
    for n,k,label,old_trials in json.loads((OUT/'rotated.json').read_text())['rows']:
        if old_trials[-1][-1][0]!='cap':continue
        ev,full=packets[n,k];b=books()[label]
        attempts=[]
        for _ in range(64):
            order=list(range(83)); r.shuffle(order)
            shift=r.randrange(82)
            bb=b[shift:]+b[:shift]
            p=E.p[1]
            p.stdin.write(f'82 83 {max(t for g,y,t in ev)+1} {len(ev)} 0 0.15\n')
            p.stdin.write(' '.join(map(str,form(bb)))+'\n')
            p.stdin.write(''.join(f'{order[g]} {y} {t}\n' for g,y,t in ev))
            p.stdin.flush()
            v=p.stdout.readline().split()
            E.cpu[1]+=float(v[4])
            attempts.append([v[0],int(v[1]),float(v[4])])
            if v[0]=='yes':
                a=list(map(int,v[5:]))
                restored=[(a[order[g]]+shift)%82 for g in range(83)]
                check(ev,b,restored);check(full,b,restored)
                assert E.trial(ev,b,truth=restored,which=(0,))[0][0]=='yes'
                break
        records.append([n,k,label,attempts])
    E.close()
    print([(n,k,label,len(attempts),attempts[-1]) for n,k,label,attempts in records],E.cpu)
    save('tie_breaks.json',dict(rows=records,cpu=E.cpu,elapsed=time.monotonic()-before))

if __name__=='__main__':
    if '--rotate' in sys.argv:rotate()
    elif '--reorder' in sys.argv:reorder()
    else:main()
