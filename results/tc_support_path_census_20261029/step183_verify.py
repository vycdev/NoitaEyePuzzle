import json,sys,itertools,time,datetime
from pathlib import Path
import step183 as main
P=Path(__file__).resolve().parent
def clock(s):
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=s,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),monotonic=time.monotonic()))+'\n')
def verify():
 clock('independent_verify_start');groups,scores=main.inputs();packets=chars=positions=returns=0
 for co,g in zip((121,141),groups):
  for x in g:
   k=x['key'];actions=k['actions'];read=k['read'];n=83; inverse=[]
   for action in actions:
    inv=[0]*n
    for site,dest in enumerate(action):inv[dest]=site
    inverse.append(inv)
   rebuilt=[]
   for word,ct in zip(x['pt'],x['S']):
    pos=[0]*n
    for site,label in enumerate(k['deck']):pos[label]=site
    reader_to_letter={site:a for a,site in enumerate(read)};out=[]
    for a,y in zip(word,ct):
     assert reader_to_letter[pos[y]]==a
     label=next(z for z in range(n) if pos[z]==read[a]);assert label==y;out.append(label)
     pos=[inverse[a][site] for site in pos];chars+=1
    rebuilt.append(out)
   counts=[0]*64;op=[0]*64
   for i,j in itertools.combinations(range(9),2):
    left,right=rebuilt[i],rebuilt[j];fork=next(t for t,(a,b) in enumerate(zip(left,right)) if a!=b)
    for lag in range(1,65):
     t=fork+lag
     if t>=min(len(left),len(right)):break
     hit=left[t]==right[t];counts[lag-1]+=hit;op[lag-1]+=1;positions+=1;returns+=hit
   score=scores[co,x['trial']];assert counts==score['lag_counts'] and op==score['opportunities'];packets+=1
  clock('independent_verify_'+str(co))
 s=json.loads((P/'SUMMARY.json').read_text());assert (packets,chars,positions,returns)==(s['packets'],s['characters'],s['positions'],s['returns'])
 # independently enumerate shared words and label-to-site traces for the biased toy law
 acts=[[1,2,0,3],[0,2,1,3]];reads=[0,0];deck0=[0,1,2,3];deck1=[1,0,2,3]
 curve,plateau,comp=main.law(__import__('numpy').array(deck1),__import__('numpy').array(acts),__import__('numpy').array(reads));words=0
 for length in range(1,6):
  hits=0
  for w in itertools.product(range(2),repeat=length):
   dl=deck0[:];dr=deck1[:]
   for letter in w[:-1]:dl=[dl[z] for z in acts[letter]];dr=[dr[z] for z in acts[letter]]
   hits+=dl[reads[w[-1]]]==dr[reads[w[-1]]];words+=1
  assert abs(hits/2**length-curve[length-1])<1e-12
 main.save('VALIDATION.json',dict(status='PASS',independent_label_to_site_packets=packets,characters=chars,lag_positions=positions,lag_returns=returns,independent_short_words=words,selected_trajectory_checks=s['selected_trajectory_checks'],prior_first_forks=s['prior_rows_matched']));clock('independent_verify_checkpoint')
if __name__=='__main__':verify()
