"""Engine P with a public post49 coordinate table; unchanged relaxation proof."""
from m107_1211_common import *
from m107_1211_serialize import serialize as base_serialize,modeltext

def serialize(spec,seconds):
 c=spec['config'];v=c['warp_table'];return base_serialize(spec,seconds)+str(c['warp_min'])+'\n'+str(len(v))+' '+' '.join(map(str,v))+'\n'
def build(names):
 out=wave([('build_'+n,['/usr/bin/clang++','-O3','-std=c++17',str(ROOT/'scripts'/('m107_1211_'+n+'.cpp')),'-o',str(G/n)],120)for n in names],'stage3_build');assert all(x['returncode']==0 for x in out.values()),out

def calls(entries,label):
 jobs=[]
 for tag,spec,cap in entries:
  assert not(R/f'SEAL_{tag}.json').exists(),tag
  write(G/f'inputs/{tag}.json',spec);(G/f'tmp/{tag}.txt').write_text(serialize(spec,cap));jobs.append((tag,[str(G/'solver'),str(G/f'tmp/{tag}.txt'),str(G/f'outputs/{tag}.json')],cap+5))
 resources=wave(jobs,label);outs=[]
 for tag,spec,cap in entries:
  p=G/f'outputs/{tag}.json';m=resources[tag];o=read(p)if p.exists()and m['returncode']==0 else dict(status='CAPPED'if m['reason']=='TIME'else'CHILD_ERROR',seconds=m['seconds']);dump('SEAL_'+tag,dict(utc=utc(),input=pin(G/f'inputs/{tag}.json'),output=pin(p)if p.exists()else None,cap=cap,resource=m,sealed_before_grading=True));outs.append(o)
 return outs
