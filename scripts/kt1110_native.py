from kt1110_independent import *
import ctypes
import numpy as np
def build():
    for extra,name in [(['-dynamiclib'],'native.dylib'),([],'native')]:
        subprocess.run(['clang++','-O3','-std=c++17',*extra,str(ROOT/'scripts/kt1110_native.cpp'),'-o',str(G/name)],check=True)
    subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/df1107_native.cpp'),'-o',str(G/'reference1107.dylib')],check=True)
    subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts/rt1065_native.cpp'),'-o',str(G/'independent.dylib')],check=True)
class Native:
    def __init__(self):
        self.fn=ctypes.CDLL(str(G/'native.dylib')).kt1110_check
        self.fn.argtypes=[ctypes.c_void_p,ctypes.c_void_p,*([ctypes.c_int]*5),ctypes.c_void_p,*([ctypes.c_int]*3),ctypes.c_void_p]
        self.ref=ctypes.CDLL(str(G/'reference1107.dylib')).df1107_check
        self.ref.argtypes=[ctypes.c_void_p,ctypes.c_void_p,*([ctypes.c_int]*6),ctypes.c_void_p]
    def check(self,M,packet,tier=2):
        flat=np.asarray(sum(packet,[]),dtype=np.int32);lens=np.asarray(list(map(len,packet)),dtype=np.int32);edges=np.asarray(M['edges'],dtype=np.int32);out=np.zeros(10,dtype=np.int32)
        before=time.perf_counter();self.fn(flat.ctypes.data,lens.ctypes.data,len(packet),M['n'],M['A'],M['m'],M['s'],edges.ctypes.data,len(M['edges']),int(M['arm']=='P'),tier,out.ctypes.data)
        return dict(zip(['tier','g','b1','t1','b2','t2','n1','n2','rounds','naming_sum'],map(int,out)),seconds=time.perf_counter()-before)
    def reference(self,M,packet,tier=2):
        assert M['n']==83 and M['edges'][0][0]==0
        flat=np.asarray(sum(packet,[]),dtype=np.int32);lens=np.asarray(list(map(len,packet)),dtype=np.int32);out=np.zeros(10,dtype=np.int32)
        self.ref(flat.ctypes.data,lens.ctypes.data,len(packet),M['m'],M['s'],M['edges'][0][1],int(M['arm']=='U'),tier,out.ctypes.data)
        return int(out[0])
def packet_text(packet):return str(len(packet))+'\n'+'\n'.join(str(len(row))+' '+' '.join(map(str,row)) for row in packet)+'\n'
def member_line(idx,M):return f"{idx} {M['m']} {M['s']} {len(M['edges'])} {int(M['arm']=='P')} "+' '.join(str(v) for e in M['edges'] for v in e)+'\n'
