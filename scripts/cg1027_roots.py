"""Exhaustive synthetic root census; no branch search and no language scoring."""
from cg1027_common import *
def oracle(p):
 valid=0
 for w in itertools.product(*p['dom']):
  n,a=p['n'],p['a'];moves=physical_actions(n,a,w);q=p['q'][:];pos=[list(range(n))for _ in p['ct']];t=[0]*len(pos);bad=False
  def bind(label,site):
   if q[label]>=0:return q[label]==site
   if site in q:return False
   q[label]=site;return True
  def step(b,letter):
   pos[b][:]=[moves[letter][v]for v in pos[b]];t[b]+=1
  for b,cr in enumerate(p['cr']):
   for letter in cr:
    origin=pos[b].index(3*letter)
    if not bind(p['ct'][b][t[b]],origin):bad=True;break
    step(b,letter)
   if bad:break
  if bad:continue
  changed=True
  while changed and not bad:
   changed=False
   for b,ct in enumerate(p['ct']):
    while t[b]<len(ct)and q[ct[t[b]]]>=0:
     site=pos[b][q[ct[t[b]]]]
     if site%3 or site//3>=a:bad=True;break
     step(b,site//3);changed=True
    if bad:break
  if bad:continue
  for label in {ct[t[b]]for b,ct in enumerate(p['ct'])if t[b]<len(ct)}:
   allowed=set(range(n))-set(q)
   for b,ct in enumerate(p['ct']):
    if t[b]<len(ct)and ct[t[b]]==label:allowed &= {pos[b].index(3*j)for j in range(a)}
   if not allowed:bad=True;break
  if not bad:valid+=1
 return valid

def main():
 source=(ROOT/'scripts/cg1027_engine.cpp').read_text().replace('int arm=0,discrepancy_budget=0;', 'uint64_t root_complete=0;\nint arm=0,discrepancy_budget=0;')
 source=source.replace('if(done){if(arm!=1||used==discrepancy_budget)emit(s);return;}', 'if(done){if(arm==2){root_complete++;return;}if(arm!=1||used==discrepancy_budget)emit(s);return;}')
 source=source.replace('if(!keyword_named){naming_keywords++;keyword_named=true;}', 'if(!keyword_named){naming_keywords++;keyword_named=true;}\n if(arm==2)return;')
 source=source.replace('<<(stopped?"UNKNOWN":limited?', '<<(arm==2&&!stopped?"ROOT_CENSUS":stopped?"UNKNOWN":limited?')
 source=source.replace('<<discrepancy_budget<<"}\\n"', '<<discrepancy_budget<<",\\\"root_complete\\\":"<<root_complete<<"}\\n"')
 sp=ROOT/'scripts/cg1027_roots.cpp';sp.write_text(source);subprocess.run(['clang++','-O3','-std=c++17',str(sp),'-o',str(G/'root_engine')],check=True)
 rows=[]
 def call(name,p):
  p=dict(p,cap=60,limit=1000000,fault=0);ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');ip.write_text(encode(p));start=time.monotonic()
  with ip.open()as fi,op.open('w')as fo:subprocess.run([str(G/'root_engine'),'2','-'],stdin=fi,stdout=fo,check=True,timeout=80)
  out=[json.loads(v)for v in op.read_text().splitlines()];assert len(out)==1;s=out[0];assert s['status']=='ROOT_CENSUS'and s['words']==math.prod(map(len,p['dom']))and s['language_evaluations']==0
  return dict(name=name,input=pin(ip),output=pin(op),summary=s,surviving_keywords=s['root_complete']+s['naming_keywords'],wall_seconds=time.monotonic()-start)
 for r in read(R/'CONTROLS1027.json')['reduced']:
  p=historical(r['call']['input']['path']);x=call('roots_control'+str(r['case']),p);expected=oracle(p);assert x['surviving_keywords']==expected,('ROOT_CENSUS_FAILED_CONTROL',r['case'],expected,x);rows.append(dict(**x,kind='control',independent_physical_count=expected))
 for r in read(R/'PILOT_INPUT_SEAL1027.json')['calls']:
  if r['kind']not in ['wrong','null']:continue
  x=call('roots_'+r['name'],read(G/(r['name']+'_packet.json')));rows.append(dict(**x,kind=r['kind'],pilot_name=r['name']))
 write(G/'ROOT_CALLS1027.json',rows);write(R/'ROOT_CENSUS1027.json',dict(status='PASS',controls=12,native_calls=len(rows),language_evaluations=0,source=pin(sp),binary=pin(G/'root_engine'),calls=pin(G/'ROOT_CALLS1027.json'),negatives=[dict(name=r['pilot_name'],kind=r['kind'],keywords=r['summary']['words'],surviving_keywords=r['surviving_keywords'],naming_keywords=r['summary']['naming_keywords'],root_complete=r['summary']['root_complete'])for r in rows if r['kind']!='control'],scope='Only forced-propagation/MRV feasibility; surviving roots are not complete keys and ROOT_CENSUS is never a full-search empty verdict'))
 print('ROOT_CENSUS_PASS',len(rows),flush=True)
if __name__=='__main__':main()
