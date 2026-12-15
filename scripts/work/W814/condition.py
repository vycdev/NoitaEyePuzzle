"""Comparison only, under exactly the original no-safety decision rule."""
from setup814 import TMP,load,save,eyes,packets
from literal814 import pack
from collections import Counter
import ctypes as ct
from time import process_time as cpu

if __name__=='__main__':
    lib=ct.CDLL(str(TMP/'condition.dylib'))
    lib.condition.restype=ct.c_int
    lib.condition.argtypes=[ct.c_char_p]*4+[ct.c_int,ct.POINTER(ct.c_int)]
    weak=[(name,m,f) for name,z in load('reach')['packets'].items()
          for m,f,number,bound in z['by_base'] if number]
    assert weak==[('label2',3,1)]
    start=cpu()
    raw,_=eyes()
    _,models,obs=next(p for p in packets(raw) if p[0]=='label2')
    counts=(ct.c_int*(6*512))()
    k,key=divmod(lib.condition(*models[3],pack(obs),1,counts),10000)
    out=dict(depth=k,formula=divmod(key,83),
             bounds=[Counter(counts[i*512:i*512+512]) for i in range(min(k,6))],
             cpu=cpu()-start)
    print(out)
    save('condition',out)
