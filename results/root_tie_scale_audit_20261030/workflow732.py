from run732 import *

def prepare():
 from projection716 import normalized,balanced
 clock('before_source_freeze');fr=json.loads((S716/'PROJECTION_FREEZE.json').read_text());books=fr['books'];folds=[]
 for b in books:
  source=REPO/b['path'];assert digest(source)==b['sha256'];alpha,seq=normalized(source.read_bytes(),b['language']);target=ROOT/f'generated/books/book{b["book"]}.npy';target.parent.mkdir(exist_ok=True);np.save(target,seq);assert digest(target)==b['normalized_sha256']
 for b in books:
  A=len(b['alphabet']);trainbooks=[v for v in books if v['language']==b['language'] and v['book']!=b['book']];counts=np.zeros(A,dtype=np.int64)
  for t in trainbooks:
   x=np.load(ROOT/f'generated/books/book{t["book"]}.npy');counts+=np.bincount(x[:int(.6*len(x))],minlength=A)
  folds.append(dict(book=b['book'],language=b['language'],alphabet=b['alphabet'],cache=f'generated/books/book{b["book"]}.npy',cache_sha256=digest(ROOT/f'generated/books/book{b["book"]}.npy'),training_books=[t['book'] for t in trainbooks],training_counts=counts.tolist(),maps={str(a):balanced(counts,a) for a in (4,5)}))
 save('WIDE_SOURCE_FREEZE.json',dict(status='FROZEN_BEFORE_ANY_NEW_PACKET',folds=folds,book_pins=books,training='LOO first60% other same-language books for frequency-balanced maps. Natural source windows from last20% held-out book, excluding it entirely from merge counts. One heldout fold per packet chosen by seed offset mod9.',normalization='Byte-identical716 normalized token arrays',source='SHARED source construction, nine reset lengths13/21; independent natural heldout windows for base, motif and BE. Distinct forks,12% edits,tree rejection. Uniform-latent A scorer generalized to A4/5, no B2 fit.',clock=clock('wide_source_freeze')))
 protocol=dict(task=732,namespace=732000000,workers=1,hard_seconds=12600,reserve=1500,stages=dict(saved_theory=2400,controls=2400,pilot=1800,main=3000,wide=2400),source=dict(SHARED='613 POS: pooled9book order5 reset Markov base lengthmax(scaled lengths); copy all bodies; uniform distinct fork children at unchanged clocks1..5;12% independent edits strictly after each opening, uniformly other symbols; motif length3 twice in each of bodies1,2, offsets3,4, starts uniform over scaled legal domains; BE reset-unigram overwrites after every fork; reject until exact opening tree, cap10000.',TAIL='Same original125-character POS construction, motifs placed within original lengths. Each body then appends its own independent reset-context Markov stream to reach k times original length; no post-tail edit or motif overwrite. This implementation draws independent tails before fork/edit/motif/BE draws, so k1 matches SHARED but k2/4 have their own seed-local random stream. Exact uniform A counterpart uses independent uniform tail cells.',keys='613 exactly: F=reader bank,A3; m1; c=.015673386; ordered readers, within-bank shuffle plus independently crossed random matching; transpositions with per-letter no-double rejection100000; deck-label conjugation. WiderA changes A=F only.'),metric='minimum fraction correct across exact Fraction A-maximal set, best single global naming for each class; alltop legal physical reencryption; incomplete unsafe; all attempted denominator.',pilot=dict(packets_per_cell=8,N=9,A=3,k=[1,2,4],arms=['SHARED','TAIL'],cap=300,seed=732100000,power='saved or newk1 rows must include G<98% and G>=98%',forecast='32 per arm k4 at maximum pilot runtime plus16 perarm k2 at maximum pilot runtime must fit3000s; if not, try one lowered cap floor((3000/96)*.8), at least1sec; lowercap incomplete rows count attempted.'),main=dict(k4_per_arm=32,k2_per_arm=16,cap=300,seed=732200000,threshold='smallest s with exact inclusive binomial tail under p3/4 strictly<1/20; n32s29'),wide=dict(N=[7,9],A=[4,5],per_cell=4,maximum=16,cap=300,seed=732400000,report_only=True),prose=dict(models=[1,2,3],alpha='1/2',shape='published all9shared2,groups fork5,9,20,24',target_windows=256,minimum_per_book=32,seed=732500000,source='Natural heldout contiguous windows sampled within same24prefix group; three windows share24, two groups share20 for678, body4 shares9 with678, body3/5 share5 withgroup4678. Groups may be independently sampled conditioned on shared exact prefix. All9same2. Root posterior computed on latent shared-prefix trie once, not9 independent copies. Order k trained first60% other same-language books; last20%heldout windows; unique positions where possible; no machine output.'),verdicts=['FAILED_CONTROL','ENUMERATOR_LIMITED','GATE_SAFE_AT_LENGTH','GATE_SAFE_ONE_ARM','TIES_WIDEN','SOLVER_COST','NONE'],solver_cost='If neither threshold met and more than half unsafe rows are incomplete',exposure='All716 and613 readings/results exposed, including saved ties and scalar win counts; hypothesis posthoc. All packets permanently ineligible gate evidence; no rung or Eye authorization.',input_pins=digest(ROOT/'AUTHENTICATION.json'),controls=digest(ROOT/'CONTROL_CHECKLIST.json'),code_pins={p.name:digest(p) for p in ROOT.iterdir() if p.suffix in ('.py','.cpp')},binary_pin=digest(ROOT/'generated/enumerate732'),model_pin=digest(ROOT/'generated/language_model.json'),checkpoint=clock('protocol_before_new_packets'))
 save('PROTOCOL.json',protocol)
 try:priority=dict(nice=os.nice(10),workers=1)
 except PermissionError:priority=dict(nice='sandbox denied own process priority adjustment',workers=1)
 save('PRIORITY.json',priority)

