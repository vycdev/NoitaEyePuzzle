import json,collections,pathlib,sys,time
import run639 as R
M=R.M

def report(rows):
 books=collections.defaultdict(list);by={}
 for r in rows:books[(r['id'],r['language'],str(r['book']['id']))].append(r);by[r['trial'],r['id']]=r
 groups={' / '.join(k):dict(R.summary(v),AD=R.stats(v),AD_given_J=R.stats([x for x in v if x['J']])) for k,v in sorted(books.items())}
 trials=sorted(t for t,a in by if a=='K0');paired={}
 for k in ('J','R','C'):
  paired[k]={'table_00_01_10_11':[sum((by[t,'K0'][k],by[t,'LF4_TC6'][k])==(a,b) for t in trials) for a,b in ((False,False),(False,True),(True,False),(True,True))]}
 return {'book_groups':groups,'paired_selection':paired}
def main(stage):
 M.clock(stage+'_extra_report_before');r=R.rows(R.G/stage/'rows.jsonl');start=time.monotonic();v=report(r);R.save(stage.upper()+'_BOOKS_AND_PAIRED.json',v);R.save(stage.upper()+'_EXTRA_REPORT_TIMING.json',{'seconds':time.monotonic()-start});M.clock(stage+'_extra_report_checkpoint')
if __name__=='__main__':main(sys.argv[1])
