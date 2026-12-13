from common import *
from time import perf_counter
def run():
    start=perf_counter()
    _,eye,_=eyes()
    ref=json.loads((OUT/'skip2.json').read_text())['data']
    lib=c.CDLL(str(TMP/'skipcheck.dylib'))
    lib.verify.restype=c.c_longlong
    results=[]
    for h,lang in enumerate(BOOKS):
        b=Book(verse(lang))
        for mode in range(2):
            for p,z in enumerate(eye):
                cell=ref[2*h+mode][p]
                d=cell['scan'][-1][0]
                hit=-1
                if 'window' in cell:
                    r,u,m=cell['window']
                    hit=([0]+b.ends)[r-1]+u
                cnt=c.c_longlong()
                nodes=lib.verify(len(z),z[::-1],len(b.ends),ints(b.ends),ints(b.lengths),ints(b.keys[mode]),d,hit,c.byref(cnt))
                assert nodes>=0 and cnt.value==sum(n if i<0 else i+1 for _,n,i,*_ in cell['scan'])
                results.append([cnt.value,nodes])
                print(lang,mode,p,nodes,perf_counter()-start,flush=True)
    save('skipcheck.json',dict(data=results,seconds=perf_counter()-start))
if __name__=='__main__':run()
