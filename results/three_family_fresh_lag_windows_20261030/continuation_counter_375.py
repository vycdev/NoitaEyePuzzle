#!/usr/bin/env python3
"""Post-outcome serialized counter-to-report analysis-fixture rehearsal."""
import os,sys,json,copy,datetime,time,hashlib
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
sys.dont_write_bytecode=True
import study_375 as s
O=s.O;D=s.G/'continuation_counter_375';START=1793317611

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def clock(stage):
 n=time.time();d={'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_since_original_start_seconds':n-START};print(json.dumps(d),flush=True)
 with (O/'CONTINUATION_CLOCK.jsonl').open('a') as f:f.write(json.dumps(d)+'\n')
 if n-START+1200>=10800:raise RuntimeError('original awake cap and 20 minute reserve')
def rec(case):return {'version':1,'kind':'analysis-only synthetic carriers','case':case,'groups':32,'bootstrap_seed':375200000,'description':'nine rows share first value; distinct mismatch at index 1; 64 following values have fixed equalities; group 0 has no post-mismatch opportunities; group 1 has zero returns; shifted K0 changes early and late equality'}
def groups():return [{'trial':i,'language':'en' if i<16 else 'fi'} for i in range(32)]
def carrier(i,arm,case):
 rows=[]
 for j in range(9):
  row=[80,j]
  if i:
   for k in range(1,65):
    equal=(i>1 and k>=33)
    if case=='shifted' and arm=='K0' and i>1:equal=k<=4
    row.append(70 if equal else j)
  rows.append(row)
 return rows
def row(i,arm,null,case):
 S=carrier(i,arm,case);v=s.count(S);assert v==s.recount(S)
 g=groups()[i];q={'trial':i,'language':g['language'],'arm':arm,'null':null,'S':S,'lag':v}
 return {'row':q,'sha256':s.hashobj(q)}
def build(case):return [row(i,a,c,case) for i in range(32) for a in s.ARMS for c in (False,True)]
def finalizer(path,case):
 x=json.loads(path.read_text());gs=groups()
 if x['recipe']!=rec(case) or x['groups']!=gs:raise ValueError('recipe, group, language or seed')
 by={}
 for z in x['rows']:
  q=z['row'];key=(q['trial'],q['arm'],q['null'])
  if key in by or z['sha256']!=s.hashobj(q):raise ValueError('duplicate or hash')
  if q['lag']!=s.count(q['S']) or q['lag']!=s.recount(q['S']):raise ValueError('recount')
  by[key]=z
 expected={(z['row']['trial'],z['row']['arm'],z['row']['null']):z for z in build(case)}
 if by!=expected:raise ValueError('missing, changed or substituted record')
 return gs,[by[(i,a,c)]['row'] for i in range(32) for a in s.ARMS for c in (False,True)]
def run(dest,case):
 dest.mkdir(parents=True,exist_ok=False);s.write(dest/'input.json',{'recipe':rec(case),'groups':groups(),'rows':build(case)})
 gs,qs=finalizer(dest/'input.json',case);ds=s.draws(gs);s.write(dest/'draws.json',ds);s.write(dest/'report.json',s.report(qs,gs,ds));return json.loads((dest/'report.json').read_text())
def main():
 clock('before counter fixture route');D.mkdir(parents=True,exist_ok=False)
 f=json.loads((O/'FREEZE.json').read_text());assert all(sha(O/p)==h for p,h in f['files'].items())
 s.write(O/'CONTINUATION_COUNTER_FREEZE.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'helper_sha256':sha(__import__('pathlib').Path(__file__)),'study_freeze_sha256':sha(O/'FREEZE.json'),'recipes':[rec('base'),rec('shifted')]})
 clock('counter fixture helper and recipes sealed')
 base=run(D/'first/base','base');clock('counter fixture base reported')
 shifted=run(D/'first/shifted','shifted');clock('counter fixture shift reported')
 w=base['cells']['K0/original/pooled']['windows'][0];assert w['missing']==1 and w['share_missing']==2
 assert all(z['mean_paired_packet_rate_difference']==0 and z['bootstrap95']['mean_paired_packet_rate_difference']==[0,0] for z in base['differences']['K0-LF4/original/pooled'])
 early=shifted['differences']['K0-LF4/original/pooled'][0]['bootstrap95']['mean_paired_packet_rate_difference'];late=shifted['differences']['K0-LF4/original/pooled'][4]['bootstrap95']['mean_paired_packet_rate_difference'];assert early[0]>0 and late[1]<0
 p=D/'first/base/input.json';x=json.loads(p.read_text());bad=D/'bad.json';rejected=[]
 for mode in ('count','opportunity','missing','duplicate','language','seed'):
  y=copy.deepcopy(x)
  if mode=='count':y['rows'][0]['row']['lag']['h'][0]+=1;y['rows'][0]['sha256']=s.hashobj(y['rows'][0]['row'])
  if mode=='opportunity':y['rows'][0]['row']['lag']['o'][0]+=1;y['rows'][0]['sha256']=s.hashobj(y['rows'][0]['row'])
  if mode=='missing':y['rows'].pop()
  if mode=='duplicate':y['rows'].append(y['rows'][0])
  if mode=='language':y['rows'][0]['row']['language']='fi';y['rows'][0]['sha256']=s.hashobj(y['rows'][0]['row'])
  if mode=='seed':y['recipe']['bootstrap_seed']+=1
  s.write(bad,y)
  try:finalizer(bad,'base')
  except (ValueError,KeyError):rejected.append(mode);continue
  raise AssertionError(mode+' accepted')
 bad.unlink();assert len(rejected)==6
 for case in ('base','shifted'):
  run(D/'rebuild'/case,case)
  for name in ('input.json','draws.json','report.json'):assert sha(D/'first'/case/name)==sha(D/'rebuild'/case/name)
  clock('counter fixture '+case+' rebuilt')
 s.write(O/'CONTINUATION_COUNTER_FIXTURES.json',{'status':'PASS','cases':2,'groups_per_case':32,'rows_per_case':192,'bootstrap_samples':2000,'actual_count_and_independent_recount':'PASS for all fixture records','rate_missing':w['missing'],'share_missing':w['share_missing'],'zero_arm_difference':'PASS','early_interval':early,'late_interval':late,'rejected':rejected,'serialized_empty_destination_rebuild':'byte-identical','scope':'post-outcome artificial carriers; dedicated fixture finalizer; original physical finalizer separately replayed'})
 clock('counter fixture route complete')
if __name__=='__main__':main()
