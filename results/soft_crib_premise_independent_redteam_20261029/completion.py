#!/usr/bin/env python3
"""Versioned final step-300 end-to-end route and supplementary graph fixtures."""
import csv,hashlib,importlib.util,json,pathlib,sys,time
R=pathlib.Path(__file__).parent;F=R/'generated/continuation_final'
spec=importlib.util.spec_from_file_location('cont',R/'continuation.py');c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c);m=c.m

def pre_report(path,meta):
 x=json.loads((path/'inventory.json').read_bytes());results=c.read_jsonl(path/'schedules.jsonl');c.check(len(results)==meta['schedules'],'summary schedule count')
 with (path/'scientific.csv').open('w',newline='') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['layer','positions','classes','rank','direct','closure','singletons'])
  for l in ('passage','opening','combined'):
   z=x['layers'][l];w.writerow([l,sum(map(len,z['classes'])),len(z['classes']),z['rank'],len(z['edges']),len(z['closure']),z['singletons']])
  w.writerow(['schedules',len(results)]);w.writerow(['active_path_certificates',sum(r['pairs'] for r in results)])
 lines=['# Conditional scientific output','','All hypotheses are disabled by default; activation is diagnostic only.','','| Layer | Positions | Classes | Rank | Direct | Closure | Singletons |','| --- | ---: | ---: | ---: | ---: | ---: | ---: |']
 for l in ('passage','opening','combined'):
  z=x['layers'][l];lines.append(f"| {l} | {sum(map(len,z['classes']))} | {len(z['classes'])} | {z['rank']} | {len(z['edges'])} | {len(z['closure'])} | {z['singletons']} |")
 lines+=['',f"Schedules: {len(results)}; active-path certificates: {sum(r['pairs'] for r in results)}.",'']
 (path/'scientific.md').write_text('\n'.join(lines));c.put(path/'scientific_finalizer.json',{'conditional':True,'default_enabled':False,'files_sha256':{p.name:c.hashfile(p) for p in sorted(path.iterdir()) if p.is_file() and p.name!='scientific_finalizer.json'}})

def produce(bodies,rows,path):
 t=c.produce(bodies,rows,path);pre_report(path,t);return t

def same_body_fixture():
 bodies,rows=c.fixture()
 for k,i,j,s,t in [(1,0,1,10,10),(2,1,0,10,11),(3,0,1,10,11)]:
  length=3;a=bodies[m.NAMES[i]][s:s+length];b=bodies[m.NAMES[j]][t:t+length]
  rows[k]={'id':f'P{k+1:02}','i':i,'j':j,'start':s,'end':s+length,'other_start':t,'other_end':t+length,'length':length,'arrows':sorted([list(v) for v in dict(zip(a,b)).items()])}
 x=m.assemble(bodies,rows);c.independent_validation(x,bodies,rows);origins={o['id']:o for o in x['origins']};enabled={p for id in ('P02','P03') for p in origins[id]['premises']};es=m.active(x['origins'],enabled)
 c.check((10,11) in c.pairs(m.bfs(es)),'same-body closure');c.check(m.path(es,10,11)==[10,124,11],'same-body path')
 # Adding a cycle edge between already-connected vertices cannot increase rank.
 before=sum(len(g)-1 for g in m.bfs(es));cycle=list(es)+[(10,11)];after=sum(len(g)-1 for g in m.bfs(cycle));c.check(before==after,'cycle rank')
 c.check(not m.bfs([]) and c.pairs(m.bfs([(0,1)]))=={(0,1)},'empty/isolated')
 return bodies,rows,x

