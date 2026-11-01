print('788_STAGE1_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter788 import *
from decision788 import *
import ctypes as C
def freeze():
 projections={
 'I_ARC':dict(S2=75,bins=[4,13,21,33,16],Omega=.50,gap_means=[18.8,8.8,13.4,10.8,12.2,11.2,11.8,11.3,11.5,11.0,11.2],b=95,CMm5=.045,LATE5=.29),
 'I_ARC_RB':dict(S2=75,bins=[4,13,21,33,16],Omega=.50,gap_means=[18.8,8.8,13.4,10.8,12.2,11.2,11.8,11.3,11.5,11.0,11.2],b=95,CMm5=.045,LATE5=.29),
 'I_SCAT':dict(S2=62,bins=[4,11,17,26,16],Omega=.48,gap_means=[18.8,8.8,13.4,10.8,12.2,11.2,11.8,11.3,11.5,11.0,11.2],b=95,CMm5=.032,LATE5=.10),
 'I_SB3L':dict(S2=47,bins=[4,10,13,17,14],Omega=.48,gap_means=[18,9,13,11,12,11,12,11,12,11,11],b=95,CMm5=.024,LATE5=.009),
 'K0_F1L':dict(S2=65,bins=[5,17,23,20,16],Omega=.48,gap_means=[12]*11,b=95,CMm5=.01,LATE5=.002),
 'K0_FSL':dict(S2=65,bins=[5,17,23,20,16],Omega=.48,gap_means=[12]*11,b=95,CMm5=.01,LATE5=.002),
 'K0A_F1L':dict(status='NOT_BUILT',counterfactual=dict(S2=65,bins=[5,17,23,20,16],Omega=.48,gap_means=[12]*11,b=95,CMm5=.025,LATE5=.04)),
 'K0A_FSL':dict(status='NOT_BUILT',counterfactual=dict(S2=65,bins=[5,17,23,20,16],Omega=.48,gap_means=[12]*11,b=95,CMm5=.025,LATE5=.04))}
 write(D/'PROJECTIONS_FROZEN.json',dict(utc=utc(),before_any_pilot_or_main=True,predictions=projections,qualification='Posthoc source/map priors; point forecasts, not selectors. K0A already failed construction in mandatory rehearsal, so its numerical forecasts are counterfactual only.'))
 strata=[dict(draw=j,language=T.S.book_for(j)['language'],book=T.S.book_for(j)['book'],key_index=j%128,seed=788400000+j)for j in range(4096)]
 write(D/'MOVED_STRATA_BEFORE_DRAW.json',dict(utc=utc(),rows=strata,spacing=[1,2,4,8],different_letters=list(range(33)),draws=4096,source='uniform common/different letters, separate books fixed first; not source-conditioned likelihood',K0A='NOT_BUILT; structural bound and cap witness only'))
def saved():
 checkpoint('stage1_saved_before');by=defaultdict(list);small=[];counts=Counter()
 for slot in [0,1]:
  path=PAST/'generated/main'/f'part{slot}'/'rows.jsonl'
  for l in path.open():
   r=json.loads(l);a=r['id']
   if a not in ['Q4','I_ARC','I_SB3L','K0_F1L','K0_FSL']:continue
   counts[a]+=1;by[a].append({k:r[k]for k in ['S2','bins','E8','Omega','gap_counts','CMm5','LATE5','R','J','n5','passages','closures','merged_windows']})
   small.append({k:r[k]for k in ['trial','index','book','language','stage','text_kind','source_hash','packet_hash','id','CMm5','LATE5']})
 out={}
 for a,rr in by.items():
  cc=[r for r in rr if r['CMm5']];rem=cc;ladder={}
  for name,fn in [('LATE5',lambda r:r['LATE5']),('Omega_within_.12',lambda r:abs(r['Omega']-60/132)<=.12),('passages>=18',lambda r:r['passages']>=18),('closures>=69',lambda r:r['closures']>=69),('gap2<=9',lambda r:r['gap_counts'][0]<=9)]:
   rem=[r for r in rem if fn(r)];ladder[name]=len(rem)
  out[a]=dict(n=len(rr),S2=float(np.median([r['S2']for r in rr])),bins=np.median([r['bins']for r in rr],axis=0).tolist(),E8=float(np.median([r['E8']for r in rr])),Omega_placement=place([r['Omega']for r in rr],60/132),corner_Omega_placement=place([r['Omega']for r in cc],60/132),CMm5=len(cc),LATE5=sum(r['LATE5']for r in rr),gap_means=np.mean([r['gap_counts']for r in rr],axis=0).tolist(),gap2_le5=sum(r['gap_counts'][0]<=5 for r in rr),ladder=ladder,corner_R=int(sum(r['R']for r in cc)/len(cc))if cc else None,corner_J_midrank=mid([r['J']for r in cc],111),corner_n5_midrank=mid([r['n5']for r in cc],18),first_M_failure=sum(r['merged_windows']<12 for r in rr))
 pairs={e:paired(small,'I_ARC','I_SB3L',e)for e in ['CMm5','LATE5']}
 write(D/'OWNER_COUNTS_RECHECK.json',dict(groups=out,paired=pairs,counts=dict(counts),all_counts_from787_only=True,exposed_posthoc=True,expected=dict(I_ARC_CMm5=191,I_ARC_LATE5=1190,I_SB3L_CMm5=98,I_SB3L_LATE5=37)))
 checkpoint('stage1_saved_complete',counts=dict(counts))
def bits():
 def l2fac(n):return math.lgamma(n+1)/math.log(2)
 def match(n):return l2fac(n)-l2fac(n-6)-3-l2fac(3)
 z={}
 for A in [27,30]:
  bank=math.log2(83/(83-A)*math.comb(83-A,A));deck=l2fac(83);names=math.log2(A);tape=match(14)+match(13)
  z[f'I_ARC/A{A}']=dict(bank=bank,deck=deck,cyclic_start=names,tape_per_letter=tape,total=bank+deck+names+A*tape)
  extra=math.log2(math.comb(A,14)*math.comb(83-A,13));z[f'I_SCAT/A{A}']=dict(**z[f'I_ARC/A{A}'],support_subset=extra,total_with_support=bank+deck+names+A*tape+extra)
  # Symbolic description of sequential proposal choices: nonuniform cross bit
  # and rejected attempts are declared separately, never claimed recoverable.
  for name,W,WF,WN in [('K0',83,41,42),('K0A',27,14,13)]:
   choices=8*A*(math.log2(W)+1+math.log2(max(WF,WN)))
   read_upper=l2fac(83)-l2fac(83-A);region_upper=math.log2(math.comb(83-A,41-A));frame_upper=2*l2fac(83)+read_upper+region_upper
   z[f'{name}/A{A}']=dict(shared_frame='same TC109 read, 41/42 regions, deck and class-preserving S plus cross schedule as plain K0; no new frame',permitted_proposal_description_upper=choices,proposal_components=['x choice','one cross flag','y choice'],frame_description_upper=dict(deck=l2fac(83),S=l2fac(83),ordered_read=read_upper,regionF_completion=region_upper,total=frame_upper),functional_key_description_upper=frame_upper+choices,unused_attempt_metadata_upper=A*math.log2(100001),uniform_entropy=False,RA12_rejection='legal-action count not enumerated; encode accepted tapes directly, excluding unused retry metadata',WF=WF,WN=WN,built=name=='K0',qualification='A universal full functional-key description upper bound: arbitrary ordered read, containing41-region, deck and S, then8 accepted sequential proposals per letter. WF/WN derive from the encoded frame. This deliberately overcounts the restricted TC frame and duplicate tapes. It is not entropy, a legal-key count or recovered bits. K0A is NOT_BUILT; its bound describes the proposed syntax, not a successful-key distribution.')
 write(D/'DESCRIPTION_BITS.json',dict(bits=z,qualification='Description lengths only. Trial seeds are finite PRNG specifications; no Eye key bits are removed.'))
def run():
 checkpoint('stage1_before');freeze();saved();bits();checkpoint('stage1_arithmetic_complete')
if __name__=='__main__':run()
