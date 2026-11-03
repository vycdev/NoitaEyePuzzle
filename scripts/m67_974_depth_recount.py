from m67_974_common import *
import m67_974_models as M
import m67_974_search as S
LIB=None
def batch(m,bodies,wl=None,n=83,A=27,W=27,seconds=120):
 global LIB
 if LIB is None:
  LIB=C.CDLL(str(G/'recount.dylib'));LIB.depthrecount974.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_double,C.c_void_p,C.c_void_p]
 wl=M.words()if wl is None else wl;d=S.data(m,wl,n,A,W);out=S.arr([0]*len(bodies));stats=S.arr([0]*3,C.c_uint64);t=time.monotonic();LIB.depthrecount974(S.arr(flatten(bodies)),len(bodies),len(bodies[0]),n,A,W,len(wl),d['decks'],d['motion'],seconds,out,stats);elapsed=time.monotonic()-t;charge('independent_depth_'+m,elapsed)
 if not stats[2]:assert stats[1]==len(wl)*W**4
 return dict(depths=list(out),nodes=int(stats[0]),covered=int(stats[1]),domain=len(wl)*W**4,status='UNKNOWN'if stats[2]else'EXHAUSTIVE',seconds=elapsed)
def check():
 wl=['alpha','alpine','beta','betas','delta','deltas','gamma','gamut','kirja','kirjoitus','sana','sanasto'];rows=[]
 from m67_974_depth import batch as prod
 for j,m in enumerate(M.IDS):
  rng=random.Random(974170000+j);p=[[rng.randrange(3)for _ in range(19)]for i in range(3)];k=M.drawkey(974180000+j,len(wl),3);ct=M.encode(m,k,p,wl,11,3);bodies=[ct[0],ct[0][:5]+ct[1][5:],ct[0][:5]+ct[2][5:]]*7;o=batch(m,bodies,wl,11,3,3);z=prod(m,bodies,wl=wl,n=11,A=3,W=3);assert o['depths']==z['depths']and o['status']==z['status']=='EXHAUSTIVE';rows.append(dict(machine=m,packets=21,depths=o['depths'],agree=True))
 write(R/'DEPTH_RECOUNT_CONTROL.json',dict(rows=rows,all_agree=True,binary_sha256=sha(G/'recount.dylib'),source_sha256=sha(ROOT/'scripts/m67_974_recount.cpp')))
def run():
 rows=[]
 for phase in ['PILOT','EYE']:
  source=R/('PILOT_DEPTH.json'if phase=='PILOT'else'DEPTH.json')
  if not source.exists():continue
  for row in read(source)['rows']:
   m=row['machine'];bodies=[]
   if phase=='PILOT':packets=[read(G/'inputs'/f'PILOT_{m}_{i}_NULL.json')['ciphertext']for i in range(2)]
   else:packets=[read(G/'inputs'/'EYE_PARENT.json')['ciphertext']]+[read(G/'inputs'/f'EYE_{m}_REPORT{i}.json')['ciphertext']for i in range(20)]
   for b in range(9):
    z=batch(m,[p[b]for p in packets]);expected=row['batches'][b];assert z['status']=='EXHAUSTIVE'and z['depths']==expected['depths']and expected['status']=='EXHAUSTIVE',('DEPTH_RECOUNT_MISMATCH',phase,m,b,z,expected);rows.append(dict(phase=phase,machine=m,body=b,depths=z['depths'],domain=z['domain'],covered=z['covered'],seconds=z['seconds'],agree=True));write(R/'DEPTH_RECOUNT.json',dict(rows=rows,all_agree=True));clock('depth_recount_checkpoint',phase=phase,machine=m,body=b,seconds=z['seconds'])
if __name__=='__main__':stage('depth_recount_'+sys.argv[1],globals()[sys.argv[1]])
