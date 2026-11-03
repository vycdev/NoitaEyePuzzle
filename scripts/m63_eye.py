"""Stage5 only. Freeze is a read-only-to-Eyes operation; run authenticates release."""
from m63_campaign import account,files
from m63_common import *
from m63_models import *
from m63_search import solve,compare
from m63_nulls import null904
def freeze():
 models=[r['model']for r in read(R/'GATE_RESULTS.json')['rows']if r['label']=='GATE_PASSES']
 models=[m for m in RANK if m in models];rows=[dict(model=m,null_seeds=[953900000+4*j+i for i in range(4)])for j,m in enumerate(models)]
 doc=dict(before_eye_access=True,models=models,rows=rows,files=files(),gate_freeze_sha256=sha(R/'GATE_FREEZE.json'),gate_results_sha256=sha(R/'GATE_RESULTS.json'),gate_recounts_sha256=sha(R/'GATE_RECOUNTS.json'),gate_certificates_sha256=sha(R/'GATE_EQUIVALENCE_CERTIFICATES.json'),binary_sha256=sha(G/'census953.dylib'),null_binary_sha256=sha(G/'null953.dylib'),framed_array_expected_sha256=read(R/'PINS.json')['framed_array_expected_sha256'],raw_expected_sha256=read(R/'PINS.json')['raw_sha256_from933'],utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),budget='Unchanged120s production+120s independent recount per call;130 total machine minutes,3.5awake hours. One serial numerical worker.',settings='Exactly the gate models, key domains, reset/continuous/body-rate/token/glyph settings, selection, A27v3 and success/legality checks. One shared933 raw read; one complete Eye search per passing model after four certified and empty matched Eye-parent nulls. No rerun after caps or readable output.',prior_information='Known nine lengths,83 labels,no adjacent repeats,36 shared opening forks and18 shifted isomorph blocks informed proposals/framing. All nine bodies are previously exposed; no fresh-message9 evidence claimed.',unexamined_prediction='Whether any legal key and admitted language exists in each frozen complete finite model domain on the Eye packet; per-body maximum legal prefix compared with four map-preserving Eye-parent nulls.')
 write(R/'EYE_FREEZE.json',doc)
 (R/'EYE_RUN_M63.md').write_text('# Marathon63 single Eye-run release\n\n'+json.dumps(doc,indent=2)+'\n\nThis protocol and EYE_FREEZE.json must be committed and pushed before raw Eye access. No Stage0–4 code reads raw Eye input. Stop further scientific work if any admitted Eye output reads as language; record every admitted key and full text with the release commit. A cap or failed null control never counts as EYE_EMPTY.\n')
 clock('stage5_freeze_ready',models=models)
def authenticate():
 fr=read(R/'EYE_FREEZE.json')
 for p,s in fr['files'].items():assert sha(ROOT/p)==s,('FROZEN_FILE_CHANGED',p)
 for filename in['EYE_RUN_M63.md','EYE_FREEZE.json']:
  rel=str((R/filename).relative_to(ROOT));committed=subprocess.check_output(['git','show','HEAD:'+rel]);pushed=subprocess.check_output(['git','show','origin/main:'+rel]);assert committed==pushed==(R/filename).read_bytes(),'FREEZE_NOT_COMMITTED_AND_PUSHED'
 assert sha(G/'census953.dylib')==fr['binary_sha256']and sha(G/'null953.dylib')==fr['null_binary_sha256']
 return fr,subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
