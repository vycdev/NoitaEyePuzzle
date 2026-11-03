"""Only the pushed step971 one-shot Eye calls; never an earlier runner."""
from alph971_ops import *
from alph971_nulls import null904
from alph971_nullcheck import certcheck
from alph971_null959 import independent_blocks,certificate as cert959
def load_eye(fr):
 assert not(R/'EYE_ACCESS.json').exists(),'NO_SECOND_PACKET_ACCESS'
 cache=ROOT/fr['cache'];out=G/'EYE_INPUT.json';raw_reads=0
 if cache.exists():
  raw=cache.read_bytes();assert hashlib.sha256(raw).hexdigest()==fr['packet_sha256'];out.write_bytes(raw)
 else:
  write(R/'RAW_READ_STARTED.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),one_read=True));raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08';data=json.loads(raw)['messages'];write(out,dict(ciphertext=[data[n]['values'][1:]for n in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']]));raw_reads=1
 assert sha(out)==fr['packet_sha256'];ct=read(out)['ciphertext'];validate_framing(ct);assert set(flatten(ct))==set(range(83));assert all(a!=b for row in ct for a,b in zip(row,row[1:]));write(R/'EYE_ACCESS.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),raw_reads=raw_reads,sha256=sha(out),bytes=out.stat().st_size,freeze_pushed=True,commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()));return ct
def candidate(cell,out,ct):
 report=['# EYE_CANDIDATE — Tier 2',cell['cell'],'Every complete text below independently re-encrypts all nine bodies. Readability is assessed separately.']
 for h in out['hits']:
  assert physical(cell['model'],len(ALPH[cell['alphabet']]),h['key'],h['plaintext'])==ct
  report.append('Key '+json.dumps(h['key']));report.extend(f'Body {b}: '+''.join(ALPH[cell['alphabet']][x]for x in row)for b,row in enumerate(h['plaintext']))
 (R/'EYE_CANDIDATE.md').write_text('\n\n'.join(report)+'\n');(ROOT/'notes/ALPHABET_EYE_20261103.md').write_text('\n\n'.join(report)+'\n');write(R/'CANDIDATE_STOP.json',dict(cell=cell['cell'],tier=2,stop_remaining_work=True,containment_broken=cell['group']=='A30P_REPLAY'));print('EYE_CANDIDATE '+cell['cell'],flush=True)
def main():
 clock('stage4_before');pushed(R/'EYE_FREEZE971.json');pushed(R/'EYE_RUN971.md');fr=read(R/'EYE_FREEZE971.json');assert read(R/'FRESHNESS971.json')['label']=='FRESHNESS_PASS'
 for p,h in fr['runtime_files'].items():assert sha(ROOT/p)==h,('RUNTIME_CHANGED',p)
 for n,h in fr['binaries'].items():assert sha(G/n)==h
 ct=load_eye(fr);rows=[];certs=[];seals=[];depths=[];blocks959=independent_blocks(ct)
 for cell in fr['cells']:
  clock('eye_cell_before',cell=cell['cell'])
  if(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()>=8400:
   rows.append(dict(cell=cell['cell'],group=cell['group'],label='DEFERRED',eye_calls=0,reason='2h20 stop-new-cell boundary',draft=cell));write(R/'EYE_RESULTS.json',dict(rows=rows));continue
  name=cell['cell'];nulls=[];blocked=False
  for i,seed in enumerate(cell['null_seeds']):
   null,cert=null904(ct,seed)
   if null is None:blocked=True;nulls.append(dict(seed=seed,label='NULL_BUILD_BLOCKED',certificate=cert));break
   certcheck(ct,null,cert);independent=cert959(ct,null,cert['permutation'],blocks959);assert independent['label']=='NULL_CERTIFIED';assert len(blocks959)==cert['protected_spans'];certs.append(dict(cell=name,index=i,certificate=cert,independent959=independent));write(R/'EYE_NULL_CERTIFICATES.json',dict(rows=certs));label=f'EYE_{name}_N{i}';inp=dict(model=cell['model'],alphabet=cell['alphabet'],ciphertext=null);write(G/'inputs'/f'{label}.json',inp);p=G/'outputs'/f'{label}.json';assert not p.exists(),('NO_RERUN',label);out=solve(inp);write(p,out);seals.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p)));write(R/'EYE_OUTPUT_SEAL.json',dict(rows=seals));dep=diagnostic(inp,out);nulls.append(dict(seed=seed,legal=len(out['hits']),status=out['status'],prefix=dep,certificate_sha256=digest(cert),output=str(p.relative_to(ROOT))))
   if out['hits']or out['status']!='EXHAUSTIVE':blocked=True;break
  if blocked:
   label='NULL_ACCEPTS'if any(r.get('legal',0)for r in nulls)else'NULL_INCOMPLETE';rows.append(dict(cell=name,group=cell['group'],label=label,eye_calls=0,nulls=nulls));write(R/'EYE_RESULTS.json',dict(rows=rows));clock('eye_cell_checkpoint',cell=name,label=label);continue
  label=f'EYE_{name}';inp=dict(model=cell['model'],alphabet=cell['alphabet'],ciphertext=ct);write(G/'inputs'/f'{label}.json',inp);p=G/'outputs'/f'{label}.json';assert not p.exists();write(R/f'EYE_STARTED_{name}.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),one_call=True,four_nulls_empty=True));out=solve(inp);write(p,out);seals.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p)));write(R/'EYE_OUTPUT_SEAL.json',dict(rows=seals))
  # The legal-key decision precedes every prefix/readability/audit operation.
  if out['hits']:
   candidate(cell,out,ct);rows.append(dict(cell=name,group=cell['group'],label='EYE_CANDIDATE',eye_calls=1,legal=len(out['hits']),nulls=nulls,containment_broken=cell['group']=='A30P_REPLAY'));write(R/'EYE_RESULTS.json',dict(rows=rows));clock('stage4_candidate_stop',cell=name);return
  dep=diagnostic(inp,out);mn=[min(n['prefix']['depths'][b]for n in nulls)for b in range(9)];mx=[max(n['prefix']['depths'][b]for n in nulls)for b in range(9)];exact=[dep['exact'][b]and all(n['prefix']['exact'][b]for n in nulls)for b in range(9)];dr=dict(cell=name,Eye=dep,null_min=mn,null_max=mx,comparison_exact=exact,W3=dict(body=5,eye=dep['depths'][5],null_min=mn[5],null_max=mx[5],exact=exact[5]),report_only=True);depths.append(dr);write(R/'DEPTH.json',dict(rows=depths,report_only=True,W3_body=5));row=dict(cell=name,group=cell['group'],model=cell['model'],alphabet=cell['alphabet'],label='EYE_EMPTY'if out['status']=='EXHAUSTIVE'else'EYE_INCOMPLETE',eye_calls=1,legal=0,status=out['status'],nulls=nulls,output=str(p.relative_to(ROOT)),seconds=out['seconds']);rows.append(row);write(R/'EYE_RESULTS.json',dict(rows=rows));clock('eye_cell_checkpoint',cell=name,label=row['label'])
 clock('stage4_checkpoint',eye_calls=sum(r['eye_calls']for r in rows),labels=dict(collections.Counter(r['label']for r in rows)))
if __name__=='__main__':stage('Eye_calls',main)
