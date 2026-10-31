from common781 import *
from saved781 import desc
def run():
 clock('stage1_extra_before');wanted={r['trial'] for r in rows(G/'saved_census0.jsonl') if r['cell']=='751/K0'};v=[]
 for q in rows(LANE3/'results/flat_arm_redteam_20261030/generated/main/packets.jsonl'):
  if q['id']!='K0' or q['trial'] not in wanted:continue
  pt=q['pt'];p=census(pt,0);grams=collections.defaultdict(list)
  for i,s in enumerate(pt):
   for t in range(len(s)-23):grams[tuple(s[t:t+24])].append((i,t))
  repeated=[(g,occ) for g,occ in grams.items() if len({i for i,t in occ})>=2]
  largest_one=1;largest_raw_occ=max((len(o) for g,o in repeated),default=1)
  # A single public24-string, with all its occurrences, versus the full literal closure.
  for g,occ in repeated:
   hs=[]
   for (i,a),(j,b) in itertools.combinations(occ,2):
    if i>j:i,j,a,b=j,i,b,a
    if i==j or a==b:continue
    hs.append(dict(i=i,j=j,offset=b-a,start=a,end=a+24))
   if hs:largest_one=max(largest_one,graph(hs)['largest'])
  book=q['book']['id'] if isinstance(q['book'],dict) else q['book']
  v.append(dict(trial=q['trial'],language=q['language'],book=book,M_p=p['M'],largest_p=p['largest'],confinement=p['confinement'],max_24string_occurrences=largest_raw_occ,largest_from_one_24string=largest_one,single_24string_suffices=largest_one>=p['largest'],requires_multiple_24strings=largest_one<p['largest']))
  if len(v)%64==0:print('781_NATURAL_ANATOMY',len(v),flush=True)
 assert len(v)==256
 save('NATURAL_CLASS_ANATOMY.json',dict(status='DONE',n=len(v),single_string_suffices=sum(r['single_24string_suffices'] for r in v),requires_multiple_strings=sum(r['requires_multiple_24strings'] for r in v),largest_above9=sum(r['largest_p']>9 for r in v),M_p=desc([r['M_p'] for r in v]),largest_p=desc([r['largest_p'] for r in v]),max_24string_occurrences=desc([r['max_24string_occurrences'] for r in v]),books={str(b):dict(n=sum(r['book']==b for r in v),M_p=desc([r['M_p'] for r in v if r['book']==b]),largest_p=desc([r['largest_p'] for r in v if r['book']==b]),confinement=desc([r['confinement'] for r in v if r['book']==b and r['confinement'] is not None]),single_string_suffices=sum(r['single_24string_suffices'] for r in v if r['book']==b)) for b in sorted({r['book'] for r in v},key=str)},rows=v,qualification='Single-string sufficiency is constructive: close all nonzero-offset cross-body occurrences of each exact24-string separately. Multiple-string necessity means no one such string reconstructs the full largest literal class; it does not mean unrelated source passages. Overlapping shifts of one longer phrase may chain.'))
 q=read(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json');cc=q['passage_only']['classes'];sizes=[len(c) for c in cc];bodies=set(x['body'] for c in cc for x in c);conf=sum(set(x['body'] for x in c)<={0,1,2} or set(x['body'] for x in c)<={4,6,7,8} for c in cc)
 save('EYE_RECEIPT_RECOUNT.json',dict(source='results/repeat_map_20261029/EYE_REPEAT_MAP.json',R=sum(sizes),J=len(cc),histogram=dict(collections.Counter(sizes)),largest=max(sizes),class_confinement=conf/len(cc),bodies_in_no_class=[i for i in range(9) if i not in bodies],M=12,M_source='owner constant; merged intervals separately recounted from permitted PASSAGE_POSITIONS receipt at delivery.',receipt_top_keys=list(q)))
 old=read(ROOT/'results/dial_fair_bx_20261031/GIANT_OVERLAP_CERTIFICATE.json');counts={}
 for k,rr in old['blocks'].items():
  giants=[r for r in rr if r['largest']>5];counts[k]=dict(n=len(rr),giants=len(giants),exact_overlap_carries=sum(r['overlap_carries'] for r in giants))
 save('OWNER_GIANT_RECOUNT.json',dict(source='778 final exact overlap certificate',cells=counts))
 # Arithmetic disposition of743's six unbuilt laws and all twelve prior source recipes.
 unbuilt=read(ROOT/'results/marathon37_20261030/UNBUILT_IDEAS.json')['ideas'];qq={}
 for a in unbuilt:
  k=a['id'];explanation=('Disjoint degree-two quotations give R_p=2J_p, M_p=number of pair quotes, largest_p=2; without detection shifts, J100..122 forces R200..244, below327. Accidental overlaps can change this.' if k.startswith(('Q1','Q4')) else 'Protected multibody words/quotes can preserve degree3..5 donor columns. Target bands require roughly100..122 surviving independent columns at mean degree between327/122=2.6803 and399/100=3.99; M>=12 additionally needs at least12 distinct nonzero-offset pair/offset intervals. Word/sentence edits and clipping determine whether those columns survive. Debt restoration may create a forbidden same-clock24, and repeated slot labels can exceed five through chaining.')
  qq[k]=dict(algorithm=a['proposal'],arithmetic=explanation,empirical_credit=0,relation_to_new_laws={'Q2_MOTIF_PRESERVING_REVISIONS':'PROTECTED_QUOTE_REVISIONS','Q3_RECIPROCAL_WORD_DEBT':'RECIPROCAL_WORD_DEBT','Q4_REPLY_QUOTE_MATCHING':'FOOTNOTE_MATCHING','Q6_SENTENCE_REVISION_TREE':'SENTENCE_REVISION_BRANCHES'}.get(k,'No exact implementation claimed'))
 prior=read(ROOT/'results/marathon37_20261030/CATALOG.json')['laws'];prior_rows=[]
 for a in prior:
  k=a['id'];deg=9 if k in ['CARD_PERMUTE','RECORD_SLOTS','VERSE_RUBATO','GLOSS_INTERLEAVE','RUNIN_REJOIN','CHECKLIST_RATCHET','DIALOGUE_CROSSCUT','MARGINAL_CATCHUP','PALINDROME_QUOTE'] else None
  prior_rows.append(dict(id=k,algorithm=a['algorithm'],arithmetic=('Each common donor may be used in all9 bodies and repeatedly within a body. A single disjoint surviving column has degree up to9 before same-body repeats; repeated offsets can chain above9. No bound largest<=5 follows. ' if deg else 'Revision/citation/handoff overlap has no multiplicity-five certificate. ')+('A fixed common tail can produce same-clock24 and be NO_TEXT. ' if k=='RUNIN_REJOIN' else '')+'At settle3 each unextended copy loses its first3 letters and must have length>=27; pair/offset interval union is required for M, not R-J. Same-clock tie bins are not fixed by quotation count.',status='ARITHMETIC_ONLY_NOT_RERUN'))
 save('PRIOR_SOURCE_ARITHMETIC.json',dict(unbuilt_743=qq,prior_twelve=prior_rows,other_catalogues='36 and38–41 reviewed in OVERLAP_AUDIT; mechanism laws and one explicitly unbuilt source idea, no further unchanged source trial.'))
 checkpoint('stage1_extra',0,status='DONE',natural_sources=len(v));return dict(natural_sources=len(v))
