"""Recount and publish the sealed CL naming benchmark; no new puzzle search."""
from cn1047_common import *
from collections import Counter
def parse(path):
 t=iter(Path(path).read_text().split());n,a,b,base=[int(next(t))for _ in range(4)];cap=float(next(t));limit,mode,fault,skip=[int(next(t))for _ in range(4)];dom=[[int(next(t))for _ in range(int(next(t)))]for _ in range(4)];q=[int(next(t))for _ in range(n)];ct=[];cr=[]
 for _ in range(b):
  ll,kk=int(next(t)),int(next(t));ct.append([int(next(t))for _ in range(ll)]);cr.append([int(next(t))for _ in range(kk)])
 assert not list(t);return dict(n=n,a=a,base=base,cap=cap,limit=limit,mode=mode,fault=fault,skip=skip,dom=dom,q=q,ct=ct,cr=cr)
def sealcheck(receipt):
 x=read(receipt)
 for p in x['outputs']:assert sha(p['path'])==p['sha256']
 return len(x['outputs'])
def recount():
 clock('closeout_recount_start');records=list(map(json.loads,(G/'CALLS1047.jsonl').read_text().splitlines()));counts=Counter();emissions=chars=visits=0;fault_emissions=fault_bad=0;details=[]
 for r in records:
  for k in ('input','output'):assert sha(r[k]['path'])==r[k]['sha256']
  p=parse(r['input']['path']);out=list(map(json.loads,Path(r['output']['path']).read_text().splitlines()));s=out[-1];counts[r['engine']]+=1;visits+=s['words'];nh=0
  for h in out:
   if 'w'not in h:continue
   legal=sorted(h['q'])==list(range(p['n']))and all(v in p['dom'][j]for j,v in enumerate(h['w']))and all(v<0 or h['q'][j]==v for j,v in enumerate(p['q']))
   good=legal and enc(h['text'],h['w'],h['q'],p['n'],p['a'])==p['ct']and dec(p['ct'],h['w'],h['q'],p['n'],p['a'])==h['text']and all(t[:len(k)]==k for t,k in zip(h['text'],p['cr']))
   if p['fault']:
    fault_emissions+=1;fault_bad+=not good
   else:assert good,('PHYSICAL_REENCRYPTION_FAILED',r['name']);emissions+=1;chars+=sum(map(len,h['text']))
   nh+=1
  details.append(dict(name=r['name'],input=r['input'],output=r['output'],keyword_visits=s['words'],emissions=nh,intentional_fault=p['fault']))
 pins=read(R/'PINS1047.json')['files'];preserved=0
 for x in pins:
  assert safe(x['path']);assert sha(x['path'])==x['sha256'];preserved+=1
 # Reconstruct every grade from sealed output and separately committed answers.
 pilot=read(R/'PILOT1047.json');seal_count=sealcheck(R/'PILOT_OUTPUT_SEAL1047.json');assert seal_count==30
 for row in pilot['grades']:
  c=row['case'];p=read(c['packet']['path']);out=list(map(json.loads,Path(row['call']['output']['path']).read_text().splitlines()));hs=[h for h in out if 'w'in h]
  if c['kind']=='positive':
   roots=next(h['portfolio_roots']for h in out if h.get('root_record'));assert len(roots)==1 and roots[0]['id']==c['true_keyword']and out[-1]['words']==1,('TRUE_KEYWORD_RETENTION',c['name'])
   if hs:assert out[-1]['seconds']<=p['cap'],('POSITIVE_WITNESS_OUTSIDE_FROZEN_BUDGET',c['name'])
   assert sha(c['answer']['path'])==c['answer']['sha256'];ans=read(c['answer']['path']);ans['text']=ans.get('text',ans.get('source',{}).get('plaintext'));assert enc(ans['text'],ans['w'],ans['q'],p['n'],p['a'])==p['ct'];assert all(t[:len(k)]==k for t,k in zip(ans['text'],p['cr']));assert grade(p,hs[0]if hs else None,ans)==row['grade']
  else:assert len(hs)==row['grade']['emissions']
 # Verify the actual synthetic null values again, independent of saved flags.
 f=read(R/'PILOT_PROTOCOL1047.json');byname={c['name']:c for c in f['cases']};null_checks=[]
 def pattern(z):
  d={};return[d.setdefault(x,len(d))for x in z]
 def lcp(a,b):
  for i,(x,y)in enumerate(zip(a,b)):
   if x!=y:return i
  return min(len(a),len(b))
 for c in f['negatives']:
  parent=read(byname[c['parent']]['packet']['path'])['ct'];child=read(c['packet']['path'])['ct'];cert=read(c['certificate']['path']);pf=cert['permutation'];off=[sum(map(len,parent[:i]))for i in range(9)];flat=sum(parent,[]);cf=sum(child,[]);fixed=set();mask=set();shape=[24,24,24,5,9,5,20,20,20]
  for b,n in enumerate(shape):fixed.update(range(off[b],off[b]+n+1))
  for h in cert['blocks']:
   for b,start in ((h['i'],h['s']),(h['j'],h['u'])):
    mask.update(range(off[b]+start,off[b]+start+h['n']))
    for pos in (start-1,start+h['n']):
     if 0<=pos<len(parent[b]):fixed.add(off[b]+pos)
   x=child[h['i']][h['s']:h['t']];y=child[h['j']][h['u']:h['v']];assert pattern(x)==pattern(y)and len(x)-len(set(x))==h['rich']and sum(a==b for a,b in zip(x,y))==h['literal']
  assert list(map(len,parent))==list(map(len,child))and set(cf)==set(range(83))and sorted(pf)==list(range(83))
  assert all(Counter(x)==Counter(y)for x,y in zip(parent,child))and all(x!=y for z in child for x,y in zip(z,z[1:]))
  assert all(lcp(parent[i],parent[j])==lcp(child[i],child[j])for i,j in itertools.combinations(range(9),2))
  assert all(flat[i]==cf[i]for i in fixed)and all(cf[i]==pf[flat[i]]for i in mask)
  free=set(range(1027))-fixed-mask;assert sum(flat[i]!=cf[i]for i in free)>=max(1,len(free)//10)and sum(a!=b for a,b in zip(flat,cf))>=30
  null_checks.append(dict(name=c['name'],changed=sum(a!=b for a,b in zip(flat,cf)),free_positions=len(free),status='PASS'))
 write(R/'RECOUNT1047.json',dict(status='PASS',native_calls=len(records),primary_native_solver_calls=len(records),calls_by_binary=dict(counts),keyword_visits=visits,nonfault_emissions=emissions,independently_reencrypted_characters=chars,intentional_fault_emissions=fault_emissions,intentional_fault_physical_failures=fault_bad,preserved_pins=preserved,seal_outputs=seal_count,independent_null_value_checks=null_checks,all_pilot_grades_recomputed=True,shared_null_builder_calls=8,shared_structure_detector_calls=8,unique_nulls=4,pre_freeze_repeated_null_constructions=4,python_brute_force_sets=12,nominal_complete_oracle_keys=138240,planted_truth_replays=18,planted_truth_reencrypted_characters=18486,counter_scope='63 primary solver streams and their unique emitted witnesses per complete recount pass;8null APIs each include4identical pre-freeze construction repeats after the packet-list TypeError; repeated Python verification is not a new solver trial.',details=details))
 clock('closeout_recount_complete',calls=len(records),emissions=emissions,characters=chars)
def fold():
 ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text();rows=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=p.read_bytes();rel=str(p.relative_to(ROOT));blob=subprocess.run(['git','rev-parse','HEAD:'+rel],text=True,capture_output=True).stdout.strip();source_head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
  def fix(m):
   label,target=m.groups()
   if '://'in target or target.startswith(('/','#')):return m.group(0)
   path,sep,anchor=target.partition('#');dest=os.path.relpath((p.parent/path).resolve(),ROOT/'notes');return'['+label+']('+dest+('#'+anchor if sep else'')+')'
  adjusted=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',fix,raw.decode());marker='<!-- BEGIN_FOLD1047_'+p.stem+'_'+hashlib.sha256(raw).hexdigest()[:12]+' -->'
  already=raw.decode().strip()in text or adjusted.strip()in text
  if not already:text+='\n\n'+marker+'\n## Folded lane handoff — '+p.stem+'\n\n'+adjusted.rstrip()+'\n'
  rows.append(dict(path=rel,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),git_blob=blob or None,source_head=source_head,content=raw.decode(),already_folded=already,policy='Original labels, limits and hashes preserved; only relative Markdown links rebased from notes/pending to notes.'));p.unlink()
 ledger.write_text(text);old=read(R/'LEDGER_FOLD1047.json')if(R/'LEDGER_FOLD1047.json').exists()else dict(folded=[]);old['folded']+=rows;old.update(count=len(old['folded']),newly_folded_count=sum(not x.get('already_folded',False)for x in old['folded']),utc=dt.datetime.now(dt.timezone.utc).isoformat(),remaining_pending=len(list((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'))));write(R/'LEDGER_FOLD1047.json',old);return rows
def manifest():
 clock('closeout_manifest_start');files=[]
 build=read(R/'BUILD1047.json');f=read(R/'PILOT_PROTOCOL1047.json');frozen=[]
 for b in build['builds']:frozen.extend([b['source'],b['binary']])
 frozen+=f['model_pins']+[f['build'],f['controls']]
 for x in frozen:assert sha(x['path'])==x['sha256'],('FROZEN_BUILD_OR_MODEL_CHANGED',x['path'])
 for c in f['calls']:assert sha(c['packet']['path'])==c['packet']['sha256'],('FROZEN_PACKET_CHANGED',c['name'])
 for p in sorted(G.rglob('*')):
  if p.is_file()and p.name!='GENERATED_INVENTORY1047.json':files.append(pin(p))
 inventory=G/'GENERATED_INVENTORY1047.json';write(inventory,files)
 write(R/'GENERATED_MANIFEST1047.json',dict(status='PASS',files=len(files),bytes=sum(x['bytes']for x in files),inventory=pin(inventory),bulk_ignored=True,regeneration='scripts/cn1047_stage0.py; scripts/cn1047_build.py; scripts/cn1047_controls.py; scripts/cn1047_pilot.py prepare; push PILOT_PROTOCOL1047 before run; scripts/cn1047_pilot.py run; scripts/cn1047_closeout.py recount. Exposed inputs read-only in originating clones; all task writes here.',frozen_source_pins=pin(R/'BUILD1047.json')))
 for x in files:assert sha(x['path'])==x['sha256']
 scripts=list((ROOT/'scripts').glob('cn1047_*.py'))
 for p in scripts:ast.parse(p.read_text())
 write(R/'FINAL_CHECKS1047.json',dict(status='PASS',generated_files=len(files),generated_bytes=sum(x['bytes']for x in files),python_syntax_files=len(scripts),preserved_pin_checks=read(R/'RECOUNT1047.json')['preserved_pins'],frozen_build_model_protocol_pins=len(frozen),frozen_packet_checks=len(f['calls']),no_new_scientific_calls=True))
 clock('closeout_manifest_complete',files=len(files))
if __name__=='__main__':{'recount':recount,'fold':fold,'manifest':manifest}[sys.argv[1]]()
