from nonlinear import plant
import time
from marker import A, LENGTHS, MENU, TMP, books, data, save
import subprocess


def run(packet,d,k,width=59,known=False):
    request = [len(packet),k,width,d]
    for i,p in enumerate(packet):
        request.extend([len(p),i%4 if known else -1,*p])
    line = subprocess.check_output([str(TMP/'phase')],input=' '.join(map(str,request))+'\n',text=True)
    return list(map(int,line.split()))


def main():
    start = time.perf_counter()
    orders = [d for _,_,d in MENU[:24] if d.startswith('1')]
    assert len({d[j:]+d[:j] for d in orders for j in range(4)})==24
    for lang,texts in books():
        for d in orders:
            synthetic = [plant([A.index(c) for c in s[:n-1]],d[i%4:]+d[:i%4],2)
                         for i,(s,n) in enumerate(zip(texts,LENGTHS))]
            for k in (0,23):
                assert run(synthetic[:5],d,k,known=True)[0]>=1
                run(synthetic[:5],d,k,30)
    actual = data()[2]
    rows = []
    for k in (0,23):
        for d in orders:
            result = run(actual,d,k)
            rows.append([k,d,*result])
            print(k,d,result[0],time.perf_counter()-start,flush=True)
    save('phases.json',rows)


if __name__=='__main__':
    main()
