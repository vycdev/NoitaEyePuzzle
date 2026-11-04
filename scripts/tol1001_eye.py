"""One frozen parent-menu run per gated alphabet; no tuning or Eye fitting."""
from tol1001_common import *
from tol1001_source import menus,validate_framing
from tol1001_search import call
from tol1001_fallback import expanded
from tol1001_nulls import null904
from tol1001_physical import replay
from tol1001_physical27 import replay as replay27

def seal_outputs(name,rows,**fields):
 p=G/(name+'.json');write(p,dict(outputs=[dict(name=s['name'],sha256=s['output_sha256'])for s in rows],**fields))
 write(R/(name+'.json'),dict(inventory_path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size,outputs_count=len(rows),**fields))

def freeze_check(f):
 assert sha(ROOT/'scripts/tol1001_engine.cpp')==f['solver_sha256'] and sha(G/'engine')==f['binary_sha256']
 assert sha(R/'ORTHOGRAPHY1001.md')==f['orthography_sha256']
 for name,h in f['script_hashes'].items():assert sha(ROOT/'scripts'/name)==h,('FROZEN SCRIPT CHANGED',name)
 for table in f['build']['tables']:assert sha(G/'tables'/f'{table["A"]}_{table["model"]}.actions')==table['sha256']

def hit_review(A,kind,index,ct,hits):
 records=[]
 for k,h in enumerate(hits):
  replay('M61_A4',h['w'],h['q'],h['text'],ct,A)
  if A==27:replay27('M61_A4',h['w'],h['q'],h['text'],ct)
  s,hh=call(f'WITNESS_{A}_{kind}_{index}_{k}','M61_A4',A,ct,h['text'],fixed=h['q'],domains=[[a]for a in h['w']],cap=60)
  assert s['exhaustive']and hh
  records.append(dict(A=A,kind=kind,parent_index=index,rule='M61_A4;free83cardnaming;exact frozen orthography variant,188letters',full_key=dict(w=h['w'],q=h['q']),corrections=[],text=[''.join(ABC[A][a]for a in b)for b in h['text']],independent_physical_reencryption=True,fixed_key_replay=True,commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()))
 write(R/'EYE_WITNESSES1001.json',records)
 note=ROOT/'notes/TOLERANT_CRIB_CONSUMER_20261104.md';prefix='# Eye witness: immediate independent replay\n\n'+json.dumps(records,indent=2,ensure_ascii=False)+'\n\n';note.write_text(prefix+(note.read_text()if note.exists()else''))
 print(canon(dict(EYE_WITNESSES=records)),flush=True)
 return records

def main():
 clock('stage4_before');f=read(R/'FREEZE1001.json');freeze_check(f);gate=read(R/'GATE1001_RESULT.json');authorized=gate['authorized'];out=[]
 assert not read(R/'FRESHNESS_CLOSE1001.json')['collisions']
 for j,A in enumerate([27,30]):
  if A not in authorized:continue
  cell=next(c for c in f['cells']if c['A']==A);check(cell['forecast_eye_seconds'],300);clock('stage4_alphabet_before',A=A)
  p=Path(f['packet']['path']);assert sha(p)==f['packet']['sha256'];ct=read(p)['ciphertext'];validate_framing(ct);real,decoy=menus(A)
  assert len(real)==2000 and len(decoy)==200
  access=R/f'EYE_ACCESS1001_{A}.json';assert not access.exists(),'one parent run only';write(access,dict(gate_passed=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),packet_sha256=sha(p),freeze_push=read(R/'FREEZE_PUSHED1001.json')))
  nulls=[];certs=[]
  for i in range(4):
   nul,cert=null904(ct,1001900000+4*j+i);assert nul is not None,cert;certs.append(cert);indices=sorted(random.Random(1001910000+100*j+i).sample(range(len(real)),500));nulls.append((i,nul,indices))
   write(G/'inputs'/f'eye_null_{A}_{i}.json',dict(ciphertext=nul,indices=indices))
  write(R/f'EYE_NULL_CERTIFICATES1001_{A}.json',certs);nullrows=[];blocked=False
  for i,nul,indices in nulls:
   for n,idx in enumerate(indices):
    ss,hh=expanded(f'EYE_NULL_{A}_n{i}_m{idx:04d}','M61_A4',A,nul,real[idx]);nullrows+=ss
    if hh or any(not s['exhaustive']for s in ss):blocked=True;break
    if(n+1)%100==0:clock('stage4_null_progress',A=A,null=i,parent_entries=n+1,engine_calls=len(nullrows))
   if blocked:break
  if blocked:
   result=dict(A=A,label='EYE_NULL_BLOCKED',real_parent_entries=0,decoy_parent_entries=0,null_parent_entries=len({re.sub(r'_v\d+$','',s['name'])for s in nullrows}),null_calls=len(nullrows),null_keys=sum(s['hits']for s in nullrows),caps=sum(not s['exhaustive']for s in nullrows),readable=False);out.append(result);write(R/'EYE1001_RESULT.json',dict(rows=out,authorized=authorized));continue
  seal_outputs(f'EYE_NULL_OUTPUT_SEAL1001_{A}',nullrows,all_exhaustive_empty=True)
  rows=[];counts=dict(real=0,decoy=0);found=[]
  for kind,entries in [('real',real),('decoy',decoy)]:
   for idx,entry in enumerate(entries):
    ss,hh=expanded(f'EYE_{A}_{kind}_m{idx:04d}','M61_A4',A,ct,entry);rows += [dict(kind=kind,index=idx,**s)for s in ss];counts[kind]+=1
    if hh:found=hit_review(A,kind,idx,ct,hh);break
    if(idx+1)%100==0:clock('stage4_eye_progress',A=A,kind=kind,parent_entries=idx+1,engine_calls=len(rows))
   if found:break
  caps=sum(not s['exhaustive']for s in rows);result=dict(A=A,model='M61_A4',fallback=True,e=0,shape=188,label='EYE_CANDIDATE'if found else'EYE_PARTIAL'if caps else'EYE_EMPTY',real_parent_entries=counts['real'],decoy_parent_entries=counts['decoy'],real_calls=sum(s['kind']=='real'for s in rows),decoy_calls=sum(s['kind']=='decoy'for s in rows),null_parent_entries=2000,null_calls=len(nullrows),keys=sum(s['hits']for s in rows),caps=caps,corrections=[],readable='ROOT_TEXT_REVIEW'if found else False)
  out.append(result);write(R/'EYE1001_RESULT.json',dict(rows=out,authorized=authorized));seal_outputs(f'EYE_OUTPUT_SEAL1001_{A}',rows);clock('stage4_alphabet_checkpoint',A=A,label=result['label'],calls=len(rows)+len(nullrows))
  if found:break
 clock('stage4_checkpoint')
if __name__=='__main__':main()
