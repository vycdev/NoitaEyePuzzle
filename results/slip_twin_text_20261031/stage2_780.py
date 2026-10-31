print('780_STAGE2_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from validate780 import *
def closure_report(kind,settle):
 p=plan780(kind,settle)
 with text_context(kind,settle):
  u=R.UF()
  for a,b in S.MAP:u.union(a,b)
  ss=sorted(len(g)for g in u.components()if len(g)>1)
  near={str(g):[[i,t,t+g]for i,n in enumerate(L)for t in range(n-g)if p['ids'][OFF[i]+t]==p['ids'][OFF[i]+t+g]]for g in [1,2]}
  runs=[]
  for i,n in enumerate(L):
   run=1
   for t in range(1,n):
    run=run+1 if p['ids'][OFF[i]+t]==p['ids'][OFF[i]+t-1]else 1
    if run>=2:runs.append([i,t-run+1,t+1,run])
 return dict(kind=kind,settling=settle,forced_windows=[dict(i=i,j=j,offset=d,start=s-(settle if(i,j,d,s,e)!=FA.EXCEPT and kind in ['SB3L','BX']else 0),end=e)for i,j,d,s,e in FA.WINDOWS],R=sum(ss),J=len(ss),M=len(FA.WINDOWS),histogram=dict(collections.Counter(ss)),largest=max(ss,default=1),tie_bins=F.bins_from_ids(p['ids']),forced_within_body=near,same_letter_runs=runs,edges_removed=p['loss'],source_closure_largest=max(map(len,p['groups'])),source_closure_histogram=p['class_histogram'],detector_class_scope='forced passage/lead-in equality graph, not the opening/site source union',NO_TEXT=max(ss,default=1)>7)
def run():
 clock('stage2_before');native();reports={kind+'/'+str(s):closure_report(kind,s)for kind in ['SB3L','W1L','F1L','BX']for s in [0,3]};save('TEXT_CLOSURES.json',dict(before_cipher=True,cells=reports))
 save('SLIP_BANKS.json',dict(q=Q,X_local=slip_list(Q),Y_local=[i for i in range(41)if i not in slip_list(Q)],banks={str(A):[v+o for v in slip_list(Q)for o in [0,41]][:A]for A in [27,30]},geometry=SLIP))
 jobs=[dict(trial=780020000+i,index=i,A=len(S.book_for(i)['alphabet']))for i in range(64)];kk=keys780(jobs,G/'legality_keys');rng=np.random.default_rng(780021000);legal=[];adapters=[];witness=None
 for i in range(64):
  t=780020000+i
  for a in ['TW_SB3L','TWS_SB3L']:
   k=make_key780(a,kk[t]['keys'],t);aud=LAW.audit_key(k);pt=rng.integers(len(k['read']),size=1027).tolist();ct=W.codec(k,pt);assert W.codec(k,ct,True)==pt;assert all(x!=y for x,y in zip(ct,ct[1:]));assert LAW.python_codec(k,pt)==ct
   assert B.Q759.independent_physical(k,pt,ct)==physical(k,pt,ct)
   p1=rng.integers(len(k['read']),size=31).tolist();p2=rng.integers(len(k['read']),size=29).tolist();suffix=rng.integers(len(k['read']),size=96).tolist();c1=W.codec(k,p1+suffix)[len(p1)+3:];c2=W.codec(k,p2+suffix)[len(p2)+3:];pi={}
   for x,y in zip(c1,c2):assert x not in pi or pi[x]==y;pi[x]=y
   assert len(set(pi.values()))==len(pi)
   if a.startswith('TWS')and witness is None:
    for gap in [3,5,7,9,11]:
     hits=[t for t in range(len(ct)-gap)if ct[t]==ct[t+gap]]
     if hits:witness=dict(trial=t,id=a,gap=gap,start=hits[0],label=ct[hits[0]],plaintext=pt[hits[0]:hits[0]+gap+1]);break
   legal.append(dict(trial=t,id=a,**aud,physical_characters=1027,settled_covariance=True,key_hash=digest(k)))
 assert witness is not None
 save('LEGALITY.json',dict(passed=True,keys=legal,q=Q,odd_gap_witness=witness,no_key_rejected=True,zero_double_proof='Every bank is a subset of X; every P permutes X and its complement; U=C o P maps X into C(X), disjoint from X. After any emitted card, no next reader can see that card under a bijective deck, for every plaintext and FIFO state.',decoding_proof='Distinct read sites under a permutation deck give one plaintext letter per emitted card. FIFO and committed actions are deterministic from recovered letters.',settling=3,covariance_proof='After three common letters the FIFO3 queues agree. Both decks thereafter multiply on the right by the same actions and use the same shifted readers; their relative left label permutation stays fixed. This holds at every phase and does not assert equality of deck states.'))
 audits={};sourcepath=G/'source_audit.jsonl'
 with sourcepath.open('x')as f:
  for kind in ['SB3L','W1L','F1L','BX']:
   for settle in [0,3]:
    records=[];drops=[]
    for i in range(64):
     t=780022000+i;s=source780(t,i,kind,settle);independent_source(s,True);why=no24(s['pt']);f.write(canon(s)+'\n');records.append(dict(trial=t,index=i,language=s['language'],source_hash=s['source_hash'],no24_failure=why is not None))
     if why:drops.append(dict(trial=t,why=why))
     if settle==3 and kind=='SB3L'and i<8 and why is None:
      for a in PRIMARY:
       kind_a=spec(a);ss=s if kind_a==kind else source780(t,i,kind_a,0)
       if no24(ss['pt']):continue
       q=packet780(ss,make_key780(a,kk[780020000+i]['keys'],t),a,'precontrol');r=measure780(q);rowcheck(r,'precontrol');adapters.append(preadapter(q,r))
       qn=null780(q);rn=measure780(qn);validate([r,rn],{a:1,a+'_NULL':1},'precontrol');assert digest(null780(q))==digest(qn)
       folder=G/'precontrol';folder.mkdir(exist_ok=True)
       with(folder/'packets.jsonl').open('a')as pf,(folder/'rows.jsonl').open('a')as rf:pf.write(canon(q)+'\n');rf.write(canon(r)+'\n')
    audits[kind+'/'+str(settle)]=dict(n=64,separate_checks=True,no24_drops=drops,no24_fraction=len(drops)/64,records=records,closure=reports[kind+'/'+str(settle)])
    clock('stage2_source_complete',kind=kind,settle=settle,drops=len(drops))
 save('SOURCE_AUDIT.json',dict(cells=audits,independent_direct_equality_check=True));save('PRECOHORT_VALIDATOR_ADAPTER.json',dict(passed=True,objects=adapters,physical_fast_equivalence_on_TWS=True,independent_detector_and_validator_actually_exercised=True))
 st=state();st['built']={a:True for a in MACHINES};st['source_failed']={a:reports[spec(a)+'/3']['NO_TEXT']for a in PRIMARY};seal(st);checkpoint('stage2',passed=True,q=Q,keys=len(legal),source_draws=512,adapters=len(adapters))
if __name__=='__main__':run()
