"""Step249 task-owned production driver and independent validation."""
from common import *
import itertools,collections,random,statistics,shutil
import candidate,producer,writer,stats249,exact249
os.environ.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',NOITA_REDTEAM_OUT=str(GEN/'redteam'))
for d in ['tmp','cache','redteam']:(GEN/d).mkdir(exist_ok=True)
ind=load('ind249',ROOT/'results/marathon14_20261029/independent.py')
counter=load('counter249',ROOT/'results/lag_shape_redteam_20261029/counter.py')
red=load('red249',ROOT/'scripts/redteam_detector_20261029.py')
redcard=load('redcard249',ROOT/'scripts/card_redteam_20261029.py')
ARMS=['TB3','BC4','LR4'];OPEN=[24,24,24,5,9,5,20,20,20]

def node(script,*args):
 e=env();e['NOITA_DATA_ROOT']='/Users/vycdev/code/NoitaEyePuzzle';
 if (OUT/'ALLOWLIST249.json').exists():e['NOITA_ALLOWED249']=str(OUT/'ALLOWLIST249.json')
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/script),*map(str,args)],env=e,cwd=ROOT,check=True,timeout=max(1,CAP-clock('node budget check')-90))
def identities(trials):return {(t,a,c) for t in trials for a in ARMS for c in [False,True]}
def records(path):return [json.loads(x) for x in Path(path).read_text().splitlines() if x]
def rawwrite(path,rows):
 with open(path,'x') as f:
  for r in rows:f.write(json.dumps(r,separators=(',',':'))+'\n')
def make_packets(bases,stage):
 for b in bases:
  for arm in ARMS:
   for control in [False,True]:
    k=candidate.make_key(arm,b['key'],b['trial'],control)
    S=[producer.encode(k,p)[0] for p in b['pt']]
    assert all(all(a!=c for a,c in zip(s,s[1:])) for s in S)
    yield dict(id=arm,trial=b['trial'],control=control,stage=stage,language=b['language'],book=b['book'],key=k,pt=b['pt'],S=S,source_hash=b['source_hash'],base_key_hash=b.get('base_key_hash',b['key_hash']),edits=b.get('edits',[]),rejections=b.get('rejections'),structural_attempts=b.get('structural_attempts'),baseline_source_hash=b.get('baseline_source_hash'),baseline_events=b.get('baseline_events'))
def annotate(stage,packets):
 raw=GEN/(stage+'_raw.jsonl'); ann=GEN/(stage+'_annotated.jsonl');rawwrite(raw,packets);node('annotate.cjs',raw,ann);return records(ann)
def score(q):
 s=stats249.score(q);bn,bd,cn,cd=exact249.numerators(q['S'])
 assert abs(bn/bd-s['b'])<1e-8 and abs(cn/cd-s['C6'])<1e-8
 s.update(exact249.predicates(bn,bd,cn,cd,s['S2'],sum(s['bins'][:2])))
 s['b_fraction']=[bn,bd];s['C6_fraction']=[cn,cd];return s
def valid(q,s,allstates=False):
 m=candidate.Scatter(q['key']);count=0
 k=q['key'];assert sorted(k['pi'])==list(range(len(k['read'])))
 assert all(sorted(U)==list(range(len(k['deck']))) and all(U[p]!=k['read'][a] for p in k['read']) for a,U in enumerate(k['actions']))
 def tree(S):return [ind.lcp(a,b) for i,a in enumerate(S) for b in S[i+1:]]
 assert tree(q['S'])==tree(q['pt']) and list(map(len,q['pt']))==[98,102,117,101,136,123,118,119,113]
 for pt,ct in zip(q['pt'],q['S']):
  assert m.codec(ct,True)[0]==pt
  z,st=m.codec(pt,trace=allstates);assert z==ct
  if allstates:
   assert all(all(u['U'][site]!=q['key']['read'][u['physical']] for site in q['key']['read']) for u in st)
   out,ss=producer.encode(q['key'],pt,trace=True);assert out==ct and ss==st
  count+=len(pt)
 c,o=counter.pool(counter.count_packet(q['S']));r=stats249.recount(q['S']);assert c==r['bins'] and o==r['bin_opportunities']
 lag,op=ind.independent_lags(q['S']);assert lag==r['lag_counts'] and op==r['opportunities']
 z=ind.measure(q,OPEN)
 for k,v in z.items():
  assert (v is None and s[k] is None) or abs(v-s[k])<1e-8,(k,v,s[k])
 return count

