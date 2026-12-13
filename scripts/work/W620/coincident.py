from rank import *

def masks(k):
    return rng('together',k).sample([s for s in range(1<<15) if bin(s).count('1')==8],12)


def check_mapping():
    for i in range(4096):
        order=list(range(15))
        rng('intersection',i).shuffle(order)
        a=sorted(range(15),key=lambda j:S[order[j]])
        b=sorted(range(15),key=lambda j:L[order[j]])
        assert [S[order[j]] for j in a]==[39,59,89,94,104,108,108,110,114,120,144,177,181,184,184]
        assert [L[order[j]] for j in a]==[5,7,9,9,10,10,10,10,11,9,11,15,15,16,16]
        assert b==a[:2]+sorted(a[2:4]+[a[9]])+sorted(a[4:8])+sorted([a[8],a[10]])+sorted(a[11:13])+a[13:]


if __name__=='__main__':
    start=time.monotonic()
    check_mapping()
    result={}
    rank=json.loads((OUT/'rank.json').read_text())
    for k in (11,12):
        args=[k]+[x for w in labels() for x in [len(w),*w]]+masks(k)
        raw=subprocess.check_output([BULK/'coincident'],input=' '.join(map(str,args)),text=True,timeout=1200)
        vals=list(map(int,raw.split()))
        assert vals[1]==288*rank['len'+str(k)][2] and vals[2]==rank['sum'+str(k)][2]
        print(k,vals,time.monotonic()-start)
        result[str(k)]=vals
    result['seconds']=time.monotonic()-start
    (OUT/'coincident.json').write_text(json.dumps(result)+'\n')
