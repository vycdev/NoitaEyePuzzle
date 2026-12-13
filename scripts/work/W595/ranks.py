from common import *
import numpy as np
def independent(tickets=2):
    start=time.monotonic()
    b=csv_bodies()
    inp=[[5,tickets]]+[[len(w),*w] for w in b]
    path=BULK/f'ranks{tickets}'
    with path.open('wb') as f:
        subprocess.run([BULK/'ranks'],input=''.join(' '.join(map(str,row))+'\n' for row in inp).encode(),stdout=f,check=True)
    data=np.fromfile(path,dtype='<u8')
    codes=data%2**54
    reset=data>>54
    if tickets==2:
        for f,items in [(0,codes[reset==0]),(1,codes)]:
            assert np.array_equal(items,np.fromfile(BULK/f'arm{f}',dtype='<u8'))
            assert hashlib.sha256(items).hexdigest()==read_json(OUT/f'arm{f}.json')['sha']
    else:
        assert np.array_equal(codes,np.asarray(menu(physical_bodies(),True,tickets=1)))
    return dict(rows=len(data),seconds=time.monotonic()-start,sha=hashlib.sha256(data).hexdigest(),
                histogram=np.bincount(reset.astype(int),minlength=512).tolist())
def table():
    data=np.fromfile(BULK/'ranks2',dtype='<u8')
    reset=(data>>54).astype(np.int16)
    data%=2**54
    rows=np.empty((len(data),5),dtype=np.uint8)
    for i in range(5):
        rows[:,i]=(data%128)
        data>>=7
    return rows,reset
if __name__=='__main__':
    d=[independent(t) for t in (1,2)]
    print([(a['rows'],a['seconds']) for a in d])
    save('ranks',d)
