"""Verify fast production generator, unchanged published vectors and equivalence."""
from m69c_989_common import *
def main():
 lib=C.CDLL(str(G/'sweep.dylib'));lib.rng986.argtypes=[C.c_int,C.c_uint32,C.c_int,C.c_void_p];rows=[]
 for k,seed,expected in [(0,1,1043618065),(1,1,399268537),(2,5489,4123659995)]:
  a=(C.c_uint32*10000)();lib.rng986(k,seed,10000,a);assert a[-1]==expected;rows.append(dict(generator=k,seed=seed,output10000=int(a[-1])))
 for k,seed,expected in [(4,12345,[1553932502,2204218161,4007176482,3938977656,3578100110]),(5,1,[41,18467,6334,26500,19169])]:
  a=(C.c_uint32*5)();lib.rng986(k,seed,5,a);assert list(a)==expected,(k,list(a),expected);rows.append(dict(generator=k,seed=seed,outputs=list(a)))
 for seed in [0,1,986180000,2**32-1]:
  a=(C.c_uint32*1000)();lib.rng986(3,seed,1000,a);r=random.Random(seed);assert list(a)==[r.getrandbits(32)for _ in range(1000)];rows.append(dict(generator=3,seed=seed,outputs_checked=1000))
 # Exact quotient proof: state difference2^31 propagates unchanged mod2^32
 # because214013 is odd, and output removes bit31. Child seeds also identical.
 for seed in [0,1,986180000,2**31-1]:
  a=(C.c_uint32*1000)();b=(C.c_uint32*1000)();lib.rng986(5,seed,1000,a);lib.rng986(5,seed+2**31,1000,b);assert list(a)==list(b)
 write(R/'FAST_GENERATOR_VECTORS.json',dict(label='PASS',rows=rows,sweep_binary_sha256=sha(G/'sweep.dylib'),msvc_quotient=dict(domain=[0,2**31],covers_all32bit_initializations=True,proof='If xprime=x+2^31mod2^32, multiplication by odd214013 preserves this difference and adding2531011 cancels. Output(x)=bits16..30 discards bit31. Inductively all draws, shuffled decks, child seeds and actions agree for every message. Each representative has one omitted seed equivalent for all possible plaintexts, not merely this packet.'),code_sha256=sha(ROOT/'scripts/m69_986_rng_fast.cpp')))
 print('FAST_GENERATOR_VECTORS PASS')
if __name__=='__main__':stage('fast_generator_vectors',main)
