"""Separate packet and physical-card recount for the Noita puzzle controls."""
import sys;sys.dont_write_bytecode=True
from jb1008_common import *
from tol1001_physical import encrypt

def parse_input(p):
 z=iter(Path(p).read_text().split());N,A,B,base=map(int,[next(z)for _ in range(4)]);cap=float(next(z));limit,mode,fault,skip,e,orth=map(int,[next(z)for _ in range(6)]);dom=[]
 for _ in range(4):dom.append([int(next(z))for _ in range(int(next(z)))])
 fixed=[int(next(z))for _ in range(N)];ct=[];crib=[]
 for _ in range(B):
  n,c=int(next(z)),int(next(z));ct.append([int(next(z))for _ in range(n)]);crib.append([int(next(z))for _ in range(c)])
 assert not list(z);return dict(N=N,A=A,B=B,cap=cap,limit=limit,mode=mode,fault=fault,e=e,orth=orth,dom=dom,fixed=fixed,ct=ct,crib=crib)
def pcost(x,y,A,orth):
 alpha=ABC[A];groups=['vw','ck']+(['aäå','oö']if A==30 else[])
 return int(x!=y and(not orth or not any(alpha[x]in g and alpha[y]in g for g in groups)))
def eye_coverage(logged):
 if not(R/'EYE_ACCESS1008.json').exists():return dict(status='NOT_RUN',raw_reads=0)
 from jb1008_campaign import menus,crib,PAIRS,null904
 access=read(R/'EYE_ACCESS1008.json');assert access['raw_reads']==1
 assert sha(G/'EYE_INPUT1008.json')==read(R/'EYE_INPUT_SEAL1008.json')['sha256']
 ct=read(G/'EYE_INPUT1008.json')['ciphertext'];allowed=read(R/'GATE_RESULT1008.json')['authorized'];f=read(R/'FREEZE1008.json');arms=read(R/'EYE_RESULT1008.json')['arms'];out=[]
 for j,A in enumerate([27,30]):
  ss=[s for s in logged if s['name'].startswith(f'EYE_A{A}_')]
  if not ss:continue
  assert A in allowed;e=next(c['e']for c in f['cells']if c['A']==A);real,decoy=menus(A);nulls=[];expected=[]
  for i in range(4):
   n,cert=null904(ct,1008900000+4*j+i);assert n is not None
   assert cert['null_sha256']==read(R/f'EYE_NULL_CERTIFICATES1008_{A}.json')[i]['null_sha256'];nulls.append(n)
   expected += [f'EYE_A{A}_null{i}_m{k:04d}'for k in random.Random(1008910000+100*j+i).sample(range(len(real)),100)]
  ns=[s for s in ss if '_null'in s['name']];assert [s['name']for s in ns]==expected[:len(ns)]
  actual=[s for s in ss if '_null'not in s['name']]
  if actual:assert len(ns)==400 and all(s['status']=='EMPTY'for s in ns)and all('_null'in s['name']for s in ss[:400])
  menu_names=[f'EYE_A{A}_real_m{k:04d}'for k in range(len(real))]+[f'EYE_A{A}_decoy_m{k:04d}'for k in range(len(decoy))]
  assert [s['name']for s in actual]==menu_names[:len(actual)]
  for s in ss:
   d=parse_input(G/'inputs'/(s['name']+'.in'));m=re.fullmatch(r'EYE_A\d+_(null\d|real|decoy)_m(\d+)',s['name']);kind,k=m[1],int(m[2])
   assert d['A']==A and d['e']==e and d['orth']==1 and d['cap']==60 and d['fixed']==[-1]*83 and d['dom']==[list(range(A)),list(range(A)),[0],[0]]
   assert d['crib']==crib((decoy if kind=='decoy'else real)[k],A)
   assert d['ct']==(nulls[int(kind[-1])]if kind.startswith('null')else ct)
  arm=next(a for a in arms if a['A']==A)
  for kind in['real','decoy','null']:
   zz=[s for s in ss if ('_null'in s['name']if kind=='null'else'_'+kind+'_'in s['name'])];assert arm[kind+'_calls']==len(zz)and arm[kind+'_keys']==sum(s['hits']for s in zz)
  out.append(dict(A=A,null_calls=len(ns),menu_calls=len(actual),all_packet_crib_null_order_checks=True))
 result=dict(status='PASS',raw_reads=1,arms=out);write(R/'EYE_COVERAGE1008.json',result);return result
