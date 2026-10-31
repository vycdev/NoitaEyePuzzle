"""Zero-weight and language tables, limited to the four allowed Eye receipts."""
from common781 import *
from reduce781 import paired,summary
from final781 import final_rows
def run():
 clock('descriptive_supplement_before');rs=final_rows();alloc=read(D/'MAIN_ALLOCATION.json');pairs={}
 for law in alloc['laws']:
  for lang in ['en','fi']:
   vv=[r for r in rs if r['language']==lang]
   for machine in ['K0','R_6_3']:
    id=law+'__'+machine;a=[r for r in vv if r['id']==id]
    for other in ['BASELINE__'+machine,id+'_NULL']:pairs[f'{id}:{other}/{lang}']={e:paired(a,[r for r in vv if r['id']==other],e) for e in ['CMm5','CMm','CM5F','RUN5','LATE5']}
   pairs[f'{law}/K0:R_6_3/{lang}']={e:paired([r for r in vv if r['id']==law+'__K0'],[r for r in vv if r['id']==law+'__R_6_3'],e) for e in ['CMm5','CMm','CM5F','RUN5','LATE5']}
 save('LANGUAGE_PAIRED.json',dict(role='DESCRIPTIVE',status='DONE',comparisons=pairs,qualifies_never_gates=True))
 sites=read(ROOT/'results/eye_return_ties_20261030/SITES.json');eye_sites=set(tuple(s) for s in sites['all_sites']);sample=next(rows(G/'main'/'part0'/'bundles.jsonl'))['sources']['BASELINE']['pt'];fork={(i,j):next(t for t,(a,b) in enumerate(zip(sample[i],sample[j])) if a!=b) for i,j in itertools.combinations(range(9),2)}
 counts=collections.defaultdict(lambda:[0,0,0]);maskrows=[]
 for slot in range(2):
  for q in rows(G/'main'/f'part{slot}'/'packets.jsonl'):
   f=fork[0,1];lag32=set(t for t in range(f+1,f+33) if q['S'][0][t]==q['S'][1][t]);expected32=set(t for i,j,t in eye_sites if(i,j)==(0,1) and 1<=t-f<=32);e1=lag32==expected32
   f=fork[6,8];lag64=set(t for t in range(f+1,min(f+65,L[6],L[8])) if q['S'][6][t]==q['S'][8][t]);expected64=set(t for i,j,t in eye_sites if(i,j)==(6,8) and 1<=t-f<=64);e4=lag64==expected64;k=q['id']+'/'+q['language'];counts[k][0]+=1;counts[k][1]+=e1;counts[k][2]+=e4;counts[q['id']+'/all'][0]+=1;counts[q['id']+'/all'][1]+=e1;counts[q['id']+'/all'][2]+=e4
 save('FORK_ZERO_WEIGHT.json',dict(role='DESCRIPTIVE',status='LATE_DESCRIPTIVE',weight=0,columns=['n','exact_E1W1_lags1_32_mask','exact_E4E5_lags1_64_binary_string'],counts=dict(counts),scope='The only exact equality strings reconstructible from the permitted SITES receipt. No beyond64 Eye string is inferred. Never a selector.'))
 gaps=read(ROOT/'results/coded_reader_cover_20261030/EYE_GAPS.json')['pooled'];out={}
 for id in sorted({r['id'] for r in rs}):
  vv=[r for r in rs if r['id']==id];cc=[r for r in vv if r['CMm5']];out[id]={}
  for label,v in [('all',vv),('within_CMm5',cc)]:
   out[id][label]={str(g):dict(value=t,n=len(v),midrank=(sum(r['raw'][g-2]<t for r in v)+.5*sum(r['raw'][g-2]==t for r in v))/len(v) if v else None) for g,t in sorted((int(g),t) for g,t in gaps.items())}
 save('EYE_GAP_MIDRANKS.json',dict(role='DESCRIPTIVE',status='DONE',cells=out,available_Eye_gaps=sorted(map(int,gaps)),unavailable_Eye_gaps=list(range(13,65)),b_target_scope='Synthetic b and the inherited named B15(110.904) formula are reported. The four receipts do not independently supply label frequencies to reconstruct Eye b, so no new Eye-b placement claim is made.',input_scope_qualification='110.904 was exposed as a frozen historical formula constant while reading the permitted759/751 context code; it is not a fresh receipt-reconstructed Eye observation and carries zero weight. No additional Eye receipt or raw input was opened.'))
 # Confirm the offset list and merged count from a permitted receipt, including
 # offsets omitted by the lead's selected-path shorthand.
 h=read(ROOT/'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json')['passages'];groups=collections.defaultdict(list)
 for p in h:groups[f"{p['i']}:{p['j']}"].append(dict(offset=p['offset'],start=p['start'],end=p['end'],length=p['length']))
 save('EYE_WINDOW_RECOUNT.json',dict(passages=len(h),merged_windows=len(merged(h)),by_pair=dict(groups),interpretation='The lead offset steps describe selected continuation paths, not the complete passage list; W1/E2 also has−25 and+40. The displayed complete list is the receipt-derived result.',source='results/coded_input_deck_20261030/PASSAGE_POSITIONS.json'))
 checkpoint('descriptive_supplement',0,status='DONE')
