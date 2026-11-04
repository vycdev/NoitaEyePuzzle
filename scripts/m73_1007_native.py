"""Input-only whole-key consumer and counters; no source/answer imports."""
from m73_1007_common import *
DOMAIN=27**3*82*83**2
class Native:
    def __init__(self):
        self.lib=C.CDLL(str(G/'engine.dylib'))
        self.lib.codec1007.argtypes=[C.c_int,C.c_uint64,C.c_void_p,C.c_void_p,C.c_int]
        self.lib.brute1007.argtypes=[C.c_int,C.c_uint64,C.c_uint64,C.c_void_p,C.c_void_p,C.c_int];self.lib.brute1007.restype=C.c_uint64
        self.lib.census1007.argtypes=[C.c_int]*7+[C.c_void_p]*4+[C.c_int,C.c_void_p,C.c_double]
        self.lib.census1007.restype=C.c_int
        import struct
        scores=struct.unpack('<19683i',(G/'language.bin').read_bytes());self.lm=(C.c_int32*19683)(*scores)
    def codec(self,j,key,inp,decode=False):
        a=(C.c_int*1027)(*flatten(inp));o=(C.c_int*1027)();depth=self.lib.codec1007(j,key,a,o,decode)
        return split(list(o))if depth==1027 else None
    def brute(self,j,ct,lo,hi):
        a=(C.c_int*1027)(*flatten(ct));hits=(C.c_uint64*(hi-lo))();n=self.lib.brute1007(j,lo,hi,a,hits,hi-lo)
        return list(hits[:n])
    def run(self,name,j,ct,seconds=1200,domain=(0,19683,1,83,0,83),keep=8):
        op=G/'outputs'/f'{name}.json';assert not op.exists(),'NO_CALL_RETRY'
        assert elapsed()+seconds+120<14400 and elapsed()+seconds+120<18000
        a=(C.c_int*1027)(*flatten(ct));keys=(C.c_uint64*keep)();scores=(C.c_int64*keep)();stats=(C.c_uint64*10)();stats[8]=0x100710071007;stats[9]=0x700170017001
        clock('census_before',name=name,proposal=j,cap_seconds=seconds)
        t=time.monotonic();n=self.lib.census1007(j,*domain,a,self.lm,keys,scores,keep,stats,seconds);wall=time.monotonic()-t
        assert stats[8]==0x100710071007 and stats[9]==0x700170017001,'NATIVE_GUARD'
        nominal=(domain[1]-domain[0])*(domain[3]-domain[2])*(domain[5]-domain[4])*83
        result=dict(name=name,proposal=j,input_sha256=digest(ct),domain=list(domain),nominal_keys=nominal,nominal_accounted=int(stats[0]),legal_keys=int(stats[1]),blocks_completed=int(stats[2]),rejected_blocks=int(stats[3]),continuations=int(stats[4]),capped=bool(stats[5]),native_microseconds=int(stats[6]),seconds=wall,complete=not stats[5]and stats[0]==nominal,cap_seconds=seconds,top=[dict(key=int(keys[i]),score=int(scores[i]),plaintext=self.codec(j,int(keys[i]),ct,True))for i in range(n)])
        assert all(x['plaintext'] is not None for x in result['top'])
        write(op,result);append(R/'CALLS1007.jsonl',{k:v for k,v in result.items()if k!='top'}|dict(output_sha256=sha(op),returned_witnesses=len(result['top'])))
        clock('census_checkpoint',name=name,complete=result['complete'],legal_keys=result['legal_keys'],seconds=wall)
        return result