def pilot_alternatives():
 alternatives=[]
 for e in[1,2]:
  p=R/f'PILOT_e{e}_RESULT1008.json'
  if not p.exists():continue
  for grade in read(p)['grades']:
   if grade['exact']or not grade['keys']:continue
   i=grade['plant'];name=f'PILOT_e{e}_p{i}';d=parse_input(G/'inputs'/(name+'.in'));ans=read(G/'answers'/f'PILOT_e{e}_{i}.json')
   hs=sorted([json.loads(line)for line in(G/'outputs'/(name+'.jsonl')).read_text().splitlines()if '"q"'in line],key=lambda h:(h['w'],h['q']));h=hs[0]
   assert encrypt('M61_A4',h['w'],h['q'],h['text'],27)==encrypt('M61_A4',ans['w'],ans['q'],ans['text'],27)==d['ct']
   residual=[[b,t,a,z]for b,(x,y)in enumerate(zip(ans['text'],h['text']))for t,(a,z)in enumerate(zip(x,y))if a!=z];assert 1027-len(residual)==grade['correct']
   alternatives.append(dict(e=e,plant=i,correct=grade['correct'],residual=residual,ciphertext_equivalence_certified=True,planted_key_sha256=digest([ans['w'],ans['q']]),selected_key_sha256=digest([h['w'],h['q']]),ciphertext_sha256=digest(d['ct']),exact_pilot_credit=False,rule='The pilot explicitly requires exact text and corrections; a98%equivalent alternative does not qualify that rung.'))
 write(R/'PILOT_EQUIVALENCE1008.json',dict(alternatives=alternatives,posthoc_diagnostic_only=True,grades_unchanged=True))
def ladder_alternatives():
 alternatives=[]
 if not(R/'LADDER1008.json').exists():return
 for cell in read(R/'LADDER1008.json')['cells']:
  A,e=cell['A'],cell['e'];tag=f'LAD_A{A}_L188_e{e}'
  for grade in cell.get('grades',[]):
   i=grade['plant'];ans=read(G/'answers'/f'{tag}_{i}.json')
   for suffix,seconds in[('',60),('_report300',300)]:
    name=f'{tag}_p{i}'+suffix;op=G/'outputs'/(name+'.jsonl')
    if not op.exists():continue
    hs=sorted([json.loads(line)for line in op.read_text().splitlines()if '"q"'in line],key=lambda h:(h['w'],h['q']))
    if not hs or hs[0]['text']==ans['text']:continue
    h=hs[0];d=parse_input(G/'inputs'/(name+'.in'))
    assert sorted(ans['q'])==sorted(h['q'])==list(range(83))and all(0<=x<A for x in ans['w'][:2])and ans['w'][2:]==[0,0]
    assert encrypt('M61_A4',h['w'],h['q'],h['text'],A)==encrypt('M61_A4',ans['w'],ans['q'],ans['text'],A)==d['ct']
    residual=[[b,t,a,z]for b,(x,y)in enumerate(zip(ans['text'],h['text']))for t,(a,z)in enumerate(zip(x,y))if a!=z]
    alternatives.append(dict(A=A,e=e,plant=i,cap_seconds=seconds,correct=1027-len(residual),residual=residual,ciphertext_equivalence_certified=True,planted_key_sha256=digest([ans['w'],ans['q']]),selected_key_sha256=digest([h['w'],h['q']]),ciphertext_sha256=digest(d['ct']),exact_ladder_credit=False,posthoc98_rule_credit=False))
 write(R/'LADDER_EQUIVALENCE1008.json',dict(alternatives=alternatives,posthoc_diagnostic_only=True,grades_unchanged=True))