def pilot():
 bodies,rows,x=same_body_fixture();old=c.to_old(x);a=F/'pilot';b=F/'pilot_regenerated';t=produce(bodies,rows,a);produce(bodies,rows,b)
 ca=c.compare_old(json.loads((a/'inventory.json').read_bytes()),old);c.check(not ca['errors'],'synthetic semantic compare');c.report(a/'comparison',ca);cb=c.compare_old(json.loads((b/'inventory.json').read_bytes()),old);c.report(b/'comparison',cb)
 for p in a.rglob('*'):
  if p.is_file():c.check(p.read_bytes()==(b/p.relative_to(a)).read_bytes(),'pilot byte identity')
 wrong=json.loads(c.jbytes(old));wrong['premises'][0]['id']='unknown';fail=c.compare_old(x,wrong);c.check(bool(fail['errors']),'comparator unknown premise');c.report(F/'pilot_failure',fail);c.check('FAIL' in (F/'pilot_failure/comparison.md').read_text(),'failure report')
 receipt={'synthetic_same_body_closure':'PASS','cycle_zero_added_rank':'PASS','empty_isolated':'PASS','cross_layer_and_65_536_partition_oracle':'see CONTINUATION_PILOT.json','full_18_passage_1027_carrier':'PASS','scientific_report_before_comparison':'PASS','actual_semantic_comparator':'PASS','unknown_premise_failure':'PASS','clean_full_regeneration':'byte-identical','representative_schedule':t,'status':'PASS'}
 c.put(R/'FINAL_PILOT.json',receipt);print(json.dumps(receipt),flush=True)

def seal():
 bodies,rows=c.load_source();a=F/'scientific';b=F/'scientific_regenerated';t=produce(bodies,rows,a);t2=produce(bodies,rows,b)
 for p in a.iterdir():c.check(p.read_bytes()==(b/p.name).read_bytes(),'scientific byte identity')
 files={p.name:{'bytes':p.stat().st_size,'sha256':c.hashfile(p)} for p in sorted(a.iterdir()) if p.is_file()};receipt={'files':files,'schedules':t,'regenerated_schedules':t2,'source_sha256':m.EXPECTED,'source_reads_in_final_replay':1,'previous_predecessor_exposure':True,'result':'PASS'}
 c.put(R/'FINAL_SCIENTIFIC_SEAL.json',receipt);print(json.dumps(receipt),flush=True)

def compare():
 seal=json.loads((R/'FINAL_SCIENTIFIC_SEAL.json').read_bytes());a=F/'scientific';b=F/'scientific_regenerated'
 for name,v in seal['files'].items():c.check(c.hashfile(a/name)==v['sha256'] and (a/name).read_bytes()==(b/name).read_bytes(),'seal authentication')
 raw=(R.parent/'repeat_map_soft_crib_inventory_20261029/SOFT_CRIBS.json').read_bytes();c.check(hashlib.sha256(raw).hexdigest()=='92078f473552a0c95bd09274da1bf06002c0973b477bae6ad5686d1ad0b3f158','predecessor authentication');old=json.loads(raw)
 for source,dest in [(a,F/'comparison'),(b,F/'comparison_regenerated')]:
  result=c.compare_old(json.loads((source/'inventory.json').read_bytes()),old);result['predecessor_sha256']=hashlib.sha256(raw).hexdigest();result['predecessor_schema']=old['schema'];result['predecessor_indexing']=old['indexing'];c.report(dest,result)
 for p in (F/'comparison').iterdir():c.check(p.read_bytes()==(F/'comparison_regenerated'/p.name).read_bytes(),'comparison byte identity')
 result=json.loads((F/'comparison/comparison.json').read_bytes());c.put(R/'FINAL_COMPARISON.json',result);c.put(R/'FINAL_REGENERATION.json',{'scientific_including_reports':'byte-identical','semantic_comparison_and_reports':'byte-identical'});c.check(not result['errors'],'comparison differences');print(json.dumps(result),flush=True)

if __name__=='__main__':
 if sys.argv[1]=='pilot':pilot()
 elif sys.argv[1]=='seal':seal()
 elif sys.argv[1]=='compare':compare()
 else:raise SystemExit('expected pilot, seal or compare')
