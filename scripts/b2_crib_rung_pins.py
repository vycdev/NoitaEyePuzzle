from b2_crib_rung_common import *
import subprocess

def run():
 checkpoint('stage0_before');t=time.monotonic()
 paths=[S/'independent898.py',S/'search898.cpp',S/'checker898.py',D/'plan904.py',D/'filler904.py',D/'nulls904.py',D/'source759_904.cpp',D/'detect759_904.cpp',B/'BOOKS.json',B/'books902.py']
 pins=[]
 for p in paths:
  relative=str(p.relative_to(ROOT));committed=subprocess.check_output(['git','show','HEAD:'+relative]);assert p.read_bytes()==committed
  pins.append(dict(path=relative,sha256=sha(p),bytes=p.stat().st_size,unchanged=True))
 write(R/'START.json',dict(start_utc=START.isoformat(),awake_cap_seconds=12600,machine_cap_seconds=2700,max_workers=2,step=919,lane=2))
 write(R/'PINS.json',dict(files=pins,book_sets=SETS,raw_eye_access=False,other_clone_read_only=str(OTHER)))
 # Rebuild unchanged openings-only plan locally.
 m=types.ModuleType('common904');m.__dict__.update(globals());m.L=LENS;sys.modules['common904']=m
 load('plan919',D/'plan904.py').run()
 # Verify normalized public sources against902, no historical answer browsing.
 books=[]
 for r in BOOKS['rows']:
  if r['role'] not in ['H','P']:continue
  p=OTHER/f'results/small_key_gate_20261102/generated/text{r["book"]}.txt';assert sha(p)==r['normalized_sha256'];books.append(dict(book=r['book'],sha256=sha(p),path=str(p)))
 write(R/'PUBLIC_INPUTS.json',books)
 env=os.environ.copy();subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(S/'search898.cpp'),'-o',str(G/'base898.dylib')],check=True,env=env)
 lib=C.CDLL(str(G/'base898.dylib'));P=C.c_void_p
 for n,args in [('init898',[C.c_int]),('labels898',[P,P,P,P]),('search898',[P,P,P,P,C.c_int,P,C.c_double,P,P,P,P,P]),('limitsearch898',[C.c_double])]:getattr(lib,n).argtypes=args
 # Exact historical R0_0 packet; original seed/input regenerated from pinned book.
 rr=read(S/'R0.json')['rows'][0];A=rr['A'];seq=np.load(OTHER/'results/small_key_solver_20261102/generated/plantbook27.npy');rng=random.Random(rr['seed']);offset=rng.randrange(0,int(.2*len(seq))-1027);pt=split(seq[offset:offset+1027].tolist());k=ENC.key(rng,A);c=ENC.encode(pt,**k)
 assert k==rr['true_key'] and digest(pt)==rr['plaintext_hash'] and offset==rr['source']['offset']
 lib.init898(A);ca=arr(sum(c,[]));kn=arr(sum(pt,[]));ls=np.empty(720*6806*3,np.int32);stats=np.zeros(3,np.uint64);nl=lib.labels898(ptr(ca),ptr(kn),ptr(ls),ptr(stats));out=np.empty(8,np.int32);po=np.empty(1027,np.int32);score=C.c_double();st=np.zeros(4,np.uint64);mc=C.c_int();lib.limitsearch898(120.)
 n=lib.search898(ptr(ca),ptr(kn),ptr(arr([-1]*6)),ptr(ls),nl,None,-1e290,ptr(out),ptr(po),C.byref(score),ptr(st),C.byref(mc))
 assert n==1 and out.tolist()==k['w']+[k['mul'],k['off']] and split(po.tolist())==pt and st[0]==rr['tested_words'] and not st[3];assert CHECK.physical(pt,k)==c
 # Historical904 pilot0 exact regeneration and ciphertext/key/source digest match.
 f=filler();q=f.natural(27,SETS[27]['P'][0],904400000);key=ENC.key(random.Random(904400001),27);q=dict(kind='PLANT',key=key,ciphertext=ENC.encode(q['plaintext'],**key),**q)
 old=OTHER/'results/small_key_gate2_20261102/generated/pilot_sealed_answers/pilot_0_PLANT.json';assert q==read(old);expected=read(D/'PILOT_INPUT_COMMITMENT.json')['rows'][0]['answer_sha256'];assert sha(old)==expected
 write(R/'REPLAY.json',dict(passed=True,R0=dict(seed=rr['seed'],exact_key=True,exact_text=True,found=n,tested_words=int(st[0]),plaintext_sha256=digest(pt)),pilot904=dict(seed=904400000,answer_sha256=sha(old),exact_packet=True),historical_replay_only=True))
 charge('stage0_pins_build_replays',time.monotonic()-t);checkpoint('stage0_complete',passed=True)
if __name__=='__main__':run()
