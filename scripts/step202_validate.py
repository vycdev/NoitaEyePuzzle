import collections,datetime,json,pathlib,time
import step202_direct as direct
P=pathlib.Path('results/self_window_complete_screen_20261029');G=P/'generated';old=pathlib.Path('results/self_window_encoder_screen_20261029');
def check(rows,scores,indices,positive):
 t=time.monotonic()
 for z,i in enumerate(indices):
  got=direct.run(rows[i]['packet']['S']); expected=sorted(tuple(w[k] for k in ('body','lag','start','other_start','length','strength','literal','linked')) for w in scores[i]['windows']);assert got==expected,('scan mismatch',i,got,expected)
  if i in positive:
   p=rows[i]['packet']
   for w in scores[i]['windows']:
    a=p['pt'][w['body']];i0=w['start'];j0=w['other_start'];n=w['length'];equal=sum(x==y for x,y in zip(a[i0:i0+n],a[j0:j0+n]));assert equal==w['equal'] and (equal==n)==w['exact']
    events=p.get('baseline_events',p.get('events')); result=None
    if isinstance(events,list):
     result=0
     for k in range(n):
      pairs=[(e.get('phrase'),i0+k-e.get('at',-100)) for e in events if e.get('body')==w['body'] and 0<=i0+k-e.get('at',-100)<len(e.get('tokens',[]))]
      others=[(e.get('phrase'),j0+k-e.get('at',-100)) for e in events if e.get('body')==w['body'] and 0<=j0+k-e.get('at',-100)<len(e.get('tokens',[]))]
      result+=any(x==y and any(e is not f and e.get('phrase')==x[0] and f.get('phrase')==y[0] and e.get('body')==w['body'] and f.get('body')==w['body'] and i0+k-e.get('at',-100)==x[1] and j0+k-f.get('at',-100)==y[1] for e in events for f in events) for x in pairs for y in others)
    assert result==w['baseline_provenance_aligned_positions'],('provenance',i,w,result)
  if (z+1)%16==0:print('validated',z+1,'of',len(indices),'seconds',round(time.monotonic()-t),flush=True)
 return time.monotonic()-t
if __name__=='__main__':
 import sys
 rows=[json.loads(s) for s in (old/'generated/selected.jsonl').open()]
 if sys.argv[1]=='rehearsal':
  import step202_screen as screen
  p=[i*3%83 for i in range(23)]+[3,6,9];a=[(i*17+2)%83 for i in range(100)];a[25:51]=p;a[60:86]=[(x+30)%83 for x in p];body=[a]+[[] for _ in range(8)]
  mock={'cohort':'TB3','line':0,'packet':{'S':body,'pt':body,'trial':0,'stage':'confirm','language':'en','source_hash':'rehearsal','key_hash':'rehearsal','book':'synthetic','baseline_events':[{'phrase':'A','body':0,'at':25,'tokens':p},{'phrase':'A','body':0,'at':60,'tokens':p}]}}
  sample=[rows[0],mock];scores=[screen.score(r) for r in sample];assert not scores[0]['any'] and scores[1]['any'];assert any(w['baseline_provenance_aligned_positions']>0 for w in scores[1]['windows']);seconds=check(sample,scores,[0,1],[1]);(P/'VALIDATOR_REHEARSAL.json').write_text(json.dumps({'pass':True,'positive_and_negative':True,'provenance_checked':True,'seconds':seconds},indent=2)+'\n');print('validator rehearsal passed');sys.exit()
 scores=[json.loads(s) for s in (G/'counts.jsonl').open()];assert len(rows)==len(scores)==768
 quota={k:16 for k in ['TB3','TB6','141','O3','Q4','TS4']};neg=[];positive=[]
 for i,x in enumerate(scores):
  if x['any']:positive.append(i)
  elif quota[x['cohort']]:neg.append(i);quota[x['cohort']]-=1
 indices=sorted(set(positive+neg));codecs=sorted(set(positive+[j for k in range(6) for j in (k*128,k*128+1)]));(G/'validation_selection.json').write_text(json.dumps({'positive':positive,'negative':neg,'codec':codecs,'remaining_quota':quota},indent=2)+'\n')
 seconds=check(rows,scores,indices,positive)
 (P/'VALIDATION.json').write_text(json.dumps({'pass':True,'positive':len(positive),'negative':len(neg),'seconds':seconds,'method':'independent direct predecessor-distance scanner and adjacency BFS rebuilt from cross arrows; independent plaintext/provenance recount','utc':datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2)+'\n')
