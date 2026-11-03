from m66_968_common import *
import m66_968_search as S
import ctypes as C
LIB=None
def recount(m,ct,dom=DOM,seconds=45.):
 global LIB
 if LIB is None:
  LIB=C.CDLL(str(G/'recount.dylib'));LIB.recount968.argtypes=[C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_double,C.c_void_p,C.c_void_p]
 t=time.monotonic();out=S.arr([0]*70000);stats=S.arr([0]*4,C.c_uint64);n=LIB.recount968(S.arr(flatten(ct)),S.table(m),S.arr(dom),10000,seconds,out,stats);elapsed=time.monotonic()-t;charge('independent_forward_recount_'+m,elapsed)
 keys=sorted([list(out[7*i:7*i+7])for i in range(min(n,10000))]);complete=not stats[3]
 if complete:assert stats[1]==math.prod(dom)
 return dict(keys=keys,nodes=int(stats[0]),covered=int(stats[1]),domain=math.prod(dom),legal=n,status='EXHAUSTIVE'if complete else'UNKNOWN',seconds=elapsed)

def run():
 clock('stage2_independent_before');t=time.monotonic();subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib','scripts/m66_968_recount_engine.cpp','-o',str(G/'recount.dylib')],check=True);charge('independent_build',time.monotonic()-t)
 small=[]
 for m in __import__('m66_968_models').IDS:
  c=read(G/'inputs'/f'SCREEN_{m}.json')['ciphertext'];a=S.census(m,c,dom=[3]*7,brute=True);b=recount(m,c,dom=[3]*7);assert a['keys']==b['keys'];small.append(dict(machine=m,keys_equal=True,domain=3**7))
 rows=[]
 for seal in read(R/'PILOT_OUTPUT_SEAL.json')['rows']:
  name=seal['name'];inp=read(G/'inputs'/f'{name}.json');out=read(G/'outputs'/f'{name}.json');assert sha(G/'outputs'/f'{name}.json')==seal['sha256'];b=recount(inp['machine'],inp['ciphertext']);assert b['status']=='EXHAUSTIVE'and out['status']=='EXHAUSTIVE'and b['keys']==[c['key']for c in out['candidates']]and b['legal']==out['legal'],('INDEPENDENT_CENSUS',name)
  write(G/'outputs'/f'{name}_RECOUNT.json',b);rows.append(dict(name=name,independent_sha256=sha(G/'outputs'/f'{name}_RECOUNT.json'),key_set_sha256=digest(b['keys']),legal=b['legal'],domain=b['domain'],covered=b['covered'],seconds=b['seconds']));write(R/'INDEPENDENT_PILOT_RECOUNT.json',dict(rows=rows,reduced_controls=small,algorithm='Name shifts enumerated first, lazy keyword thereafter; reverse body order; complete forward-deck pulls, no output-site recurrence cache.'))
  clock('independent_pilot_checkpoint',name=name,legal=b['legal'],seconds=b['seconds'])
 clock('stage2_independent_checkpoint',cases=len(rows))
if __name__=='__main__':stage('stage2_independent',run)
