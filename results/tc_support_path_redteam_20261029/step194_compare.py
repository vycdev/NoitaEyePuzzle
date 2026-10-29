import csv,gzip,json,hashlib,collections,itertools,datetime,time,statistics
from pathlib import Path
R=Path('results/tc_support_path_redteam_20261029');G=R/'generated'; H=Path('/Users/vycdev/code/NoitaEyePuzzle-lane7/results/tc_support_path_census_20261029'); HG=H/'generated'
def stamp(s):
 with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=s,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),monotonic=time.monotonic()))+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def cyc(x):return '.'.join(map(str,sorted(map(int,x.split('.')),reverse=True))) if x else 'identity'
N=['E1','W1','E2','W2','E3','W3','E4','W4','E5']; bins=['1-4','5-8','9-16','17-32','33-64']; agg=collections.defaultdict(collections.Counter);pack=collections.defaultdict(collections.Counter);eqs=collections.defaultdict(list);rows=0;diff=0
stamp('comparison_start')
for entry in json.loads((H/'GENERATED_MANIFEST.json').read_text())['files']:
 p=Path('/Users/vycdev/code/NoitaEyePuzzle-lane7')/entry['path'];assert p.stat().st_size==entry['bytes'] and sha(p)==entry['sha256']
with gzip.open(G/'full_positions.csv.gz','rt') as a,gzip.open(HG/'positions.csv.gz','rt') as b:
 for x,y in itertools.zip_longest(csv.DictReader(a),csv.DictReader(b)):
  assert x is not None and y is not None
  pair=N[int(x['i'])]+'/'+N[int(x['j'])]; c=cyc(x['cycles']); expected=[x['cohort'],x['language'],x['trial'],pair,x['d'],x['lag'],x['k'],c,x['fixed'],x['source_equal'],x['output_equal'],x['dk']]; assert expected==list(y.values()),(rows,expected,list(y.values()))
  co=int(x['cohort']);lang=x['language'];trial=int(x['trial']);lag=int(x['lag']);k=int(x['k']);fixed=int(x['fixed']);eq=int(x['source_equal']);hit=int(x['output_equal']);dk=int(x['dk']);read=27 if lang=='en' else 30
  binid=next(i for i,e in enumerate((4,8,16,32,64)) if lag<=e);z=agg[co,lang,bins[binid]];z.update({'positions':1,'returns':hit,'equal':eq,'unequal':1-eq,'equal_returns':eq*hit,'unequal_returns':(1-eq)*hit,'unequal_support_changed':(1-eq)*int(dk!=0),'support_sum':k,'fixed_readers_sum':fixed,'reader_count_sum':read,'k:'+str(k):1,'cycle:'+c:1,'fixed_readers:'+str(fixed):1,'change:'+str(dk):1,'equal_change:'+str(dk):eq,'unequal_change:'+str(dk):1-eq})
  p=pack[co,lang,trial];p.update({'positions':1,'returns':hit,'support_sum':k,'fixed_reader_fraction_sum':fixed/read,'unequal':1-eq,'unequal_changed':(1-eq)*int(dk!=0)})
  eqs[co,trial,pair].append(eq);rows+=1
assert rows==1179648
forks=0
with (G/'full_forks.jsonl').open() as a,(HG/'forks.jsonl').open() as b:
 for aa,bb in itertools.zip_longest(a,b):
  assert aa and bb;x=json.loads(aa);y=json.loads(bb);pair=N[x['i']]+'/'+N[x['j']]
  assert [x['cohort'],x['language'],x['trial'],pair,x['d'],x['k'],cyc('.'.join(map(str,x['cycles']))),x['fixed'],False,False]==list(y.values());forks+=1
assert forks==18432
historical=json.loads((HG/'aggregates.json').read_text());assert len(historical)==len(agg)==20
for h in historical:
 key=h['cohort'],h['language'],h['lag_bin'];z=agg[key]
 for k,v in h.items():
  if k not in ('cohort','language','lag_bin'):assert z[k]==v,(key,k,z[k],v)
 assert all(v==h.get(k,0) for k,v in z.items()),key
for h in json.loads((HG/'packet.json').read_text()):
 z=pack[h['cohort'],h['language'],h['trial']]
 for k,v in h.items():
  if k not in ('cohort','language','trial'):assert abs(z[k]-v)<=1e-10,(h['trial'],k,z[k],v)
own=json.loads((G/'full_laws.json').read_text()); old=json.loads((HG/'laws.json').read_text()); oldmap={(p['cohort'],p['trial'],q['pair']):q for p in old for q in p['pairs']};maxerr=0
for x in own:
 pair=N[x['i']]+'/'+N[x['j']];h=oldmap[x['cohort'],x['trial'],pair]
 for f,g in [('actual','actual'),('shared','shared_path'),('components','orbits')]:assert x[f]==h[g],(x['trial'],pair,f)
 assert x['k']==h['fork_k'] and h['source_equal']==eqs[x['cohort'],x['trial'],pair] and abs((1-x['k']/83)-h['naive'])<1e-10
 for a,b in zip(x['curve']+[x['plateau']],h['curve']+[h['plateau']]):maxerr=max(maxerr,abs(a-b));assert abs(a-b)<=1e-10
assert len(own)==len(oldmap)==576
result={'status':'PASS','position_records':rows,'historical_position_fields':12,'fork_records':forks,'cohort121_forks':9216,'historical_fork_fields':10,'aggregates':20,'packets':len(pack),'laws':len(own),'max_float_difference':maxerr,'absent_historical_fields':['per-position cycle_changed_after','fork support restricted to F'],'step183_code_consulted_after_own_output_seal':True}
(R/'COMPARISON.json').write_text(json.dumps(result,indent=2)+'\n');stamp('comparison_end');print(json.dumps(result))
