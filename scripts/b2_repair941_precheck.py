from b2_repair941_common import *
import ctypes as C
t=time.monotonic();stage('0_START');rows={}
for receipt in ['PINS.json','PIN_SUPPLEMENT.json']:
 x=read(OLD/receipt)
 for row in x.get('files',[]):
  n=row['path'];h=row.get('sha256')
  if h:assert sha(ROOT/n)==h,n;rows[n]=h
for freeze in [ROOT/D918/'GATE_FREEZE.json',ROOT/'results/b2_eye_job_20261102/BUILD_FREEZE.json']:
 x=read(freeze)
 for n,h in x['files'].items():assert sha(ROOT/n)==h,n;rows[n]=h
for n in ['FIX_PLAN.md','BOUNDARY_REPLAY.json','REPLAY_WITNESS.json','RED_TEAM.md','PACKETS.json','REQUEST_GUARD.json','ORIGINAL_BINARY_REPLAY.json']:
 rows[str((OLD/n).relative_to(ROOT))]=sha(OLD/n)
binary=ROOT/D918/'generated/search918.dylib';expected=read(OLD/'ORIGINAL_BINARY_REPLAY.json')['binary_sha256']
assert sha(binary)==sha(JOB/D918/'generated/search918.dylib')==expected
e=provision();n=e.Native();n.init(27);old=n.lib;copy=G/'original918.dylib';shutil.copyfile(binary,copy);n.lib=C.CDLL(str(copy));n.current=None
for name in ['init898','labels898','search898','eval898','limitsearch898','wordmodel904','wordstats904']:getattr(n.lib,name).argtypes=getattr(old,name).argtypes
x=read(OG/'boundary_witness.json');z=n.evaluate(x['ciphertext'],x['key']);assert e.accepts_v3(e.features_v3(x['plaintext'],27),e.RULE,27) and not z['legal'] and z['matched']==1027
write(R/'PINS.json',dict(files=rows,original_binary_sha256=expected,original_binary_replay=dict(accepted=0,matched=z['matched'],score=z['score']),v3_sha256=sha(ROOT/D917/'READABILITY_V3.md'),start_utc=START.isoformat()))
m=e.models(27);M=float(abs(m['lp']).max());costs=[math.log((m['total']+.1*(m['V']+1))/(v+.1)) for v in m['counts'].values()];W=max(max(costs),m['unknown_cost']+2*136)
assert e.np.isfinite(m['lp']).all() and float(m['lp'].max())<=0 and min(costs)>=0 and M<1024 and W<4096
u=2**-53;gamma=lambda n:n*u/(1-n*u)
write(R/'BOUND_CONSTANTS.json',dict(unit_roundoff=u,score_terms=1000,actual_max_abs_lp=M,score_term_envelope=1024,score_error_bound=2*gamma(2048)*1000*1024,score_margin=1e-5,word_terms_max=1027,actual_max_word_increment=W,word_term_envelope=4096,word_error_bound=4*gamma(4096)*1027*4096,word_margin=1e-3))
charge('0_pins_original_replay_build',time.monotonic()-t);stage('0_CHECKPOINT',original_accepted=0,pins=len(rows))
