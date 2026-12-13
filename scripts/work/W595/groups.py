from stocks import *
from pack import attempt
from random import Random

def make(groups,alt=False):
    b=bodies if alt else physical_bodies()
    raw=''.join(' '.join(map(str,[len(w),*w]))+'\n' for w in [*b,groups])
    cmd=[BULK/'group']+(['alt'] if alt else [])
    return np.frombuffer(subprocess.check_output(cmd,input=raw.encode()),dtype='<u8')

def rec(groups):
    t=time.monotonic()
    codes=make(groups)
    r=attempt(codes,0)
    if r['status']=='YES':
        r['prefixes']=replay(r['cover'],groups)
    r.update(groups=groups,columns=len(codes),digest=hashlib.sha256(codes).hexdigest(),
             seconds=time.monotonic()-t)
    print(groups,r['status'],len(codes),r['seconds'],flush=True)
    return r

def pairs_main():
    out=[]
    for size,groups,count in load('stock_pairs')['records']:
        if size>27:break
        d=rec(groups)
        out.append(d)
        save('group_two',out)
        if d['status']=='YES':break

if __name__=='__main__':pairs_main()