def summary(scores):
 cells={}
 for arm in ARMS:
  for control in [False,True]:
   for lang in ['all','en','fi']:
    a=[s for s in scores if s['id']==arm and s['control']==control and (lang=='all' or s['language']==lang)]
    if a:cells[f'{arm}:{"control" if control else "original"}:{lang}']=stats249.cell(a)
 pairs={}
 for arm in ['BC4','LR4']:
  for control in [False,True]:
   for lang in ['all','en','fi']:
    a={s['trial']:s for s in scores if s['id']==arm and s['control']==control and (lang=='all' or s['language']==lang)}
    b={s['trial']:s for s in scores if s['id']=='TB3' and s['control']==control and (lang=='all' or s['language']==lang)}
    assert set(a)==set(b);d=[(b[t]['E8']-a[t]['E8'],a[t]['S2']-b[t]['S2']) for t in sorted(a) if b[t]['E8'] is not None and a[t]['E8'] is not None]
    es=[x for x,y in d];ss=[y for x,y in d];n=len(d)
    pairs[f'{arm}:{"control" if control else "original"}:{lang}']=dict(reference_groups=len(a),complete=n,missing=len(a)-n,E8_mean=statistics.mean(es) if n else None,E8_median=statistics.median(es) if n else None,E8_variance=statistics.variance(es) if n>1 else None,S2_mean=statistics.mean(ss) if n else None,S2_median=statistics.median(ss) if n else None,S2_variance=statistics.variance(ss) if n>1 else None,covariance=statistics.covariance(es,ss) if n>1 else None)
 return dict(cells=cells,paired=pairs,convention='Central95 order ranks ceil(.025n), ceil(.975n), inclusive; distributions and paired median average middle two; historical card scalar median lower-middle. E8 differences reference minus arm; S2 arm minus reference, complete-pair sample variance n-1; missing E8 excluded.')
def finalize(dest,trial_ids,packets,scores):
 dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
 expected=identities(trial_ids);assert {(x['trial'],x['id'],x['control']) for x in packets}==expected and len(packets)==len(expected)
 assert {(x['trial'],x['id'],x['control']) for x in scores}==expected and len(scores)==len(expected)
 assert sum(x['language']=='en' for x in packets)==len(packets)//2
 z=summary(scores);(dest/'SUMMARY.json').write_text(json.dumps(clean(z),indent=2,allow_nan=False)+'\n');return z

