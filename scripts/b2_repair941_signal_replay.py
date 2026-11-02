"""Fresh full replay of the development packet touched by an ignored Ctrl-C."""
from b2_repair941_native import *
t=time.monotonic();stage('2_POST_SIGNAL_REPLAY_START');e=provision()
row=next(r for r in read(OLD/'PACKETS.json')['rows'] if r['case']=='PLANT_3');inp=read(OG/row['path']);cipher=inp['ciphertext'];fixed=inp['supplied']+[-1]*4
lib=C.CDLL(str(G/'independent941.dylib'));lib.enumerate937.argtypes=[P]*5
ik={};it={};errors=[]
def add(w,m,o,p):
 try:
  key=tuple(C.cast(w,C.POINTER(C.c_int))[:6])+(int(m),int(o));raw=C.string_at(p,1027*4);hh=hashlib.sha256(raw).hexdigest();assert key not in ik;ik[key]=hh;it[hh]=raw
 except BaseException as err:errors.append(repr(err))
cb=C.CFUNCTYPE(None,P,C.c_int,C.c_int,P)(add);c=arr(e,sum(cipher,[]));f=arr(e,fixed);stats=e.np.zeros(6,e.np.uint64);ls=e.np.empty(720*6806*3,e.np.int32)
assert lib.enumerate937(ptr(c),ptr(f),cb,ptr(stats),ptr(ls))==0 and not errors
labels=ls[:3*int(stats[1])].reshape(-1,3);features={hh:e.features_v3(packet(C.cast(C.c_char_p(raw),C.POINTER(C.c_int))[:1027]),27) for hh,raw in it.items()};want={key:hh for key,hh in ik.items() if e.accepts_v3(features[hh],e.RULE,27)}
receipt=[];sound=read(R/'SOUNDNESS.json')
for mode in ['R_OFF','R_MARGIN']:
 r=Repair(e,mode);actual,texts,rc=r.search(cipher,fixed,labels=labels);assert actual==want and texts=={hh:it[hh] for hh in set(want.values())}
 rr=dict(case='PLANT_3',repair=mode,oracle_accepted=len(want),accepted=len(actual),exact_set_equal=True,post_signal_full_replay=True,**rc)
 sound['rows']=[rr if x['case']=='PLANT_3' and x['repair']==mode else x for x in sound['rows']];receipt.append(rr)
write(R/'SOUNDNESS.json',sound)
recount=read(R/'RECOUNT.json');rr=dict(case='PLANT_3',legal_keys=len(ik),accepted=len(want),physical_reencryptions=int(stats[5]),legal_key_text_digest=digest([list(k)+[hh] for k,hh in sorted(ik.items())]),seconds=time.monotonic()-t,post_signal_replay=True);recount['rows']=[rr if x['case']=='PLANT_3' else x for x in recount['rows']];write(R/'RECOUNT.json',recount)
write(R/'POST_SIGNAL_REPLAY.json',dict(label='PASS',reason='Development Ctrl-C was ignored at entry to a ctypes callback during PLANT_3 stress replay; all64 final boundary replays already reran uninterrupted. Re-run its independent census and both actual complete searches too.',rows=receipt,independent=rr))
charge('2_post_signal_independent_and_both_full_searches',time.monotonic()-t)
assert sum(json.loads(x)['seconds'] for x in (R/'MACHINE.jsonl').read_text().splitlines() if json.loads(x)['stage'].startswith('2_'))<=1500
stage('2_POST_SIGNAL_REPLAY_CHECKPOINT',label='PASS')
