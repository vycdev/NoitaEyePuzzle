print('786_CENSUS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base786 import *
from start786 import node
from reduce786 import ev,desc
SOURCES=[dict(id='WP41',law='BASELINE',V=41),dict(id='WF41',law='RECORD_LEMMA_FIELDS',V=41),dict(id='WP82',law='BASELINE',V=82),dict(id='WF82',law='RECORD_LEMMA_FIELDS',V=82),dict(id='LP',law='BASELINE',V=0),dict(id='LF',law='RECORD_LEMMA_FIELDS',V=0)]

def book_index(i):return [0,1,2][(i//2)%3] if i%2==0 else [3,4,5,6,7,8][(i//2)%6]
def trial_for(base,i,attempt=0):
 t=base+i*4096;t+=(book_index(i)-t%9)%9;return t+attempt*9

def separate_source_check(q):
 assert list(map(len,q['pt']))==L
 A=q['A'];assert all(isinstance(a,int) and 0<=a<A for p in q['pt'] for a in p)
 prefix=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20];z=0
 for i,j in itertools.combinations(range(9),2):
  f=prefix[z];z+=1;assert q['pt'][i][:f]==q['pt'][j][:f] and q['pt'][i][f]!=q['pt'][j][f]
 # This sliding-slice implementation is separate from ties()'s run counter.
 return not any(q["pt"][i][t:t+24]==q["pt"][j][t:t+24] for k,(i,j) in enumerate(itertools.combinations(range(9),2)) for t in range(prefix[k]+1,min(L[i],L[j])-23))

def run():
 clock('stage2_census_before');assert state()['controls_done'];counts={v['id']:dict(accepted=0,attempts=0,failures=0,language=collections.Counter()) for v in SOURCES};seen=[];f=(G/'source_census.jsonl').open('w');out=(G/'source_census_rows.jsonl').open('w')
 for begin in range(0,2048,64):
  pending={i:{v['id']:v for v in SOURCES} for i in range(begin,begin+64)};attempt={i:0 for i in pending}
  while pending:
   jobs=[dict(trial=trial_for(806000000,i,attempt[i]),index=i,sources=list(v.values())) for i,v in sorted(pending.items())];path=node('sources',jobs,f'census_{begin}_{max(attempt.values())}')
   for obj in rows(path):
    i=obj['index'];done=[]
    for id,s in obj['sources'].items():
     c=counts[id];c['attempts']+=1;tp=ties(s['pt']);assert tp['no24']==separate_source_check(s)
     if not tp['no24']:c['failures']+=1;continue
     c['accepted']+=1;c['language'][s['language']]+=1;f.write(canon(dict(cell=id,index=i,source=s,object_hash=digest(s)))+'\n');r=dict(cell=id,index=i,trial=s['trial'],book=s['book'],language=s['language'],source_hash=digest(s['pt']),ties=tp,s0=census(s['pt'],0),s3=census(s['pt'],3));out.write(canon(r)+'\n');done.append(id)
    for id in done:del pending[i][id]
    if not pending[i]:del pending[i]
    else:attempt[i]+=1
   beat()
  f.flush();out.flush();clock('stage2_census_chunk',accepted_per_cell=begin+64)
 f.close();out.close();v=list(rows(G/'source_census_rows.jsonl'));summary={}
 for id in counts:
  summary[id]={}
  for lang in ['all','en','fi']:
   x=[r for r in v if r['cell']==id and (lang=='all' or r['language']==lang)];g={}
   for settle,shift in [(0,(20,5)),(3,(22,7))]:
    def flag(r):p=r['s'+str(settle)];return p['M']>=12 and p['largest']<=5 and 327<=p['R']+shift[0]<=399 and 100<=p['J']+shift[1]<=122
    g['s'+str(settle)]=dict(A=ev(sum(flag(r) for r in x),len(x)),scalar={k:desc([r['s'+str(settle)][k] for r in x]) for k in ['M','largest','R','J']})
   summary[id][lang]=dict(n=len(x),**g)
 for c in counts.values():c['failure_rate']=c['failures']/c['attempts'];c['language']=dict(c['language'])
 shape={}
 from scipy.stats import fisher_exact
 for V in [41,82]:
  a=summary['WP'+str(V)]['all']['s0']['A'];b=summary['LP']['all']['s0']['A'];p=float(fisher_exact([[a['k'],a['n']-a['k']],[b['k'],b['n']-b['k']]],alternative='greater').pvalue);shape[str(V)]=dict(label='SHAPE_GAIN' if p<.002 else 'SHAPE_NONE',p=p,word=a,letter=b)
 save('SOURCE_CENSUS.json',dict(cells=summary,counts=counts,shape=shape,global_failure_limit=None,source_rows=len(v)));checkpoint('stage2_census',status='DONE',rows=len(v),counts=counts)
if __name__=='__main__':run()
