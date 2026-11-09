"""Engine P with a public one-switch suffix detent law; unchanged relaxation proof."""
from cs1213_common import *
from cs1213_serialize import serialize as base_serialize,modeltext

def serialize(spec,seconds):
 return base_serialize(spec,seconds)+str(spec['config']['detent_law'])+'\n'
def build(names):
 out=wave([('build_'+n,['/usr/bin/clang++','-O3','-std=c++17',str(ROOT/'scripts'/('cs1213_'+n+'.cpp')),'-o',str(G/n)],120)for n in names],'stage3_build');assert all(x['returncode']==0 for x in out.values()),out

def calls(entries,label):
 jobs=[]
 for tag,spec,cap in entries:
  assert not(R/f'SEAL_{tag}.json').exists(),tag
  write(G/f'inputs/{tag}.json',spec);(G/f'tmp/{tag}.txt').write_text(serialize(spec,cap));jobs.append((tag,[str(G/'solver'),str(G/f'tmp/{tag}.txt'),str(G/f'outputs/{tag}.json')],cap+5))
 resources=wave(jobs,label);outs=[]
 for tag,spec,cap in entries:
  p=G/f'outputs/{tag}.json';m=resources[tag]
  try:
   assert m['returncode']==0;o=read(p)
  except (AssertionError,ValueError,FileNotFoundError):
   if p.exists():shutil.copyfile(p,G/f'outputs/{tag}.partial-native.txt')
   o=dict(status='NOT_RUN_TIME_LIMIT'if m['reason']=='TASK_TIME_LIMIT'and not m.get('launched',True)else'CAPPED'if m['reason']in('TIME','TASK_TIME_LIMIT')else'CHILD_ERROR',seconds=m['seconds'],complete=False,native_output_missing_or_invalid=True);write(p,o)
  dump('SEAL_'+tag,dict(utc=utc(),input=pin(G/f'inputs/{tag}.json'),output=pin(p)if p.exists()else None,cap=cap,resource=m,sealed_before_grading=True));outs.append(o)
 return outs
