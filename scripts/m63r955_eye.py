"""One-shot Eye access only after an authenticated pushed freeze."""
from m63r955_common import *
from m63r955_nulls import null904
from m63r955_verify import certcheck
from m63r955_run import account

def solvers(group):
 if group=='REST':
  from m63r955_search import solve,compare
 else:
  from m63r955_gxsearch import solve,compare
 return solve,compare

def makefreeze(group):
 clock('stage1b_freeze_before'if group=='REST'else'stage3e_freeze_before')
 gate=read(R/f'{group}_RESULTS.json');models=[r['model']for r in gate['rows']if r['label']=='GATE_PASSES'];base=955900000 if group=='REST'else 955950000
 core=['common.py','models.py','source.py','search.py','independent.py','native.cpp','nulls.py','null_kernel.cpp','null_detect.cpp','readability.py','verify.py','eye.py']
 if group=='GX':core+=['gxmodels.py','gxsource.py','gxsearch.py','gxindependent.py','gxnative.cpp']
 files={str((ROOT/'scripts'/('m63r955_'+n)).relative_to(ROOT)):sha(ROOT/'scripts'/('m63r955_'+n))for n in core}
 pins=read(R/'PINS.json');fr=dict(group=group,models=models,rows=[dict(model=m,null_seeds=[base+4*j+i for i in range(4)])for j,m in enumerate(models)],files=files,gate_results_sha256=sha(R/f'{group}_RESULTS.json'),gate_recounts_sha256=sha(R/f'{group}_RECOUNTS.json'),equivalence_sha256=sha(R/f'{group}_EQUIVALENCE_CERTIFICATES.json'),cache_path=pins['framed_packet_path'],framed_packet_sha256=pins['framed_packet_sha256'],raw_access='Reuse authenticated933 cache only. Missing packet is a genuine external blocker; do not open raw source here.',solver='Same frozen gate settings, full finite key domain, canonical syntax, fixed A27v3.120s production+120s independent recount per call; zero legal keys in all4 certified nulls required before single Eye run.',nulls='Unchanged953 Eye-parent null builder; four distinct fixed seeds per model, all built and independently certified before any model search; no reroll.',prior_information='All nine inputs previously exposed. Known83 labels, no doubles,36 opening forks,18 copied spans informed proposal design. No held-out-body or family-level claim.',stop='Any legal Eye key is EYE_CANDIDATE, quote full decryptions and stop new work. Otherwise exhaustive0 legal is EYE_EMPTY.',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_eye_access=True)
 write(R/f'EYE_{group}_FREEZE.json',fr);name='EYE_RUN955_M63REST.md'if group=='REST'else'EYE_RUN955_GX.md'
 (R/name).write_text('# Step955 '+group+' single Eye runs\n\n'+json.dumps(fr,indent=2)+'\n\nThis exact freeze and every pinned source must be committed and pushed before this stage may read the authenticated packet.\n');clock('eye_freeze_checkpoint',group=group)

