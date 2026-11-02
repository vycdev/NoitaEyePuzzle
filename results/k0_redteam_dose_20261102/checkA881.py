from common881 import *
import rebuild881 as K,observer881 as M
from inverse881 import decode
from conditional881 import Conditional
import subprocess

def normalize(k):
 return dict(k,F=k.get('F',k.get('regionF')),irreg=k.get('kind')=='IRREG',Q=k.get('dial',{}).get('law')=='K0Q')
def oldcodec(k,body):
 lib=C.CDLL(str(G/'oldcodec870.dylib'));fn=lib.encode870;fn.argtypes=[C.c_void_p,C.c_int]+[C.c_void_p]*4+[C.c_int]*5+[C.c_void_p]*2
 ints=lambda a:(C.c_int*len(a))(*a)
 out=(C.c_int*len(body))();ng=C.c_int();rc=fn(ints(body),len(body),ints(k['deck']),ints(k['read']),ints(sum(k['actions'],[])),ints(k['S']),len(k['read']),k['d'],int(k['kind']=='IRREG'),int(k['guard']),k['spare'],out,C.byref(ng));assert rc==0
 return list(out),ng.value
FAST=None
def fast_actions(k,t,irreg=False,fault=None):
 global FAST
 if FAST is None:FAST=C.CDLL(str(G/'encoder881.dylib'));FAST.sample881.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_uint32,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p]
 ints=lambda a:(C.c_int*len(a))(*a)
 wf,wn=K.supports(k['S'],k['read'],set(k['F']),k.get('Q',False));A=len(k['read']);aa=(C.c_int*(83*A))();tt=(C.c_int*(16*A))();at=(C.c_int*A)();rc=FAST.sample881(ints(k['S']),ints(k['read']),A,ints(wf),len(wf),ints(wn),len(wn),K.Stream(t).s,int(irreg),(2 if fault=='composition'else int(fault=='legality')),aa,tt,at);assert rc==0,('CAP',rc)
 k.update(actions=[list(aa)[83*a:83*(a+1)]for a in range(A)],tapes=[[list(tt)[16*a+2*j:16*a+2*j+2]for j in range(8)]for a in range(A)],attempts=list(at),WF=wf,WN=wn,irreg=irreg,guard=True,d=k.get('d',0),spare=next(p for p in range(83)if p not in k['read']));return k

def run():
 clock('A_crosschecks_before');tic=time.monotonic();saved=LANE1/'results/k0_arc_bridge_20261102/generated/law_keys/keys.jsonl';encoder=tape=characters=0;examples=[]
 for line in saved.open():
  q=json.loads(line);k=normalize(q['keys']['K0Q_FIXED']);t=q['trial'];rng=random.Random(seed('saved-key-text',t));pt=[rng.randrange(len(k['read']))for _ in range(1027)];new,g=K.encode(pt,k);old,h=oldcodec(k,pt)
  assert new==old and g==h and decode(new,k)==pt;characters+=len(pt);encoder+=1
  kk=fast_actions(dict(S=k['S'],read=k['read'],F=k['F'],deck=k['deck'],Q=True),t)
  assert kk['actions']==k['actions']and kk['tapes']==k['tapes']and kk['attempts']==k['core_attempts'];tape+=1
 assert encoder==128
 from reuse881 import METRICS
 count=0;deltas=[]
 path=LANE1/'results/k0_arc_bridge_20261102/generated/main/part0/packets.jsonl'
 for line in path.open():
  p=json.loads(line);a,H=M.measure(p['S']);b,hh=METRICS.measure(p['S'])
  dif={f:[a[f],b[f]]for f in ['S2','bins','CMm5','LATE5','R','J','M','largest','closures','closures_m','noncommuting','triangle_agreements','triangle_failures','gap_counts']if a[f]!=b[f]}
  if H!=hh:dif['windows']=[len(H),len(hh)]
  if dif:deltas.append(dict(trial=p['trial'],id=p['id'],differences=dif))
  count+=1
  if count==256:break
 write(D/'A_CROSSCHECKS.json',dict(keys=encoder,characters=characters,byte_identical=encoder==128,action_tape_attempts_exact=tape,counter_packets=count,counter_differences=deltas,seconds=time.monotonic()-tic))
 checkpoint('A_crosschecks_complete',keys=encoder,counter_packets=count,differences=len(deltas))
if __name__=='__main__':
 LANE1=Path('/Users/vycdev/code/NoitaEyePuzzle');run()
