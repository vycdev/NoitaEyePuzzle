"""Independent replay audit: public targets and saved value streams only."""
import hashlib,json,re,unicodedata,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; OUT=Path(__file__).resolve().parent
PROD=ROOT/'results'/'observable_reset_replay_v1'
AKI=ROOT/'scripts'/'aki_25cell_source_screen.py'
LENGTHS=(98,102,117,101,136,123,118,119); PHASES=(0,1,2,0,1,2,0,1)
SPECS={
 'English':{'path':'data/reference_texts/kalevala_english_pg5186.txt','sha256':'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017','alphabet':'ABCDEFGHIKLMNOPQRSTUVWXYZ','coverage':22},
 'Finnish':{'path':'data/reference_texts/kalevala_finnish_pg7000.txt','sha256':'23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631','alphabet':'ABCDEFGHIJKLMNOPQRSTUVÅÄÖ','coverage':19}}
def sha(b):return hashlib.sha256(b).hexdigest()
def filehash(p):return sha(p.read_bytes())
def pin(p):return {'path':str(p.resolve()),'sha256':filehash(p)}
def write_x(p,obj):
 with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
def normalize_independent(raw,alphabet):
 text=raw.decode('utf-8-sig')
 starts=list(re.finditer(r'^\*\*\* START OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$',text,re.M))
 ends=list(re.finditer(r'^\*\*\* END OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$',text,re.M))
 if len(starts)!=1 or len(ends)!=1 or starts[0].end()>=ends[0].start():raise ValueError('Gutenberg envelope invalid')
 inner=text[starts[0].end():ends[0].start()]
 upper=unicodedata.normalize('NFC',unicodedata.normalize('NFC',inner).upper())
 kept=''.join(c for c in upper if c in alphabet)
 return unicodedata.normalize('NFC',kept)
def main():
 started=json.loads((OUT/'STARTED.json').read_text(encoding='utf-8'))
 if started['status']!='STARTED' or filehash(Path(__file__))!=started['pins']['audit_source']['sha256']:raise RuntimeError('audit source/start pin failed')
 for tag in ('producer_driver','producer_started','producer_execution','producer_completion','producer_english_result','producer_finnish_result','state_interpreter'):
  p=Path(started['pins'][tag]['path'])
  if filehash(p)!=started['pins'][tag]['sha256']:raise RuntimeError('producer pin mismatch '+tag)
 execp=OUT/'EXECUTION_STARTED.json'
 write_x(execp,{'status':'EXECUTION_STARTED','audit_started_sha256':filehash(OUT/'STARTED.json'),'audit_source_sha256':filehash(Path(__file__)),'note':'created exclusively before public text reads'})
 completion=json.loads((PROD/'COMPLETION.json').read_text(encoding='utf-8'))
 if completion['status']!='COMPLETED':raise RuntimeError('producer completion not successful')
 aki_spec=None
 import importlib.util
 sp=importlib.util.spec_from_file_location('pinned_scalar_interpreter',AKI);aki=importlib.util.module_from_spec(sp);sp.loader.exec_module(aki)
 outputs={};
 for lang,spec in SPECS.items():
  raw=(ROOT/spec['path']).read_bytes()
  if sha(raw)!=spec['sha256']:raise RuntimeError('public source expected hash mismatch '+lang)
  norm=normalize_independent(raw,spec['alphabet'])
  split=(4*len(norm))//5;target=norm[split:split+914]
  if len(target)!=914:raise RuntimeError('fixed target not 914 chars')
  result=json.loads((PROD/(lang.lower()+'_result.json')).read_text(encoding='utf-8'))
  if result['source_sha256']!=spec['sha256']:raise RuntimeError('producer recorded another source')
  if (result['normalized_length'],result['training_prefix_length'],result['target_start'],result['target_end'])!=(len(norm),split,split,split+914):raise RuntimeError('target offset/normalization metadata mismatch')
  key=tuple(reversed(spec['alphabet'])); chunks=[];pos=0;union=set(); body_audits=[]
  for i,(n,phase,vals) in enumerate(zip(LENGTHS,PHASES,result['values_by_body'])):
   if len(vals)!=n or any(type(v)is not int or not 0<=v<=82 for v in vals):raise RuntimeError('saved value domain/length error')
   plain=target[pos:pos+n];pos+=n
   ids,taps=aki.simulate(tuple(range(25)),vals,phase)
   decoded=''.join(key[x] for x in ids); expected=plain
   if decoded!=expected:raise RuntimeError(f'exact plaintext mismatch {lang} body {i}')
   meta=result['body_results'][i]
   if meta['phase']!=phase or meta['events']!=n or meta['literal_replay']!='PASS' or meta['exact_target_plaintext']!='PASS':raise RuntimeError('producer body metadata mismatch')
   if meta['target_sha256']!=sha(plain.encode('utf-8')) or meta['decoded_sha256']!=sha(decoded.encode('utf-8')):raise RuntimeError('body digest metadata mismatch')
   idsset=set(ids);union.update(idsset); chunks.append({'body_index':i,'length':n,'phase':phase,'value_count':len(vals),'identity_domain_min':min(ids),'identity_domain_max':max(ids),'identity_count':len(idsset),'target_sha256':sha(plain.encode('utf-8')),'decoded_sha256':sha(decoded.encode('utf-8')),'exact_match':True})
  coverage=len(union)
  if coverage!=spec['coverage'] or coverage!=result['observed_identity_count']:raise RuntimeError('identity coverage mismatch')
  if result['all_bodies_literal_replay']!='PASS' or result['all_target_plaintext_exact']!='PASS':raise RuntimeError('producer top-level status differs')
  outputs[lang]={'public_sha256':spec['sha256'],'normalized_length':len(norm),'target_start':split,'target_end':split+914,'target_events':len(target),'coverage':coverage,'expected_coverage_diagnostic':spec['coverage'],'bodies':chunks,'target_sha256':sha(target.encode('utf-8')),'full_exact_match':True}
 result={'status':'PASS_INDEPENDENT_LITERAL_REPLAY','independence_scope':'Public normalization reimplemented directly from pinned helper definition. Stream replay uses the prior independently validated scalar apply_literal_lua interpreter from the pinned Aki source; this audit independently parses saved streams and compares every output to public target. It does not independently derive the state transition table.','known_key':'reversed 25-character language alphabet','phases':list(PHASES),'domain':[0,82],'languages':outputs,'producer_completion_sha256':filehash(PROD/'COMPLETION.json'),'audit_source_sha256':filehash(Path(__file__))}
 write_x(OUT/'AUDIT_RESULT.json',result)
 print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
