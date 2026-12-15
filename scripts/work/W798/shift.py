"""Follow-up 7, three single changes of letter alignment."""
import time
import sys
import ctypes as C
from common import TMP,books,menu,rng,remap,messages,packets,ptr,integer,save,Cap
from free import vec
from practice import draw,encoder

lib=C.CDLL(str(TMP/'shift.dylib'))
lib.shift_test.argtypes=[ptr,ptr,ptr,C.POINTER(integer),integer,integer,C.c_void_p,integer,C.c_double]
lib.shift_test.restype=integer

def check(m,w,text,ii,e,cap=40,all_locations=False):
    v=C.create_string_buffer(7*len(ii))
    if lib.shift_test(m.pack((b'',b'')),w,text,ii,len(ii),e,v,all_locations,cap)<len(ii):
        raise Cap('CPU')
    return v.raw

def controls():
    rand=rng('changes-of-clock')
    n=0
    for a,(book,starts,_) in books().items():
        for number,m in enumerate(menu(a).values()):
            i=rand.choice(starts)
            x=book[i:i+64]
            emit=encoder(m,*draw(m,rand))
            for k in [0,1,rand.randrange(2,61),62,63]:
                for q in range(3):
                    if q==0: y=x[:k]+bytes([rand.randrange(a)])+x[k:63]
                    elif q==1: y=x[:k]+x[k+1:]+b'\0'
                    elif k==63: continue
                    else: y=x[:k]+x[k:k+2][::-1]+x[k+2:]
                    w=emit(y)
                    assert len(w)==64
                    # Verify every proposed location and both traversals,
                    # including failure depths and multiplicities.
                    vals={check(m,w,x,vec([0]),e,all_locations=all_locs)
                          for e in [0,1] for all_locs in [True,False]}
                    assert len(vals)==1 and vals.pop()[q]>=1
                    n+=1
    return n

def run(full,limits):
    info=dict(completed=False,cpu=[0.,0.],packets={})
    if not full:
        info['tests']=controls()
        print('controls',info['tests'],flush=True)
    rows,_=messages()
    for tag,rr,head in packets(rows):
        if (tag=='full')!=full:continue
        cells=[]
        for a,(book,starts,_) in books().items():
            off=vec(starts if full else starts[:1000])
            for name,m0 in menu(a).items():
                m=remap(m0,head)
                for f in (1,3):
                    w=rr[0][f:f+64]
                    for e in [0,1]:
                        tic=time.process_time()
                        z=check(m,w,book,off,e,limits[e]-info['cpu'][e])
                        info['cpu'][e]+=time.process_time()-tic
                        if e: assert z==prior
                        else: prior=z
                    counts=[sum(z[k::7]) for k in [0,1,2]]
                    depth=[max(z[k::7]) for k in [3,4,5,6]]
                    cells.append([a,name,f,len(off),*counts,*depth])
            if full: print(a,info['cpu'],flush=True)
        data=dict(hits=[sum(r[k] for r in cells) for k in [4,5,6]],
                  depths=[max(r[k] for r in cells) for k in [7,8,9,10]])
        print(tag,data,info['cpu'],flush=True)
        if full:data['cells']=cells
        info['packets'][tag]=data
    info['completed']=True
    save('shift_'+('full' if full else 'pilot')+'.json',info)

if __name__=='__main__': run(sys.argv[1]=='full',list(map(float,sys.argv[2:4])))
