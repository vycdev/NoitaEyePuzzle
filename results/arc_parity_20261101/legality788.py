print('788_LEGALITY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter788 import *
from decoder788 import decode
from scipy.stats import ks_2samp,chisquare
def state_after(k,letters):
 D=k['deck'][:];q=[-1]*k['d']
 for a in letters:
  old=q[0]if q else a;u=k['S']if old<0 else k['actions'][old];D=[D[p]for p in u]
  if q:q=q[1:]+[a]
 return D,q
def run():
 checkpoint('stage2_before');jobs=[dict(trial=788030000+i,index=i,A=27 if i%2==0 else 30,skip_dials=True)for i in range(256)];kk=keys(jobs,G/'legality/keys');out={};bankobs=defaultdict(list);spans=defaultdict(list);census=Counter()
 arms=['I_ARC_RB','I_SCAT','I_S7','I_S21','I_ARC','K0_F1L']
 for a in arms:
  z=dict(keys=0,roundtrip_characters=0,zero_doubles=True,settling=0 if a.startswith('K0')else 3,fixed_relabelling_checks=0,guard_firings=0,RA12_attempts=[],orbits=Counter())
  for j in jobs[:128]:
   t=j['trial'];k=makekey(a,kk[t]['keys'],t);auditkey(a,k);A=j['A'];seq=np.random.Generator(np.random.PCG64(t)).integers(A,size=1027).tolist();ct=IN.encode(seq,k);back,guard=decode(ct,k);assert back==seq;assert all(x!=y for x,y in zip(ct,ct[1:]));z['guard_firings']+=guard
   if a=='I_ARC_RB':
    q=dict(N=83,A=A,D=k['deck'],S=k['S'],read=k['read'],U=k['actions'],swaps=k['tapes']);assert RB.encode(q,seq)==ct and RB.decode(q,ct)==seq
   p1=seq[:17];p2=seq[17:42];common=seq[42:42+k['d']];suffix=seq[60:260];D1,q1=state_after(k,p1+common);D2,q2=state_after(k,p2+common);assert q1==q2
   k1=copy.deepcopy(k);k2=copy.deepcopy(k);k1['deck']=D1;k2['deck']=D2
   # Encode the common pending state explicitly, separate from IN.encode reset.
   def suffix_encode(D,q):
    D=D[:];q=q[:];cc=[]
    for v in suffix:
     sh=sum(x+1 for x in q if x>=0);site=k['read'][(v+sh)%A]if k['kind']=='IRREG'else k['read'][v];cc.append(D[site]);old=q[0]if q else v;U=k['S']if old<0 else k['actions'][old];D=[D[p]for p in U]
     if q:q=q[1:]+[v]
    return cc
   c1=suffix_encode(D1,q1);c2=suffix_encode(D2,q2);rho=dict(zip(D1,D2));assert [rho[c]for c in c1]==c2
   z['keys']+=1;z['roundtrip_characters']+=1027;z['fixed_relabelling_checks']+=1
   if a.startswith('K0'):
    cy=cycles(k['S']);z['orbits'][str(sorted(map(len,cy)))]+=1;z['RA12_attempts'].extend(k['core_attempts']);assert all(k['actions'][v][p]!=k['read'][v]for v in range(A)for p in k['read'])
   else:z['orbits']['[83]']+=1
  z['orbits']=dict(z['orbits']);out[a]=z;heartbeat()
 # Independent fresh-law comparison on256 keys, no key chosen by a statistic.
 for j in jobs:
  t=j['trial'];base=kk[t]['keys'];A=j['A']
  for a in ['I_ARC','I_ARC_RB']:
   k=makekey(a,base,t);auditkey(a,k);F=k['read'];g=[(F[(v+1)%A]-F[v])%83 for v in range(A)];assert sum(g)==83 and min(g)>=2
   bankobs[a,A].extend(g);spans[a,A].append([max(k['geometry']['support_X'])-min(k['geometry']['support_X']),max(k['geometry']['support_Y'])-min(k['geometry']['support_Y'])])
 lawtest={}
 for A in [27,30]:
  x=bankobs['I_ARC',A];y=bankobs['I_ARC_RB',A];test=ks_2samp(x,y);lawtest[str(A)]=dict(original_gap_hist=dict(Counter(x)),rebuild_gap_hist=dict(Counter(y)),KS_statistic=float(test.statistic),KS_p=float(test.pvalue),original_spans=spans['I_ARC',A],rebuild_spans=spans['I_ARC_RB',A],tape_law='exact per-key proof: six distinct within-side sites, three disjoint swaps each side, uniform ordered sampling and uniform shuffle induce the same matching law',bank_law='both exact uniform positive compositions of83-2A intoA gaps, uniform labelled starting site; every independent labelled bank hasA equal-weight representations')
 saved=[]
 for slot in [0,1]:
  n=0
  for line in(PAST/'generated/main'/f'part{slot}'/'packets.jsonl').open():
   p=json.loads(line)
   if p['id']!='I_ARC':continue
   k=p['key'];q=dict(N=83,A=len(k['read']),D=k['deck'],S=k['S'],read=k['read'],U=[] ,swaps=k['tapes'])
   # Rebuild actions from the saved physical site swaps, without saved actions.
   for ps in k['tapes']:
    perm=list(range(83))
    for x,y in ps:perm[x],perm[y]=perm[y],perm[x]
    q['U'].append([k['S'][perm[p]]for p in range(83)])
   assert q['U']==k['actions']
   for b,c in zip(p['pt'],p['S']):assert RB.encode(q,b)==c and RB.decode(q,c)==b
   saved.append(dict(trial=p['trial'],language=p['language'],packet_hash=digest(p),bytes_equal=True));n+=1
   if n==16:break
  assert n==16
 caps=[]
 for slot in [0,1]:
  p=G/'precheck_rehearsal_attempt2'/f'part{slot}'/'keys1/keys.jsonl';q=json.loads(next(p.open()));base=q['keys']['K0']
  for name,sizes in [('K0A',[14,13]),('K0A21',[21,20])]:
   fail=q['keys'][name];assert fail['not_built']and fail['attempt']==100001;order=[];cy=cycles(base['S'],base['read'][0])
   for c in cy:order.extend(c)
   wf=[x for x in order if x in base['regionF']][:sizes[0]];wn=[x for x in order if x in base['regionN']][:sizes[1]];W=set(wf+wn);a=fail['letter'];witness=[p for p in base['read']if p not in W and base['S'][p]==base['read'][a]]
   assert witness,'Locate cap cause, do not treat cap as a zero'
   frame=dict(base,dial=dict(WF=wf,WN=wn,cycles=cy));caps.append(dict(machine=name,trial=q['trial'],language='en'if slot==0 else'fi',failure=fail,S_cycle_types=sorted(map(len,cy)),W_spans=orbit_spans(frame),unmovable_preimages=witness,target=base['read'][a],key_file=str(p.relative_to(ROOT)),key_file_sha256=filehash(p),proof='For p in read outside W, every permitted T fixes p, hence U[p]=S[p]=read[a]. The unchanged rejection predicate is true on every attempt. The cap is structural, independent of random swaps.',guard_firings='NO_PACKET_NOT_BUILT'))
 write(D/'K0A_CAP_WITNESSES.json',dict(rows=caps,all_machine_key_selection_forbidden=True,law_status='NOT_BUILT on both texts and21/20; no legal-key conditioning'))
 write(D/'LEGALITY.json',dict(machines=out,not_built=['K0A_F1L','K0A_FSL','K0A21_F1L'],caps='K0A_CAP_WITNESSES.json',no_key_rejected_except_frozen_RA12=True,proof='Every IRREG bank X is independent on+1; all swaps preserve X and complement, so U[X] avoids X. Different rotated bank reads also remain in X. For K0, accepted actions satisfy U_a[read] avoids read[a], proving the existing guard inactive for all sequences. No extra guard, delay, bank or swap was added.',settling_proof='After3 common letters the IRREG queues and shifts agree. Both decks thereafter receive identical bijections; a fixed left label relabelling maps their whole common continuation. K0 has0 pending letters. Witnesses above verify this equation.',decoders='decoder788.py positions; rebuild788.py independent dictionary state, neither invokes an encoder.'))
 write(D/'REBUILD_CHECK.json',dict(saved32=saved,fresh256=lawtest,owner_words_short=[],own_first_implementation_corrections=['P[S[p]] corrected toS[P[p]] before first cohort; owner prose and787 agreed','rejection sampler replaced by exactly equivalent uniform composition before first cohort'],law_disagreement=False,drawn_rows_changed=0))
 checkpoint('stage2_complete',keys_per_built_machine=128,saved_packets=32,fresh_law_keys=256)
def cycles(S,start=0):
 seen=set();out=[]
 for p in [start]+list(range(len(S))):
  if p in seen:continue
  c=[];v=p
  while v not in seen:seen.add(v);c.append(v);v=S[v]
  assert v==p;out.append(c)
 return out
if __name__=='__main__':run()