def run():
 fr,release=authenticate();assert not(R/'RAW_READ_STARTED.json').exists(),'NO_SECOND_RAW_READ'
 if not fr['models']:
  write(R/'EYE_RESULTS.json',dict(rows=[],label='NOT_AUTHORIZED_NO_PASSING_GATES',raw_reads=0));return
 write(R/'RAW_READ_STARTED.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),release_commit=release,expected_raw_sha256=fr['raw_expected_sha256']))
 raw=(ROOT/'data/derived/messages.json').read_bytes() # Only raw Eye read, Stage5 after pushed release.
 assert hashlib.sha256(raw).hexdigest()==fr['raw_expected_sha256'];data=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[data[n]['values'][1:]for n in names]
 validate_framing(ct);assert all(type(x)is int and 0<=x<83 for row in ct for x in row);assert all(a!=b for row in ct for a,b in zip(row,row[1:]));assert len(set(flatten(ct)))==83;assert digest(ct)==fr['framed_array_expected_sha256']
 write(G/'inputs/EYE_INPUT.json',dict(ciphertext=ct));write(R/'INPUT_RECEIPT.json',dict(release_commit=release,raw_reads=1,source_sha256=hashlib.sha256(raw).hexdigest(),framed_array_sha256=digest(ct),lengths=L,names=names,framing='originalc1 onward; dropc0; interleaved bodies; same gate settings',all_checks=True))
 results=[]
 for plan in fr['rows']:
  m=plan['model'];clock('stage5_before_machine',model=m);certs=[];nulls=[]
  for i,seed in enumerate(plan['null_seeds']):
   null,cert=null904(ct,seed);assert null is not None,('NULL_BUILD_BLOCKED',m,i,cert);assert cert['protected_spans']>=18,('LOST_HISTORICAL_BLOCKS',cert['protected_spans']);certs.append(cert);nulls.append(null)
   write(G/'inputs'/f'EYE_{m}_NULL{i}.json',dict(model=m,ciphertext=null))
  write(R/f'EYE_{m}_NULL_CERTIFICATES.json',dict(rows=certs,all_four_before_any_search=True))
  nrows=[]
  for i,null in enumerate(nulls):
   inp=dict(model=m,ciphertext=null);out=solve(inp);write(G/'outputs'/f'EYE_{m}_NULL{i}.json',out);audit=compare(inp,out);nrows.append(dict(case=i,legal=out['legal'],admitted=len(out['accepted_indices']),depths=out['depths'],status=out['status'],audit=audit))
  write(R/f'EYE_{m}_NULL_RESULTS.json',dict(rows=nrows))
  if any(n['admitted']or n['status']!='EXHAUSTIVE'for n in nrows):
   results.append(dict(model=m,label='NULL_ACCEPTS'if any(n['admitted']for n in nrows)else'INCOMPLETE',nulls=nrows,eye_searches=0));continue
  assert not(R/f'EYE_{m}_STARTED.json').exists(),'NO_SECOND_EYE_SEARCH'
  write(R/f'EYE_{m}_STARTED.json',dict(release_commit=release,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),one_search=True))
  inp=dict(model=m,ciphertext=ct);out=solve(inp);write(G/'outputs'/f'EYE_{m}.json',out);write(R/f'EYE_{m}_OUTPUT_SEAL.json',dict(sha256=sha(G/'outputs'/f'EYE_{m}.json'),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));audit=compare(inp,out)
  quotes=['# Marathon63 '+m+' admitted Eye outputs\n',f'Release commit: {release}\n']
  for index in out['accepted_indices']:
   c=out['candidates'][index];quotes.append('\nKey '+json.dumps(c['key'])+'\n\n'+'\n\n'.join(f'Body{b}: {s}'for b,s in enumerate(c['plaintext'])))
  if not out['accepted_indices']:quotes.append('\nNo admitted key or text.\n')
  (R/f'EYE_{m}_CANDIDATES.md').write_text('\n'.join(quotes))
  result=dict(model=m,label='EYE_CANDIDATE'if out['accepted_indices']else'EYE_EMPTY'if out['status']=='EXHAUSTIVE'else'INCOMPLETE',legal=out['legal'],admitted=len(out['accepted_indices']),domain=out['domain'],keys_tested=out['keys_tested'],eye_depths=out['depths'],null_depth_max=[max(n['depths'][b]for n in nrows)for b in range(9)],nulls=nrows,audit=audit,eye_searches=1,release_commit=release);results.append(result);write(R/f'EYE_{m}_RESULT.json',result)
  clock('stage5_machine_complete',model=m,label=result['label'],legal=out['legal'],admitted=len(out['accepted_indices']))
  if out['accepted_indices']:
   write(R/'READABLE_STOP.json',dict(model=m,release_commit=release,candidates=[out['candidates'][i]for i in out['accepted_indices']],instruction='Stop all other scientific work; inspect and report exact admitted text.'))
   break
 write(R/'EYE_RESULTS.json',dict(rows=results,raw_reads=1,release_commit=release))
if __name__=='__main__':account('stage5_'+sys.argv[1],globals()[sys.argv[1]])
