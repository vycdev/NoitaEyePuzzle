import census614 as c
import json,time,sys,collections,pathlib
P={'598':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane12/results/lf4_k0_corner_rate_precision_20261030/generated/main'),'597':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane7/results/qt_locked_cells_independent_replication_20261030/generated/main')}
def load(study):
 p=P[study];pack=c.readlines(p/'packets.jsonl'); scores=c.readlines(p/'scores.jsonl') if study=='598' else json.load(open(p/'scores.json'));jobs=json.load(open(p/'jobs.json'))
 assert len(pack)==len(scores)==(512 if study=='598' else 320)
 by={(r['trial'],r['id']):r for r in scores};assert len(by)==len(pack)
 groups=collections.defaultdict(list)
 for q in pack:
  assert q['stage']=='main' and not q['control'];q['study']=study;groups[q['trial']].append(q)
 arms={'K0','LF4_TC6'} if study=='598' else {'K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3'}
 assert len(groups)==(256 if study=='598' else 64) and all({q['id'] for q in group}==arms for group in groups.values())
 if study=='598':assert {(x['trial'],x['id']) for x in jobs}==set(by) and all(x['stage']=='main' for x in jobs)
 else:assert jobs['stage']=='main' and set(jobs['trials'])==set(groups) and len(jobs['trials'])==len(groups)
 for group in groups.values():
  assert len({q['source_hash'] for q in group})==1
  assert all(q['key'][k]==group[0]['key'][k] for q in group for k in ('deck','read','S'))
 assert collections.Counter(group[0]['language'] for group in groups.values())==({'en':128,'fi':128} if study=='598' else {'en':32,'fi':32})
 return groups,by
def compare(r,s):
 for a,b in [('support','triangle_agreements'),('conflicts','triangle_failures'),('passages','passages'),('extras','extras'),('offset','max_offsets'),('noncommuting','noncommuting'),('S2','S2'),('lag','lag_counts'),('opportunities','opportunities')]:
  assert r[a]==s[b],(r['study'],r['trial'],r['id'],a,r[a],s[b])
 assert (r['closures']>=69)==(s['closures']>=69) and s.get('closure_status')!='UNKNOWN'
 for k,sk in [('triangle','triangle_agreements'),('six','six_joint')]:
  if k=='triangle':assert c.decide(r,25)[k]==s['hits'][sk]
  elif sk in s:assert c.decide(r,25)[k]==s[sk]
 if 'five_joint' in s:assert c.decide(r,25)['joint']==s['five_joint']
 if 'group_corner' in s:assert c.decide(r,25)['corner6']==s['group_corner']
def execute(mode):
 start=time.monotonic();c.clock(mode+'_start'); out=[]; counts={}
 for study in ('598','597'):
  groups,scores=load(study); selected=list(groups)
  if mode=='pilot':selected=[next(t for t,g in groups.items() if g[0]['language']==l) for l in ('en','fi')]
  for t in selected:
   for q in groups[t]:
    r=c.measure(q);compare(r,scores[t,q['id']]);out.append(r)
    if mode=='pilot':
     for pt,ct in zip(q['pt'],q['S']):assert c.codec(q['key'],pt)==ct and c.codec(q['key'],ct,True)==pt
  counts[study]=len(selected)
 elapsed=time.monotonic()-start
 if mode=='pilot':
  # Cost upper bound uses largest observed study average for both populations and repeats full validation.
  projection=2*elapsed*max(256/2,64/2)+1200
  c.dump(c.D/'PILOT.json',{'status':'PASS' if projection<5400 else 'UNPOWERED_RUNTIME','seconds':elapsed,'conservative_doubled_seconds_with_20min':projection,'groups':counts,'carriers':len(out),'physical_encode_decode':len(out),'threshold_25_historical_agreement':True})
  assert projection<5400
 else:
  c.dump(c.G/'ROWS.json',out);c.render(out,c.D); c.dump(c.D/'MAIN_CHECKPOINT.json',{'seconds':elapsed,'groups':counts,'carriers':len(out),'historical_agreement':True})
 c.clock(mode+'_complete')
if __name__=='__main__':execute(sys.argv[1])
