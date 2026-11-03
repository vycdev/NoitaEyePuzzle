from m67_974_common import *
import m67_974_models as M
import m67_974_search as S
LIB=None
def recount(m,ct,wl=None,n=83,A=27,W=27,seconds=240):
 global LIB
 if LIB is None:
  LIB=C.CDLL(str(G/'recount.dylib'));LIB.recount974.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_double,C.c_void_p,C.c_void_p]
 wl=M.words()if wl is None else wl;d=S.data(m,wl,n,A,W);out=S.arr([0]*(20000*5));stats=S.arr([0]*4,C.c_uint64);t=time.monotonic();num=LIB.recount974(S.arr(flatten(ct)),S.arr(list(map(len,ct))),len(ct),n,A,W,len(wl),d['decks'],d['motion'],20000,seconds,out,stats);elapsed=time.monotonic()-t;charge('independent_recount_'+m,elapsed)
 if not stats[3]:assert stats[1]==len(wl)*W**4
 return dict(keys=sorted([list(out[5*i:5*i+5])for i in range(min(num,20000))]),legal=num,nodes=int(stats[0]),covered=int(stats[1]),domain=len(wl)*W**4,status='UNKNOWN'if stats[3]else'EXHAUSTIVE',seconds=elapsed)
def buildcheck():
 clock('recount_build_before');t=time.monotonic();subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib','scripts/m67_974_recount.cpp','-o',str(G/'recount.dylib')],check=True);charge('recount_build',time.monotonic()-t);wl=['alpha','alpine','beta','betas','delta','deltas','gamma','gamut','kirja','kirjoitus','sana','sanasto'];rows=[]
 for j,m in enumerate(M.IDS):
  rng=random.Random(974150000+j);k=M.drawkey(974160000+j,len(wl),3);ct=M.encode(m,k,[[rng.randrange(3)for _ in range(z)]for z in [17,19,21]],wl,11,3)
  for kind,c in [('PLANT',ct),('WRONG',[r[::-1]for r in ct])]:
   o=recount(m,c,wl,11,3,3);b=S.census(m,c,wl,11,3,3,brute=True);assert o['keys']==b['keys']and o['status']=='EXHAUSTIVE';rows.append(dict(machine=m,kind=kind,keys=o['legal'],exact_set_agreement=True))
 write(R/'RECOUNT_CONTROL.json',dict(rows=rows,source_sha256=sha(ROOT/'scripts/m67_974_recount.cpp'),binary_sha256=sha(G/'recount.dylib'),all_agree=True));clock('recount_build_checkpoint')
def run():
 clock('stage6_before');rows=[]
 # Only own generated outputs; explicit immediate directory, never historical.
 for p in sorted((G/'outputs').glob('*.json')):
  o=read(p);inp=read(G/'inputs'/p.name);z=recount(inp['machine'],inp['ciphertext']);assert z['status']=='EXHAUSTIVE'and z['keys']==o['keys'],('RECOUNT_DISAGREEMENT',p.name)
  assert o['covered_keys']==z['domain']and len(o['candidates'])==o['legal']
  rows.append(dict(name=p.stem,machine=inp['machine'],legal=o['legal'],domain=z['domain'],covered=z['covered'],exact_key_set=True,seconds=z['seconds']));write(R/'CENSUS_RECOUNT.json',dict(rows=rows,all_agree=True));clock('recount_cell_checkpoint',name=p.stem,seconds=z['seconds'])
 clock('stage6_census_checkpoint',censuses=len(rows))
if __name__=='__main__':stage('recount_'+sys.argv[1],globals()[sys.argv[1]])
