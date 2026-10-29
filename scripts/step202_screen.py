import collections,datetime,hashlib,json,pathlib,sys,time
from scipy.stats import beta
import step202_counter as d
P=pathlib.Path('results/self_window_complete_screen_20261029'); G=P/'generated'; START=datetime.datetime.fromisoformat('2026-10-29T16:55:47+00:00')
def checkpoint(stage):
 now=datetime.datetime.now(datetime.timezone.utc); seconds=(now-START).total_seconds(); assert seconds<9600,('delivery reserve reached',seconds)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':now.isoformat(),'awake_seconds':seconds})+'\n')
def grade(x,w):
 b,lag,i,j,n,strength,eq,linked=w; a=x['pt'][b]; matches=sum(a[i+k]==a[j+k] for k in range(n)); events=x.get('baseline_events',x.get('events'))
 prov=None
 if isinstance(events,list):
  covered=set()
  for e in events:
   for f in events:
    if e is f or e.get('phrase')!=f.get('phrase') or e.get('body')!=b or f.get('body')!=b:continue
    for k in range(n):
     if e.get('at',-100)<=i+k<e.get('at',-100)+len(e.get('tokens',[])) and f.get('at',-100)<=j+k<f.get('at',-100)+len(f.get('tokens',[])) and i+k-e['at']==j+k-f['at']:covered.add(k)
  prov=len(covered)
 return {'body':b,'lag':lag,'start':i,'other_start':j,'length':n,'strength':strength,'literal':eq,'linked':linked,'class':'wholly' if linked==0 else 'fully' if linked==n else 'partly','equal':matches,'exact':matches==n,'baseline_provenance_aligned_positions':prov}
def score(row):
 x=row['packet']; b=x['S']; assert len(b)==len(x['pt'])==9 and all(len(a)==len(t) for a,t in zip(b,x['pt'])) and all(0<=v<83 for a in b for v in a)
 cuts=d.cuts_for(b); hits=[grade(x,w) for w in d.fast_scan(b,cuts)]; qualifying=[w for w in hits if w['class']=='wholly' and w['length']>=26]; return {'cohort':row['cohort'],'line':row['line'],'trial':x['trial'],'stage':x['stage'],'language':x['language'],'source_hash':x['source_hash'],'key_hash':x['key_hash'],'book':x['book'],'opportunities':sum(max(0,len(a)-cut-lag-25) for a,cut in zip(b,cuts) for lag in range(1,len(a))),'fixed_opportunities':max(0,len(b[0])-cuts[0]-28-25),'windows':hits,'any':bool(qualifying),'fixed':any(w['body']==0 and w['lag']==28 for w in qualifying)}
def interval(k,n):return [0 if k==0 else float(beta.ppf(.025,k,n-k+1)),1 if k==n else float(beta.ppf(.975,k+1,n-k))]
def aggregate(rows):
 out={}
 for cohort in ['TB3','TB6','141','O3','Q4','TS4']:
  for lang in ['all','en','fi']:
   rr=[r for r in rows if r['cohort']==cohort and (lang=='all' or r['language']==lang)]; h=[w for r in rr for w in r['windows']]; q=[w for w in h if w['class']=='wholly' and w['length']>=26]; n=len(rr); a=sum(r['any'] for r in rr); f=sum(r['fixed'] for r in rr)
   out[cohort+'_'+lang]={'n':n,'opportunities':sum(r['opportunities'] for r in rr),'fixed_opportunities':sum(r['fixed_opportunities'] for r in rr),'any':a,'any_ci95':interval(a,n),'fixed':f,'fixed_ci95':interval(f,n),'classes':dict(collections.Counter(w['class'] for w in h)),'qualified_windows':len(q),'max_span':max((w['length'] for w in q),default=None),'max_strength':max((w['strength'] for w in q),default=None),'exact_windows':sum(w['exact'] for w in q),'aligned_equal':sum(w['equal'] for w in q),'aligned_total':sum(w['length'] for w in q),'positive_packets_with_exact_window':sum(any(w['exact'] and w['class']=='wholly' and w['length']>=26 for w in r['windows']) for r in rr),'provenance_known_windows':sum(w['baseline_provenance_aligned_positions'] is not None for w in q),'provenance_overlap_windows':sum((w['baseline_provenance_aligned_positions'] or 0)>0 for w in q)}
 return out
if __name__=='__main__':
 old=pathlib.Path('results/self_window_encoder_screen_20261029');rows=[json.loads(s) for s in (old/'generated/selected.jsonl').open()]
 mode=sys.argv[1]
 if mode=='rehearsal':
  import step202_direct as direct
  neg=score(rows[0]);assert sorted(tuple(w[k] for k in ('body','lag','start','other_start','length','strength','literal','linked')) for w in neg['windows'])==direct.run(rows[0]['packet']['S'])
  p=[i*3%83 for i in range(23)]+[3,6,9];a=[(i*17+2)%83 for i in range(100)];a[25:51]=p;a[60:86]=[(x+30)%83 for x in p]; body=[a]+[[] for _ in range(8)]; mock={'cohort':'TB3','line':0,'packet':{'S':body,'pt':body,'trial':0,'stage':'confirm','language':'en','source_hash':'rehearsal','key_hash':'rehearsal','book':'synthetic'}};pos=score(mock);assert pos['any'];assert sorted(tuple(w[k] for k in ('body','lag','start','other_start','length','strength','literal','linked')) for w in pos['windows'])==direct.run(body)
  ag=aggregate([neg,pos]);assert ag['TB3_all']['n']==2 and ag['TB3_all']['any']>=1
  result={'positive':pos['any'],'negative':not neg['any'],'direct_agreement':True,'aggregation':True,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}; (P/'REHEARSAL.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
 elif mode=='census':
  barrier=json.loads((P/'BARRIER.json').read_text());assert barrier['pass'];from step202_finalize import verify;verify(json.loads((P/'CODE_SEAL.json').read_text())['pins']);checkpoint('census_before');t=time.monotonic()
  with (G/'counts.jsonl').open('x') as f:
   for i,r in enumerate(rows):
    f.write(json.dumps(score(r),separators=(',',':'))+'\n')
    if (i+1)%128==0: f.flush();checkpoint('census_'+str(i+1));print('scored',i+1,'seconds',round(time.monotonic()-t,1),flush=True)
  data=[json.loads(s) for s in (G/'counts.jsonl').open()];(P/'AGGREGATES.json').write_text(json.dumps(aggregate(data),indent=2)+'\n');checkpoint('census_after')
