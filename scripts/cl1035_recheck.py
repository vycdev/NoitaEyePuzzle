import sys;sys.dont_write_bytecode=True
from cl1035_eye import *
def run():
 clock('stage1_independent_start');f=read(R/'EYE_CENSUS1035.json');allchecks=[]
 for rungrow in f['rungs']:
  rung=rungrow['rung'];rows=[json.loads(s)for s in Path(rungrow['full_survivor_list']['path']).read_text().splitlines()];rng=random.Random(1035920000+rung)
  def choose(group,n):return rng.sample(group,min(len(group),n))
  sample=choose([r for r in rows if r['kind']=='parent'and not r['surviving_keyword_count']],25)+choose([r for r in rows if r['kind']!='parent'and not r['surviving_keyword_count']],25)+choose([r for r in rows if r['surviving_keyword_count']],50)
  def check(r):
   j=r['entry'];i=-1 if r['kind']=='parent'else int(r['kind'][4:]);p=historical(G/'inputs'/f'census_{rung}_{j}_{i}.in');name=f'recheck_census_{rung}_{j}_{i}'
   d=[p['n'],p['a'],len(p['ct']),60,1,0]
   for v in p['dom']:d +=[len(v),*v]
   d+=p['q']
   for c,cr in zip(p['ct'],p['cr']):d +=[len(c),len(cr),*c,*cr]
   ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');ip.write_text(' '.join(map(str,d))+'\n');began=time.monotonic()
   with ip.open()as fi,op.open('w')as fo:subprocess.run([str(G/'independent_census')],stdin=fi,stdout=fo,check=True,timeout=80)
   out=[json.loads(v)for v in op.read_text().splitlines()];assert len(out)==1;s=out[0]
   assert s['root_complete']==0 and s['keywords_finished']==531441 and s['survivor_ids']==r['surviving_keyword_ids'],('INDEPENDENT_ROOT_MISMATCH',r,s)
   x=dict(name=name,input=pin(ip),output=pin(op),summary=s,wall_seconds=time.monotonic()-began)
   with(G/'INDEPENDENT_CENSUS_CALLS1035.jsonl').open('a')as h:h.write(json.dumps(x)+'\n')
   dead=None
   if not r['surviving_keyword_count']:
    dead=independent(f'independent_{rung}_{j}_{i}',p);ds=dead['summary'];assert ds['status']=='EMPTY'and ds['keys']==0 and ds['keywords_finished']==531441
   return dict(rung=rung,entry=j,kind=r['kind'],survivors=r['surviving_keyword_count'],root_census=x,full_solver=dead)
  with ThreadPoolExecutor(max_workers=2)as pool:checks=list(pool.map(check,sample))
  allchecks.extend(checks);clock('stage1_independent_rung',rung=rung,checks=len(checks))
 write(G/'INDEPENDENT_CHECKS1035.json',allchecks)
 write(R/'INDEPENDENT1035.json',dict(status='PASS',full_checks=pin(G/'INDEPENDENT_CHECKS1035.json'),source=pin(ROOT/'scripts/cl1035_independent.cpp'),binary=pin(G/'independent_census'),parent_source=pin(ROOT/'scripts/clrt992_engine.cpp'),checked_entries=len(allchecks),dead_full_solver_checks=sum(x['full_solver']is not None for x in allchecks),survivor_census_checks=sum(x['survivors']>0 for x in allchecks),qualification='992body propagation unchanged;independent simultaneous-frontier intersection for exact necessary-condition census;survival does not assert complete-key existence'))
 clock('stage1_complete',checks=len(allchecks),l_eye=f['l_eye'])
if __name__=='__main__':run()
