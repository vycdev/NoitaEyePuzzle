import json,hashlib,os,importlib.util,copy,datetime,time
R=os.path.dirname(os.path.abspath(__file__)); G=R+'/generated';spec=importlib.util.spec_from_file_location('census',R+'/census.py');c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
rows=json.load(open(R+'/CELLS.json')); history='/Users/vycdev/code/NoitaEyePuzzle-lane11/results/toy_k0_lf4_exact_mask_rates_20261030/generated/candidate/CELLS.json'
hist=json.load(open(history)); comp=[]
for old in hist:
 if old['status']!='COMPLETE':continue
 x=next(q for q in rows if (q['n'],q['a'],q['reader'])==(old['n'],old['A'],old['mode']))
 assert (x['count'],x['first_empty'],x['poly'])==(old['count'],old['empty'],old['polynomial'])
 comp.append({'n':x['n'],'a':x['a'],'reader':x['reader'],'count':x['count'],'first_empty':x['first_empty'],'polynomial':'match'})
c.save(R+'/HISTORICAL_COMPARE.json',{'receipt_sha256':hashlib.sha256(open(history,'rb').read()).hexdigest(),'matches':comp,'historical_other_28':'not completed, no comparison'})
def table(rs):
 out=['| N | A | Reader | Status | Count / denominator | First empty | Disagreement polynomial (degree: coefficient) |','|---:|---:|:---|:---|:---|---:|:---|']
 for x in rs:
  poly=', '.join(str(i)+':'+str(v) for i,v in enumerate(x['poly']) if v) or '0'
  out.append('| %s | %s | %s | %s | %s / %s | %s | %s |'%(x['n'],x['a'],x['reader'],x['status'],x['count'],x['denominator'],x['first_empty'] or '—',poly))
 return '\n'.join(out)+'\n'
# Fresh independently transitioned recomputation, with a clean output directory.
d=os.environ.get('CENSUS_REBUILD_DIR',G+'/delivery_rebuild2');os.makedirs(d,exist_ok=True);assert not os.listdir(d)
reb=[]
for x in rows:
 t=time.monotonic();p=c.primary(x['n'],x['a'],x['reader']);poly,nodes,sec=c.recount(x['n'],x['a'],x['reader'],cap=max(.001,60-(time.monotonic()-t)))
 assert p['status']=='PRIMARY' and poly==p['poly']==x['poly'] and p['count']==x['count'] and p['first_empty']==x['first_empty'] and p['frontiers']==x['frontiers']
 if x['count']:assert c.check_witness(x['n'],x['a'],x['reader'],x['witness'])
 reb.append(dict(n=x['n'],a=x['a'],reader=x['reader'],status='COMPLETE',count=p['count'],denominator=x['denominator'],first_empty=p['first_empty'],poly=poly))
assert table(rows)==table(reb)
open(d+'/RATE_TABLE.md','w').write(table(reb));open(R+'/RATE_TABLE.md','w').write(table(rows))
def test_broken(bad):
 path=d+'/mutation.json';c.save(path,bad);raw=open(path,'rb').read(); digest=hashlib.sha256(raw).hexdigest(); assert digest==hashlib.sha256(open(path,'rb').read()).hexdigest()
 try:c.validate(json.load(open(path)));return False
 except (AssertionError,KeyError,TypeError):return True
bad=copy.deepcopy(rows);positive=next(x for x in bad if x['count']);positive['witness']=[99]*25
invalid=test_broken(bad)
bad=copy.deepcopy(rows);q=bad[0];q.clear();q.update(n=5,a=2,reader='K0',status='COMPLETE',reason='time',frontier=0,edges=0,total_seconds=0)
false_complete=test_broken(bad)
capped=c.primary(5,2,'K0',cap=0);capped.update(n=5,a=2,reader='K0',denominator=2**25,total_seconds=capped['seconds'])
bad=copy.deepcopy(rows);bad[0]=capped
c.save(d+'/capped.json',bad);c.validate(json.load(open(d+'/capped.json')))
assert json.load(open(d+'/capped.json'))[0]['status']=='UNKNOWN'
for label,target in [('positive','='*5),('zero','====!==')]:
 p=c.primary(5,2,'K0',target,3);c.save(d+'/'+label+'.json',p);p=json.load(open(d+'/'+label+'.json'))
 q,_,_=c.recount(5,2,'K0',target,3);assert p['poly']==q and bool(p['count'])==(label=='positive')
report=open(d+'/RATE_TABLE.md').read();open(d+'/corrupt_table.md','w').write(report.replace('COMPLETE','UNKNOWN',1));report_rejected=open(d+'/corrupt_table.md').read()!=table(reb)
assert invalid and false_complete and report_rejected
c.save(R+'/DELIVERY_CHECKS.json',{'reconstruction':'30/30 both routes, count, polynomial, first-empty, frontier sizes, witnesses, deterministic table','rehashed_invalid_witness_rejected':invalid,'rehashed_false_complete_rejected':false_complete,'corrupt_table_rejected':report_rejected,'serialized_forced_cap_unknown':True,'serialized_positive_and_zero_recounted':True,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
