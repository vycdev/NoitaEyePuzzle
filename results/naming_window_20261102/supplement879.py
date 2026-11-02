from common879 import *

def run():
 checkpoint('supplement_before');data={}
 # Exactly the same cells/definitions, no new threshold or label.
 for stage in ['pilotA','pilotB','grid','confirmation']:
  by=collections.defaultdict(list)
  for pth in sorted((G/stage).glob('part*/rows.jsonl')):
   for r in lines(pth):by[r['id']].append(r)
  summary={}
  for a,rows in by.items():
   def bins_rest(r):
    b=r['bins'];return b[1]>=8 and b[2]<=24 and b[3]>=28 and b[4]<=24
   summary[a]=dict(n=len(rows),bin1_pass=sum(r['bins'][0]<=6 for r in rows),S2_band=sum(45<=r['S2']<=95 for r in rows),only_bin1_failure=sum(45<=r['S2']<=95 and bins_rest(r)and r['bins'][0]>6 for r in rows),only_S2_failure=sum(bins_rest(r)and r['bins'][0]<=6 and not 45<=r['S2']<=95 for r in rows))
  if stage=='pilotA':
   pairs={}
   for F in [0,1]:
    for R in ['K','W']:
     for text in ['SB3L','FSL']:
      aa={r['trial']:r for r in by[f'A{F}{R}0_'+text]};bb={r['trial']:r for r in by[f'A{F}{R}1_'+text]}
      pairs[f'A{F}{R}_'+text]=dict(paired=len(aa),N0_bin1_fail_N1_bin1_pass=sum(x['bins'][0]>6 and bb[t]['bins'][0]<=6 for t,x in aa.items()),N0_only_bin1_fail_N1_LATE5=sum(45<=x['S2']<=95 and bins_rest(x)and x['bins'][0]>6 and bb[t]['LATE5']for t,x in aa.items()))
   data['naming_pairs']=pairs
  data[stage]=summary
 write(D/'FIRST_BIN_DIAGNOSTIC.json',data)
 c=list(lines(D/'CLOCK.jsonl'));start=datetime.datetime.fromisoformat(read(D/'MAIN_START.json')['utc']);ends=[datetime.datetime.fromisoformat(x['utc'])for x in c if x['stage'].startswith('confirmation_complete_')];main_s=(max(ends)-start).total_seconds();assert main_s<2700
 write(D/'TIMING.json',dict(start_utc=START.isoformat(),combined_main_s=main_s,limit_s=2700,Part_A_main='NOT_RUN_UNPOWERED:W_NEEDED alternative power.64 below.80',awake_s=elapsed(),main_rows={st:sum(1 for pth in(G/st).glob('part*/rows.jsonl')for r in lines(pth))for st in ['grid','confirmation']},clock='UTC elapsed fully charged awake;never-sleeping Mac;two single-thread workers at most'))
 from source879 import T,_reads
 books=[dict(book=b['book'],language=b['language'],alphabet=b['alphabet'])for b in T.S.books()]
 write(D/'SOURCE_CONFIG.json',dict(books=books,rotation='759 book_for:index parity EN/FI;within-language(index//2)%number of books',source_draws='Source no24 rejection retains book index and advances fresh trial;no outcome-based selection',prefix_tree='Existing historical synthetic source, not Eye input',raw_eye_reads=0))
 write(D/'SOURCE_IMPORTS_FINAL.json',dict(reads=sorted(_reads),raw_eye_reads=0,raw_eye_hashes=0))
 checkpoint('supplement_complete',combined_main_s=main_s)
if __name__=='__main__':run()
