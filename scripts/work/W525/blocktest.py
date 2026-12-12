from blocks import *
import statistics
def main():
    start=time.perf_counter()
    res={}
    exact=json.loads((OUT/'blockExact.json').read_text())
    tests=[]
    error=0
    with (TMP/'blocks.txt').open() as f:
        for lang in s.BOOK:
            centers=[F(x) for v in exact[lang]['expected'] for x in v]
            obs=sum(exact[lang]['obs'],[])
            for mode in ('block','T'):
                table=list(zip(*(list(map(int,next(f).split())) for _ in range(5000))))
                assert obs==[x[0] for x in table]
                mean=[statistics.mean(x[1:]) for x in table]
                if mode=='block':
                    for c,row,m in zip(centers,table,mean):
                        sd=statistics.stdev(row[1:])/math.sqrt(4999)
                        if sd:error=max(error,abs(m-float(c))/sd)
                        else:assert c==m
                    for rival in (1,2):
                        for i in range(6):
                            j=9*rival+i
                            mu=centers[i]-centers[j]
                            observed=abs(obs[i]-obs[j]-mu)
                            rank=sum(abs(a-b-mu)>=observed for a,b in zip(table[i],table[j]))
                            dev=abs((obs[i]-obs[j])*mu.denominator-mu.numerator)
                            assert rank==sum(abs((a-b)*mu.denominator-mu.numerator)>=dev
                                            for a,b in zip(table[i],table[j]))
                            tests.append(dict(key=lang+s.ARMS[rival]+str(i),rank=rank))
                avg=centers if mode=='block' else mean
                shifts=[[round(float(obs[j*9+i]-avg[j*9+i]),4) for i in range(9)] for j in range(3)]
                print(lang,mode,shifts)
                res[lang+mode]=dict(means=mean,shifts=shifts)
        assert f.read()==''
    high=0
    assert len(tests)==24
    for i,x in enumerate(sorted(tests,key=lambda x:x['rank'])):
        high=max(high,(24-i)*x['rank'])
        x['holm']=min(1,high/5000)
        if high<=250:print(x)
    print('max standard errors',error)
    assert error<6
    res.update(tests=tests,seconds=time.perf_counter()-start,maxSE=error)
    (OUT/'blocktest.json').write_text(json.dumps(res)+'\n')
if __name__=='__main__':main()
