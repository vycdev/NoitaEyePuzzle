from subsets import test,witness
from run import OUT,read,rng,ctypes,json,time,register_value
import sys

lib=ctypes.CDLL('generated/work_W593/columns.dylib')
ix=[0,3,1,8,2,6,7,5,4]
limit=1<<26
C=ctypes.c_int


def project(data,mask,tail):
    return [bytes(c for k,c in enumerate(data[i],1) if (mask>>(k%26))&1 and
                  (tail or k<26*((len(data[i])+1)//26))) for i in ix]


def fast(rows,alt):
    return lib.checkfilter(b''.join(rows),(C*9)(*map(len,rows)),alt)


def block(data,tail,alt,a,b):
    found=(C*4097)()
    total=lib.columns(b''.join(map(bytes,data)),tail,alt,a,b,found,4096)
    assert total>=0
    return total,[divmod(found[k],4) for k in range(1,found[0]+1)]


def validate(data,tail):
    R=rng('columns',tail)
    positives=broken=0
    for i in range(24):
        mask=R.randrange(1,limit)
        orig=project(data,mask,tail)
        v=witness(orig)[0]
        for alt in [0,1]:
            assert fast(orig,alt)==test(orig,alt)==v
            assert block(data,tail,alt,mask,mask+1)[1]==([(mask,v)] if v else [])
        s,r=R.randrange(1,83),R.randrange(83)
        rows=[t[:-1]+bytes([(r-2*register_value(t[:-1],s))%83]) for t in orig]
        assert all(register_value(t,s)==r for t in rows)
        # Feed the modified cells through the native index projection too.
        mod=[t[:] for t in data]
        for j,t in zip(ix,rows):
            k=max(k for k in range(1,len(data[j])+1) if (mask>>(k%26))&1 and
                  (tail or k<26*((len(data[j])+1)//26)))
            mod[j][k-1]=t[-1]
        assert project(mod,mask,tail)==rows
        for alt in [0,1]:
            assert fast(rows,alt)==3
            assert block(mod,tail,alt,mask,mask+1)[1]==[(mask,3)]
        positives+=1
        rows[-1]=rows[-1][:-1]+bytes([(rows[-1][-1]+1)%83])
        assert register_value(rows[-1],s)!=r
        v=witness(rows)[0]
        assert fast(rows,0)==fast(rows,1)==v
        broken+=not v
    return [positives,broken]


def main(tail,alt):
    data,_=read()
    start=time.perf_counter()
    out=dict(tail=tail,reverse=alt,controls=validate(data,tail),hits=[],passed=0)
    print(out,flush=True)
    step=1<<18
    for j in range(0,limit,step):
        passed,hits=block(data,tail,alt,max(1,j),j+step)
        out['passed']+=passed
        for mask,status in hits:
            v,w=witness(project(data,mask,tail))
            assert v==status
            out['hits'].append([mask,status,w])
        if j==0 or (j+step)%(1<<22)==0:
            print(j+step,out['passed'],len(out['hits']),round(time.perf_counter()-start,2),flush=True)
    out.update(total=limit-1,seconds=time.perf_counter()-start)
    (OUT/f'columns{tail}{alt}.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':main(*map(int,sys.argv[1:]))
