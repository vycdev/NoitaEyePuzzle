import hashlib, json, random, time
from collections import Counter
from itertools import combinations
from screen import OUT,KEY,MENU,SIZE,ABC,inputs,reference,controls

def packet(seed,arm,rows):
    rng=random.Random(int(hashlib.sha256(('W650|%s|%d'%(arm,seed)).encode()).hexdigest(),16))
    for row in rows:
        stop={'N':0,'P':23}[arm]
        tail=list(row[stop:])
        while True:
            for j in range(len(tail)-1,0,-1):
                i=rng.randrange(j+1)
                tail[j],tail[i]=tail[i],tail[j]
            body=bytes([66])+row[:stop]+bytes(tail)
            if all(body[t]!=body[t-1] for t in range(1,len(body))):
                assert Counter(body[1:])==Counter(row)
                yield body[1:]
                break

def read(rows,k,wide=False):
    best=[0,0,0]; result=[]
    for j,c in enumerate(rows):
        run=0; row=''
        for i,(t,b) in enumerate(reference(len(c),k)):
            ch=ABC[(c[t]-b)%83]
            run=run+1 if ch==' ' or (ch.isalpha() if wide else ch.isupper()) else 0
            if run>best[0]: best=[run,j,i-run+1]
            row+=ch
        result.append(row)
    return best,result

def changes():
    d={}
    for k in MENU:
        bank=[(a,b) if k[0]=='F' else (a.split('/')[-1],b.split('/')[-1]) for a,b,_ in KEY]
        totals=[]
        for x,y in combinations(range(10),2):
            diff=0
            for n in SIZE:
                for j,u in ((x,y),(y,x)):
                    col=range(j,n,10)
                    h=len(col)
                    def table(v):
                        a,b=bank[j][0],bank[v][1]
                        if k[1]=='N': a,b=b,a
                        return [(col[(t-sum(a.encode()))%h],ord(b[t%len(b)])%83) for t in range(h)]
                    diff+=sum(a!=b for a,b in zip(table(j),table(u)))
            totals.append(diff)
        d[k]=dict(Counter(totals))
    return d

def main():
    start=time.monotonic()
    _,rows=inputs()
    s=json.loads((OUT/'screen.json').read_text())
    for k in MENU:
        assert read(rows,k)==(s['primary'][k],s['actual'][k])
        assert read(rows,k,True)[0]==s['wide'][k]
    p=controls(rows,'P')
    for arm,a in [('N',s['N']),('P',p)]:
        high=-1
        for i in range(1,200):
            sur=list(packet(i,arm,rows))
            for j,k in enumerate(MENU):
                score,txt=read(sur,k)
                assert a['scores'][i-1][j]==score[0]
                if score[0]>high:
                    high=score[0]
                    winner=[i,k,score,txt]
        assert winner==a['winner']
        print(arm,Counter(map(max,a['scores'])),sum(max(r)>=8 for r in a['scores']))
        print(winner[:3],winner[3][winner[2][1]][winner[2][2]:winner[2][2]+high])
    print(*p['winner'][3],sep='\n')
    print(changes())
    print([x+1 for x in sorted(range(10),key=lambda j:KEY[j][2])])
    print([sum(a.encode()) for a,b,_ in KEY])
    for k in MENU:
        n,i,t=s['primary'][k]
        print(k,s['actual'][k][i][t:t+n],sum(ch in ABC[:30] for row in s['actual'][k] for ch in row))
    result=dict(P=p,changes=changes(),seconds=time.monotonic()-start)
    print(result['seconds'])
    (OUT/'replay.json').write_text(json.dumps(result,ensure_ascii=False)+'\n')

if __name__=='__main__': main()