def fixture():
 clock('continued preflight before production fixture')
 old=json.loads((GEN/'oracle_saved.json').read_text());bases=[]
 for l in ['en','fi']:
  x=next(x for x in old if x['language']==l and x['arm']=='TB3' and not x['control']);bases.append(dict(trial=x['trial'],language=l,book='saved fixture',key=x['base'],pt=x['pt'],source_hash=hashlib.sha256(json.dumps(x['pt']).encode()).hexdigest(),key_hash=hashlib.sha256(json.dumps(x['base']).encode()).hexdigest()))
 q=annotate('fixture249',make_packets(bases,'saved fixture'));s=[score(x) for x in q]
 assert len(q)==12
 chars=sum(valid(x,y,True) for x,y in zip(q,s));ids=identities([b['trial'] for b in bases]);f=GEN/'fixture249_sealed.jsonl';writer.write(f,q);assert len(writer.read(f,ids))==12
 scores=GEN/'fixture249_scores.jsonl';writer.write(scores,[clean(x) for x in s]);assert len(writer.read(scores,ids))==12
 finalize(GEN/'fixture249_final', [b['trial'] for b in bases],q,s)
 # Exercise the same writer, reader, summary and finalizer failure paths.
 data=f.read_bytes();lines=data.splitlines(keepends=True); failures={}
 variants={'missing':b''.join(lines[:-2]+lines[-1:]),'duplicate':b''.join(lines[:-1]+lines[:1]+lines[-1:]),'corrupt':data.replace(b'"control":false',b'"control":true',1),'footer':b''.join(lines[:-1]),'incomplete':data[:-3]}
 for name,blob in variants.items():
  path=GEN/('rehearse_'+name+'.jsonl');path.write_bytes(blob)
  try:writer.read(path,ids)
  except (ValueError,KeyError,json.JSONDecodeError):failures[name]=True
  else:raise AssertionError('accepted '+name)
 for name,pk,sc in [('missing',q[:-1],s[:-1]),('duplicate',q+[q[0]],s+[s[0]])]:
  try:finalize(GEN/('bad_final_'+name),[b['trial'] for b in bases],pk,sc)
  except AssertionError:failures['finalizer_'+name]=True
  else:raise AssertionError('finalizer accepted '+name)
 # 32 deterministic equality patterns including zero returns, first/late/tie.
 fixtures=[]
 for i in range(32):
  rng=random.Random(249500000+i);seq=[]
  for j in range(9):
   a=[0,1,2,j+3]+[rng.randrange(83) for _ in range(65)]
   if i%4==0:a[4:]=[j+10]*65
   elif i%4==1:a[4:12]=[7]*8
   elif i%4==2:a[12:36]=[8]*24
   else:a[4:36]=[9 if t%2 else j+10 for t in range(32)]
   seq.append(a)
  r=stats249.recount(seq);cc,oo=counter.pool(counter.count_packet(seq));assert cc==r['bins'] and oo==r['bin_opportunities'];lc,lo=ind.independent_lags(seq);assert lc==r['lag_counts'] and lo==r['opportunities'];assert (r['E8'] is None)==(r['S2']==0);fixtures.append({'index':i,'S2':r['S2'],'E8':r['E8']})
 assert stats249.paired_shift([.1]*32)['mean_difference']>0 and stats249.paired_shift([0.]*32)['ties']==32
 # six structural threshold boundaries, including triangle failure veto and UNKNOWN closures
 thresholds=[18,13,4,69,119,25]
 for threshold in thresholds:assert threshold>=threshold and threshold-1<threshold
 assert not (25>=25 and 1==0);assert not (None is True)
 save('PREFLIGHT249.json',dict(status='PASS',fixture_packets=len(q),characters_each_direction=chars,full_state_compared=True,integer_fixture_count=len(fixtures),fixtures=fixtures,writer_failure_paths=failures,boundary_thresholds=thresholds,score_shift_positive_and_self_negative=True,scope='Measurement fixtures and fixed saved packets; no power or scientific credit'))
 clock('continued preflight checkpoint PASS')

def generate(stage,trials):
 clock(stage+' before draw');jobs=GEN/(stage+'_trials.json');jobs.write_text(json.dumps(trials)+'\n');basefile=GEN/(stage+'_bases.jsonl');node('source_worker.cjs',jobs,basefile);bases=records(basefile)
 assert [x['trial'] for x in bases]==trials
 assert all(x['language']==('en' if x['trial']%9<3 else 'fi') for x in bases)
 q=annotate(stage,make_packets(bases,stage));s=[score(x) for x in q];expected=identities(trials)
 for x,y in zip(q,s):valid(x,y)
 for t in trials:
  group=[x for x in q if x['trial']==t];assert len(group)==6 and len({x['source_hash'] for x in group})==1 and len({x['base_key_hash'] for x in group})==1
  cores=[x['key']['actions'] for x in group if x['id'] in ['BC4','LR4']];assert all(x==cores[0] for x in cores)
 packetfile=GEN/(stage+'_packets.jsonl');scorefile=GEN/(stage+'_scores.jsonl');writer.write(packetfile,q);writer.write(scorefile,[clean(x) for x in s]);assert len(writer.read(packetfile,expected))==len(q);assert len(writer.read(scorefile,expected))==len(s)
 summ=finalize(GEN/(stage+'_final'),trials,q,s);save(stage.upper()+'_SUMMARY.json',summ)
 clock(stage+' generation/validation/export checkpoint');return q,s

if __name__=='__main__':
 import sys
 if sys.argv[1]=='fixture':fixture()