def run(group):
 fr=read(R/f'EYE_{group}_FREEZE.json');rel=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
 for p,h in fr['files'].items():
  assert sha(ROOT/p)==h,('FROZEN_SOURCE_CHANGED',p)
  assert subprocess.check_output(['git','show','origin/main:'+p])==(ROOT/p).read_bytes(),('NOT_PUSHED',p)
 fp=str((R/f'EYE_{group}_FREEZE.json').relative_to(ROOT));assert subprocess.check_output(['git','show','origin/main:'+fp])==(ROOT/fp).read_bytes(),'FREEZE_NOT_PUSHED'
 assert sha(R/f'{group}_RESULTS.json')==fr['gate_results_sha256'];assert not(R/f'EYE_{group}_CACHE_READ.json').exists(),'NO_REPEAT_STAGE_ACCESS'
 p=ROOT/fr['cache_path'];assert p.exists(),'AUTHENTICATED933_CACHE_MISSING';data=p.read_bytes();assert hashlib.sha256(data).hexdigest()==fr['framed_packet_sha256'];ct=json.loads(data)['ciphertext'];validate_framing(ct)
 assert len(set(flatten(ct)))==83 and all(type(x)is int and 0<=x<83 for row in ct for x in row)and all(x!=y for row in ct for x,y in zip(row,row[1:]))
 write(G/'inputs'/f'EYE_{group}_PARENT.json',dict(ciphertext=ct));write(R/f'EYE_{group}_CACHE_READ.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),release_commit=rel,cache_path=fr['cache_path'],sha256=hashlib.sha256(data).hexdigest(),raw_reads=0))
 solve,compare=solvers(group);results=[]
 for plan in fr['rows']:
  m=plan['model'];clock('eye_before_machine',model=m);certs=[];nulls=[]
  for i,seed in enumerate(plan['null_seeds']):
   null,cert=null904(ct,seed);assert null is not None,('NULL_BUILD_BLOCKED',m,i,cert);spans=certcheck(ct,null,cert);assert spans>=18;certs.append(dict(certificate=cert,independent_certified_spans=spans));nulls.append(null);write(G/'inputs'/f'EYE_{m}_NULL{i}.json',dict(model=m,ciphertext=null))
  write(R/f'EYE_{m}_NULL_CERTIFICATES.json',dict(rows=certs,all_four_before_search=True));nrows=[]
  for i,null in enumerate(nulls):
   inp=dict(model=m,ciphertext=null);out=solve(inp);write(G/'outputs'/f'EYE_{m}_NULL{i}.json',out);audit=compare(inp,out);nrows.append(dict(case=i,legal=out['legal'],admitted=len(out['accepted_indices']),depths=out['depths'],status=out['status'],audit=audit))
  write(R/f'EYE_{m}_NULL_RESULTS.json',dict(rows=nrows))
  if any(n['legal']or n['status']!='EXHAUSTIVE'for n in nrows):
   results.append(dict(model=m,label='NULL_ACCEPTS'if any(n['legal']for n in nrows)else'INCOMPLETE',nulls=nrows,eye_searches=0));continue
  assert not(R/f'EYE_{m}_STARTED.json').exists(),'NO_SECOND_EYE_SEARCH';write(R/f'EYE_{m}_STARTED.json',dict(release_commit=rel,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),one_search=True))
  inp=dict(model=m,ciphertext=ct);out=solve(inp);write(G/'outputs'/f'EYE_{m}.json',out);write(R/f'EYE_{m}_OUTPUT_SEAL.json',dict(sha256=sha(G/'outputs'/f'EYE_{m}.json'),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));audit=compare(inp,out)
  result=dict(model=m,label='EYE_CANDIDATE'if out['legal']else'EYE_EMPTY'if out['status']=='EXHAUSTIVE'else'INCOMPLETE',legal=out['legal'],admitted=len(out['accepted_indices']),domain=out['domain'],keys_tested=out['keys_tested'],eye_depths=out['depths'],null_depth_max=[max(n['depths'][b]for n in nrows)for b in range(9)],nulls=nrows,audit=audit,eye_searches=1,release_commit=rel);results.append(result);write(R/f'EYE_{m}_RESULT.json',result);clock('eye_machine_checkpoint',model=m,label=result['label'])
  lines=['# '+m+' Eye outputs','',f'Release commit: {rel}','']
  for c in out['candidates']:lines.extend(['Key '+json.dumps(c['key']),'',*['Body '+str(b)+': '+s+'\n'for b,s in enumerate(c['plaintext'])]])
  if not out['legal']:lines.append('No legal or admitted key.')
  (R/f'EYE_{m}_CANDIDATES.md').write_text('\n'.join(lines)+'\n')
  if out['legal']:
   write(R/'CANDIDATE_STOP.json',dict(model=m,candidates=out['candidates']));break
 write(R/f'EYE_{group}_RESULTS.json',dict(rows=results,release_commit=rel,raw_reads=0))
if __name__=='__main__':
 if sys.argv[1]=='freeze':makefreeze(sys.argv[2])
 elif sys.argv[1]=='run':account('eye_'+sys.argv[2],lambda:run(sys.argv[2]))