def pilot():
 assert read('CONTROL_CHECKLIST.json')['status']=='PASS';assert not (ROOT/'PILOT_ROWS.json').exists();clock('stage3_pilot_before');rows=[];tag=732100000
 for k in (1,2,4):
  for arm in ('SHARED','TAIL'):
   for rep in range(8):
    rows.append(run_case(tag,9,3,k,arm,'pilot'));tag+=1;save('PILOT_ROWS.json',dict(rows=rows))
 rs=read('SAVED_ROWS.json')['rows']+[r for r in rows if r['k']==1];power=any(F(r['G'])<F(49,50) for r in rs if r['G']) and any(F(r['G'])>=F(49,50) for r in rs if r['G'])
 assert power
 summary={f'{arm}_k{k}':summarize([r for r in rows if r['arm']==arm and r['k']==k]) for k in (1,2,4) for arm in ('SHARED','TAIL')}
 k4max=max(r['runtime'] for r in rows if r['k']==4);k2max=max(r['runtime'] for r in rows if r['k']==2);cost=64*k4max+32*k2max
 cap=300 if cost<=3000 else 25
 save('STAGE3.json',dict(status='PASS',summary=summary,power_check=power,main_forecast_seconds=cost,main_cap=cap,lower_cap_reason=None if cap==300 else 'single lower cap25sec;64k4+32k2<=2400 native seconds with600sec scoring margin',k4_legal=all(r['source_attempts']<10000 for r in rows if r['k']==4),checkpoint=clock('stage3_complete')))

def main():
 clock('stage4_main_before');rows=[];tag=732200000;start=time.monotonic();cap=read('STAGE3.json')['main_cap']
 # Interleave arms so a stage cutoff cannot hide an unattempted arm.
 for k,num in [(4,32),(2,16)]:
  for rep in range(num):
   for arm in ('SHARED','TAIL'):
    if time.monotonic()-start>3000-cap-10:break
    rows.append(run_case(tag,9,3,k,arm,'main',cap));tag+=1;save('MAIN_ROWS.json',dict(rows=rows))
   else:continue
   break
  else:continue
  break
 summary={f'{arm}_k{k}':summarize([r for r in rows if r['arm']==arm and r['k']==k]) for k in (4,2) for arm in ('SHARED','TAIL')}
 d=dict(control=True,arms={arm:summary[f'{arm}_k4'] for arm in ('SHARED','TAIL')})
 save('STAGE4.json',dict(status='PASS',summary=summary,verdict_data=d,verdict=verdict(d),checkpoint=clock('stage4_complete')))

def wide():
 clock('stage5_wide_before');rows=[];tag=732400000;start=time.monotonic()
 for rep in range(4):
  for n,A in [(7,4),(7,5),(9,4),(9,5)]:
   if time.monotonic()-start>2100-300:break
   rows.append(run_case(tag,n,A,1,'SHARED','wide',300,True));tag+=1;save('WIDE_ROWS.json',dict(rows=rows))
  else:continue
  break
 summary={f'N{n}_A{A}':summarize([r for r in rows if r['N']==n and r['A']==A]) for n in (7,9) for A in (4,5)}
 save('STAGE5_WIDE.json',dict(status='REPORT_ONLY',summary=summary,checkpoint=clock('wide_complete')))

if __name__=='__main__':globals()[sys.argv[1]]()
