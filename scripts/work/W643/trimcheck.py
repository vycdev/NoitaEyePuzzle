from run import *

def compute(w,h,b,c,p):
    for x in w:
        h=p if h==0 else (x+b+(0 if h==p else c*pow(h,-1,p)))%p
    return h

def brute(s,p):
    cut=min(map(len,s))-1
    rows={(k,j):[k,j,cut,p]+[0]*18 for k in range(2) for j in range(2)}
    squares={x*x%p for x in range(1,p)}
    for l in range(cut+1):
        for r in range(cut-l+1):
            for b in range(p):
                for c in range(1,p):
                    row=rows[c in squares,int(l+r>0)]
                    for h in range(p+1):
                        y=[compute(w[l:len(w)-r],h,b,c,p) for w in s]
                        row[3+y.count(y[0])]+=1
                        for n in Counter(y).values():row[12+n]+=1
    return list(rows.values())

def check(s,p,f,g):
    assert f[-4:]==g and len(g)==4
    rows=[list(map(int,l.split())) for l in g]
    peaks={}
    for l in f[:-4]:
        _,left,right,b,c,h,y,n,anchor=l.split()
        left,right,b,c,h,y,n,anchor=map(int,(left,right,b,c,h,y,n,anchor))
        ends=[compute(w[left:len(w)-right],h,b,c,p) for w in s]
        assert ends.count(y)==n and (ends[0]==y)==anchor
        # reverse map sends -c/y to -c/h by diagonal symmetrization
        def dual(x):
            return p if not x else 0 if x==p else -c*pow(x,-1,p)%p
        for w,out in zip(s,ends):
            assert compute(w[left:len(w)-right][::-1],dual(out),b,c,p)==dual(h)
        key=(int(pow(c,(p-1)//2,p)==1),int(left+right>0))
        peaks[key]=max(peaks.get(key,0),n)
    for k,j,cut,prime,*t in rows:
        count=p*(p-1)//2*(p+1)*((cut+1)*(cut+2)//2-1 if j else 1)
        assert p==prime and sum(t[:9])==count
        assert sum(i*v for i,v in enumerate(t[9:],1))==9*count
        assert peaks[k,j]==max(i for i,v in enumerate(t[9:],1) if v)
    return rows

def main():
    t=time.monotonic()
    for i in range(12):
        r=rng('trim',i)
        s=[[r.randrange(5) for _ in range(3+j%3)] for j in range(9)]
        if i==0:s=[s[0]]*9
        args=[subprocess.check_output([TMP/(exe+'5')],input=common.wire(s),text=True).splitlines()
              for exe in ('trim','trimback')]
        assert check(s,5,*args)==brute(s,5)
    f,g=[(TMP/name).read_text().splitlines() for name in ('trims','undo')]
    rows=check(common.data(),83,f,g)
    orig=json.loads((OUT/'screen.json').read_text())['E'][0]['hist']
    assert [2*i for i in rows[2][4:13]]==orig
    receipt=dict(seconds=time.monotonic()-t,small=12,counts=rows,witnesses=f[:-4])
    print(rows,receipt['seconds'])
    (OUT/'trim.json').write_text(json.dumps(receipt,indent=2)+'\n')
if __name__=='__main__':main()