def main():
 clock('stage7_recount_before');logged=[json.loads(x)for x in(G/'calls1008.jsonl').read_text().splitlines()];by={x['name']:x for x in logged};assert len(by)==len(logged)
 meta={Path(x['output']).stem:x for x in read(R/'REPLAYS1008.json')};rows=[];witnesses=[];counts=collections.Counter();chars=valid=faultw=0;native=0
 for op in sorted((G/'outputs').glob('*.jsonl')):
  name=op.stem;ip=Path(meta[name]['input'])if name in meta else G/'inputs'/(name+'.in');d=parse_input(ip)
  rr=[json.loads(x)for x in op.read_text().splitlines()];s=rr[-1];assert s.get('summary'),name
  hs=[x for x in rr if 'q'in x];ks=[x for x in rr if x.get('keyword_stats')];assert len(hs)==s['hits'];native+=s['seconds'];stage='stage0'if name in meta else'controls'if name.startswith(('R1_','R2_','R3_','R4_'))else name.split('_')[0];counts[stage]+=1
  m=meta[name]if name in meta else by[name];assert sha(ip)==m['input_sha256']and sha(op)==m['output_sha256']
  if name in by:assert all(m[k]==v for k,v in s.items()),name
  if s['exhaustive']:assert s['words']==math.prod(map(len,d['dom']))
  if ks:assert len(ks)==s['words']and sum(x['root_pruned']for x in ks)==s['root_pruned']and sum(x['hits']for x in ks)==s['hits']and sum(x['nodes']for x in ks)==s['nodes']
  for h in hs:
   assert sorted(h['q'])==list(range(83))and all(w in dm for w,dm in zip(h['w'],d['dom']))and all(f<0 or f==q for f,q in zip(d['fixed'],h['q']))
   assert encrypt('M61_A4',h['w'],h['q'],h['text'],d['A'])==d['ct'],name
   cc=[];err=[];groups={}
   for b,c in enumerate(d['crib']):
    total=0
    for t,x in enumerate(c):
     y=h['text'][b][t];n=pcost(x,y,d['A'],d['orth']);total+=n
     if x!=y:
      cc.append([b,t,x,y,n]);key=(t,tuple(d['ct'][b][:t+1]),x,y,n);groups.setdefault(key,[]).append([b,t])
    err.append(total)
   if d['fault']:
    faultw+=1;assert max(err,default=0)>d['e']or cc!=h.get('corrections',cc)or err!=h.get('errors',err);continue
   assert max(err,default=0)<=d['e'],(name,err)
   if d['e']or d['orth']:assert cc==h['corrections']and err==h['errors']
   valid+=1;chars+=sum(map(len,h['text']))
   witnesses.append(dict(call=name,A=d['A'],key=dict(w=h['w'],q=h['q']),text=h['text'],path_paid=err,corrected_crib=[dict(coordinates=v,supplied=x,recovered=y,paid_cost=n,reset_prefix_sha256=digest(pre))for(t,pre,x,y,n),v in groups.items()]))
  rows.append(dict(name=name,stage=stage,A=d['A'],e=d['e'],fault=d['fault'],status=s['status'],hits=len(hs),input_sha256=sha(ip),output_sha256=sha(op)))
 assert set(by)|set(meta)=={x['name']for x in rows}
 assert {p.stem for p in(G/'inputs').glob('*.in')}==set(by)
 pins=read(R/'PINS1008.json')['pins']
 for p in pins:assert sha(p['path'])==p['sha256']and Path(p['path']).stat().st_size==p['bytes']
 planned={j['name']:j for jp in G.glob('*_jobs.json')for j in read(jp)};seals=unrun=0
 for p in R.glob('*OUTPUT_SEAL*.json'):
  for x in read(p)['outputs']:assert sha(G/'outputs'/(x['name']+'.jsonl'))==x['sha256'];seals+=1
 for p in R.glob('*INPUT_SEAL*.json'):
  obj=read(p)
  for x in obj.get('answers',[]):assert sha(ROOT/x['path'])==x['sha256']
  for x in obj.get('jobs',obj.get('packets',[])):
   ip=G/'inputs'/(x['name']+'.in');d=parse_input(ip)if ip.exists()else planned[x['name']]
   unrun+=not ip.exists();assert digest([d['ct'],d['crib']])==x['sha256'];seals+=1
 interrupted=[];partial_witnesses=0;revision=read(R/'REVISION1008.json')
 for key in ['aborted_files','control_attempt_interrupted_files','v2_interrupted_files']:
  for f in revision.get(key,[]):assert sha(ROOT/f['path'])==f['sha256']and(ROOT/f['path']).stat().st_size==f['bytes']
 for ip in sorted((G/'development_interrupted').glob('*.in')):
  op=ip.with_suffix('.jsonl');d=parse_input(ip);rr=[]
  for line in op.read_text().splitlines():
   try:rr.append(json.loads(line))
   except json.JSONDecodeError:assert line==op.read_text().splitlines()[-1]
  hh=[h for h in rr if 'q'in h]
  for h in hh:
   assert sorted(h['q'])==list(range(83))and all(w in dm for w,dm in zip(h['w'],d['dom']))and all(f<0 or f==q for f,q in zip(d['fixed'],h['q']))and encrypt('M61_A4',h['w'],h['q'],h['text'],d['A'])==d['ct']
   err=[sum(pcost(x,h['text'][b][t],d['A'],d['orth'])for t,x in enumerate(c))for b,c in enumerate(d['crib'])];assert max(err,default=0)<=d['e']
   cc=[[b,t,x,h['text'][b][t],pcost(x,h['text'][b][t],d['A'],d['orth'])]for b,c in enumerate(d['crib'])for t,x in enumerate(c)if x!=h['text'][b][t]]
   if d['e']or d['orth']:assert cc==h['corrections']and err==h['errors']
   partial_witnesses+=1;chars+=sum(map(len,h['text']));witnesses.append(dict(call=ip.stem,development_only=True,key=dict(w=h['w'],q=h['q']),text=h['text'],path_paid=err,corrected_crib=cc))
  interrupted.append(dict(name=ip.stem,status='INTERRUPTED_DEVELOPMENT_NO_CREDIT',witnesses=len(hh),input_sha256=sha(ip),output_sha256=sha(op)))
 write(G/'CORRECTED_WITNESSES1008.json',witnesses);write(G/'CALL_RECOUNT1008.json',rows+interrupted)
 out=dict(status='PASS',total_native_calls=len(rows)+len(interrupted),completed_native_calls=len(rows),interrupted_development_calls=len(interrupted),logged_calls=len(by),stage0_calls=len(meta),stage_counts=dict(counts),valid_physically_reencrypted_witnesses=valid+partial_witnesses,accepted_model_witnesses=valid,development_partial_physical_witnesses=partial_witnesses,physical_characters=chars,intentional_budget_invalid_fault_witnesses=faultw,pins_unchanged=len(pins),seals_verified=seals,planned_unrun=unrun,caps=sum(x['status']=='UNKNOWN'for x in rows),native_search_seconds=native,logged_wall_seconds=sum(x['wall_seconds']for x in logged),logged_cpu_seconds=sum(x['cpu_seconds']for x in logged),all_calls_accounted=True,all_witnesses_physically_checked=True,eye_coverage=eye_coverage(logged),call_inventory_sha256=sha(G/'CALL_RECOUNT1008.json'),witness_packet_sha256=sha(G/'CORRECTED_WITNESSES1008.json'))
 pilot_alternatives();ladder_alternatives();write(R/'RECOUNT1008.json',out);clock('stage7_recount_checkpoint',calls=len(rows),witnesses=valid)
if __name__=='__main__':main()
