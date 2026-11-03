"""One-shot cached933 continuation after the serialized-packet hash precheck bug."""
from m63_eye import authenticate
from m63_campaign import account
from m63_common import *
from m63_search import solve,compare
from m63_nulls import null904

def resume():
 fr,release=authenticate();repair=read(R/'EYE_ADAPTER_REPAIR_FREEZE.json')
 for p,h in repair['files'].items():
  assert sha(ROOT/p)==h
  assert subprocess.check_output(['git','show','origin/main:'+p])==(ROOT/p).read_bytes(),'REPAIR_NOT_PUSHED'
 assert(R/'RAW_READ_STARTED.json').exists()and not(R/'CACHE_READ_STARTED.json').exists(),'ONE_RAW_READ_ALREADY_CONSUMED'
 assert not any((R/f'EYE_{m}_STARTED.json').exists()for m in fr['models']),'NO_EYE_SEARCH_BEFORE_REPAIR'
 write(R/'CACHE_READ_STARTED.json',dict(release_commit=release,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),source=repair['cache_path'],no_second_raw_read=True))
 data=(ROOT/repair['cache_path']).read_bytes();assert hashlib.sha256(data).hexdigest()==fr['framed_array_expected_sha256'];ct=json.loads(data)['ciphertext'];write(G/'inputs/EYE_INPUT.json',dict(ciphertext=ct));assert sha(G/'inputs/EYE_INPUT.json')==fr['framed_array_expected_sha256']
 validate_framing(ct);assert all(type(x)is int and 0<=x<83 for row in ct for x in row);assert len(set(flatten(ct)))==83;assert all(a!=b for row in ct for a,b in zip(row,row[1:]))
 write(R/'INPUT_RECEIPT.json',dict(release_commit=release,original_release_commit=read(R/'RAW_READ_STARTED.json')['release_commit'],raw_reads=1,cache_reads=1,cache_path=repair['cache_path'],framed_packet_sha256=sha(G/'inputs/EYE_INPUT.json'),ciphertext_canonical_digest=digest(ct),raw_expected_sha256=fr['raw_expected_sha256'],lengths=L,structural_checks=True,adapter_repair='Only hash serialization corrected; original raw source SHA and all structural checks had passed. No production search preceded repair.'))
 results=[]
 for plan in fr['rows']:
  m=plan['model'];clock('stage5_before_machine',model=m);certs=[];nulls=[]
  for i,seed in enumerate(plan['null_seeds']):
   null,cert=null904(ct,seed);assert null is not None,('NULL_BUILD_BLOCKED',m,i,cert);assert cert['protected_spans']>=18;certs.append(cert);nulls.append(null);write(G/'inputs'/f'EYE_{m}_NULL{i}.json',dict(model=m,ciphertext=null))
  write(R/f'EYE_{m}_NULL_CERTIFICATES.json',dict(rows=certs,all_four_before_any_search=True));nrows=[]
  for i,null in enumerate(nulls):
   inp=dict(model=m,ciphertext=null);out=solve(inp);write(G/'outputs'/f'EYE_{m}_NULL{i}.json',out);audit=compare(inp,out);nrows.append(dict(case=i,legal=out['legal'],admitted=len(out['accepted_indices']),depths=out['depths'],status=out['status'],audit=audit))
  write(R/f'EYE_{m}_NULL_RESULTS.json',dict(rows=nrows))
  if any(n['admitted']or n['status']!='EXHAUSTIVE'for n in nrows):
   results.append(dict(model=m,label='NULL_ACCEPTS'if any(n['admitted']for n in nrows)else'INCOMPLETE',nulls=nrows,eye_searches=0));continue
  assert not(R/f'EYE_{m}_STARTED.json').exists();write(R/f'EYE_{m}_STARTED.json',dict(release_commit=release,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),one_search=True))
  inp=dict(model=m,ciphertext=ct);out=solve(inp);write(G/'outputs'/f'EYE_{m}.json',out);write(R/f'EYE_{m}_OUTPUT_SEAL.json',dict(sha256=sha(G/'outputs'/f'EYE_{m}.json'),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));audit=compare(inp,out)
  lines=['# Marathon63 '+m+' admitted Eye outputs\n',f'Release commit: {release}\n']
  for i in out['accepted_indices']:
   c=out['candidates'][i];lines.append('Key '+json.dumps(c['key'])+'\n\n'+'\n\n'.join(f'Body{b}: {s}'for b,s in enumerate(c['plaintext'])))
  if not out['accepted_indices']:lines.append('No admitted key or text.\n')
  (R/f'EYE_{m}_CANDIDATES.md').write_text('\n'.join(lines));result=dict(model=m,label='EYE_CANDIDATE'if out['accepted_indices']else'EYE_EMPTY'if out['status']=='EXHAUSTIVE'else'INCOMPLETE',legal=out['legal'],admitted=len(out['accepted_indices']),domain=out['domain'],keys_tested=out['keys_tested'],eye_depths=out['depths'],null_depth_max=[max(n['depths'][b]for n in nrows)for b in range(9)],nulls=nrows,audit=audit,eye_searches=1,release_commit=release);results.append(result);write(R/f'EYE_{m}_RESULT.json',result);clock('stage5_machine_complete',model=m,label=result['label'],legal=out['legal'],admitted=len(out['accepted_indices']))
  if out['accepted_indices']:
   write(R/'READABLE_STOP.json',dict(model=m,release_commit=release,candidates=[out['candidates'][i]for i in out['accepted_indices']]));break
 write(R/'EYE_RESULTS.json',dict(rows=results,raw_reads=1,cache_reads=1,release_commit=release))
if __name__=='__main__':account('stage5_cached_continuation',resume)
