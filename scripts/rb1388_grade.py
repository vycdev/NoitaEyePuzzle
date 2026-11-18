"""Answer-side development grading; refuses access before Stage1 output seal."""
from rb1388_run import *

def answer(tag):
 hand=read(ROOT/'results/bank2_1358_20261117/FRESH_HANDOFF.json');entry=next(v for v in hand['cases'] if v['tag']==tag)
 if tag=='gate_null':return None
 path=Path(entry['answer_origin_absolute']);assert path.is_relative_to(ROOT);assert pin(path)['sha256']==entry['answer_seal']['sha256'];return read(path)

def verifyworker(spec,out):
 beg=awake();c=read(spec);p=parse_input(c['input']);allowed=[set(b) for b in bankread(c['bank'])];count=0;messages=0;chars=0;rows=[]
 def process(rows):
  nonlocal count,messages,chars
  if not rows:return
  auditbatch([r['witness'] for r in rows],p,allowed);keys=[r['witness'] for r in rows];B=len(keys);n=p['n'];idx=np.arange(B);T=np.array([k['T'] for k in keys]);q=np.array([k['q'] for k in keys]);pushes=np.argsort((T+1)%n,axis=2);rs=np.array(p['readers'])
  for b,(ct,crib) in enumerate(zip(p['ciphertext'],p['crib'])):
   text=np.array([k['plaintext'][b] for k in keys]);pos=np.argsort(q,axis=1)
   for t,y in enumerate(ct):
    x=text[:,t];emitted=np.argmax(pos==rs[x,None],axis=1);assert np.all(emitted==y);pos=np.take_along_axis(pushes[idx,x,:],pos,axis=1)
  texts=np.array([sum(w['plaintext'],[]) for w in keys],dtype=np.uint8);p['language']=c['language'];assert np.all(np.abs(scoring(texts,p,5)-[w['S_unknown_mean'] for w in keys])<1e-9)
  count+=B;messages+=B*len(p['ciphertext']);chars+=B*sum(map(len,p['ciphertext']));assert resource.getrusage(resource.RUSAGE_SELF).ru_maxrss<=3<<30
 with gzip.open(c['stream'],'rt') as f:
  for i,line in enumerate(f):
   if i<c['begin']:continue
   if i>=c['end']:break
   rows.append(json.loads(line))
   if len(rows)==256:process(rows);rows=[]
 process(rows);write(out,dict(status='PASS',seconds=awake()-beg,witnesses=count,messages=messages,characters=chars,all_nine_exact_reencrypt=True,legal_keys_bank_and_prefix=True,independent_push_and_pull_replay=True,S_recount=True,peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))

def gradeworker(tag,out):
 assert read(R/'STAGE1.json')['status']=='OUTPUTS_SEALED';p=read(G/'inputs'/(tag+'.json'));ans=answer(tag);flat=None if ans is None else bytes(sum(ans['plaintext'],[]));bs=read(R/('BANK_'+tag+'.json'));coverage=[]
 if ans:
  assert legal(ans['key'],29) and encrypt(ans['plaintext'],ans['key'],29)==p['ciphertext'] and physical(ans['plaintext'],ans['key'],29)==p['ciphertext']
  pooled=[]
  for j,row in enumerate(bs['pool_union_banks']):
   pooled.append(read(G/'outputs'/f'fresh_{tag}_pool{j}.json')['key']['T']);raw=[any(t[k]==ans['key']['T'][k] for t in pooled) for k in range(27)];bb=bankread(ROOT/row['bank']['path']);present=[tuple(t) in bb[k] for k,t in enumerate(ans['key']['T'])];coverage.append(dict(restarts=j+1,raw_union_coverage=sum(raw),raw_union_by_letter=raw,expanded_coverage=sum(present),expanded_by_letter=present,missing_letters=[k for k,x in enumerate(present) if not x]))
 cp=R/('CASE_'+tag+'.json');case=read(cp) if cp.exists() else {};row=dict(tag=tag,case_status=case.get('status','NOT_RUN_TIME_LIMIT'),coverage=coverage,bank_coverage=coverage[-1]['expanded_coverage'] if coverage else None,old1372_coverage={'EN_b':26,'FI_c':27,'EN_c':25,'FI_b':27}.get(tag),builder_worker_seconds=bs['pools']['worker_seconds']+bs['expansion_worker_seconds'],pool_worker_seconds=bs['pools']['worker_seconds'],expansion_worker_seconds=bs['expansion_worker_seconds'],bank=bs['bank'],bank_total_rows=sum(bs['counts']),repair=case.get('repair'),certificates=None,returned=False,returned_correct=None,null_clean=None)
 if case.get('status')!='SEALED':
  row['diagnosis']='Time limit before frozen decode'
  partial=R/('PARTIAL_DECODE_'+tag+'.json')
  if partial.exists():
   q=read(partial);row.update(partial_certificates=q['observed_certificates'],partial_decoder_seconds=q['decoder_seconds'],diagnosis='Search capped by grading reservation; full null verdict unmeasured')
  write(out,row);return
 bp=ROOT/case['final_bank']['path'];banks=bankread(bp);row['coverage_after_repair_and_probing']=None if ans is None else sum(tuple(t) in banks[k] for k,t in enumerate(ans['key']['T']));row['missing_after_repair_and_probing']=None if ans is None else [k for k,t in enumerate(ans['key']['T']) if tuple(t) not in banks[k]]
 tagd='DECODE_'+tag;seal=read(R/('SEAL_'+tagd+'.json'))
 for key in ('input','output','witness_stream','census','top'):
  assert pin(ROOT/seal[key]['path'])==seal[key],('SEALED_OUTPUT_CHANGED',tag,key)
 assert pin(bp)==case['final_bank']
 topfile=G/'outputs'/(tagd+'_top1000.jsonl');rec=[json.loads(s) for s in topfile.read_text().splitlines()];rg=rulegrade(tag,rec,p,flat,ans is None);chosen=read(R/'RULE_CHOICE.json')['chosen_rule'];ret=rg['rules'][chosen];row.update(chosen_rule=chosen,rules=rg['rules'],returned=ret['returned'],returned_correct=ret['correct']);hist=collections.Counter();null_readable=0;max4=None;chunk=[];census_path=G/'outputs'/(tagd+'_census.gz');certs=0
 def nullcheck(chunk):
  nonlocal max4,null_readable
  if not chunk:return
  scores=scoring(np.array(chunk,dtype=np.uint8),p,4);null_readable+=int(np.count_nonzero(scores>=FLOOR));max4=max(float(scores.max()),max4 if max4 is not None else -math.inf)
 for packed,s,rank,seconds in census(dict(cp=census_path)):
  certs+=1
  if ans:hist[sum(x==y for x,y in zip(packed,flat))]+=1
  chunk.append(list(packed))
  if len(chunk)==512:nullcheck(chunk);chunk=[]
 nullcheck(chunk);chunk=[]
 if ans is None:
  extra_certificates=0
  for sealpath in sorted(R.glob('SEAL_'+tag+'*.json')):
   seal=read(sealpath)
   if not seal.get('count'):continue
   for packed,s,rank,seconds in census(dict(cp=ROOT/seal['census']['path'])):
    extra_certificates+=1;chunk.append(list(packed))
    if len(chunk)==512:nullcheck(chunk);chunk=[]
  nullcheck(chunk);row['null_intermediate_certificates']=extra_certificates
 row.update(readable_certificates_under_frozen_floor=null_readable,maximum_certificate_score4=max4,certificates=certs,best_correct=max(hist) if hist else None,worst_correct=min(hist) if hist else None,correct_histogram=dict(hist),null_readable_certificates=null_readable if ans is None else None,null_max_score4=max4,null_clean=bool(not ret['returned'] and not null_readable) if ans is None else None,all_outputs_sealed_before_answers=True,returned_accuracy=None if ret['correct'] is None else ret['correct']/1027)
 if ret['returned']:
  selected=next(r['witness'] for r in rec if hashlib.sha256(bytes(sum(r['witness']['plaintext'],[]))).hexdigest()==ret['text_sha256']);key=dict(q=selected['q'],T=selected['T']);assert legal(key,29) and certificate(p,key,selected['plaintext']) and physical(selected['plaintext'],key,29)==p['ciphertext'] and decrypt(p['ciphertext'],key,29)==selected['plaintext'];dest=G/'outputs'/(tag+'_RETURNED.json');write(dest,selected);row['returned_witness']=pin(dest);row['all_nine_independent_reencrypt']=True
  if ans:row['residuals_equivalent']=True;row['residual_positions']=[i for i,(x,y) in enumerate(zip(bytes(sum(selected['plaintext'],[])),flat)) if x!=y];row['equivalence_proof']='Both planted text under its legal key and returned alternative under its legal key reencrypt exactly to all nine identical ciphertexts; returned witness is the equivalence certificate.'
 else:row['residuals_equivalent']=None;row['all_nine_independent_reencrypt']=None
 o=compact_native(G/'outputs'/(tagd+'.json'));row.update(decoder_status=o['status'],decoder_seconds=o['elapsed_seconds'],nodes=o['nodes'],failures=o['failures'])
 row['pass98']=bool(ans and ret['returned'] and ret['correct']>=1007 and row['residuals_equivalent']);row['diagnosis']='returned >=98% with equivalence' if row['pass98'] else 'rows missing after repair' if row['missing_after_repair_and_probing'] else 'search capped' if not certs else 'rule abstention' if not ret['returned'] else 'returned below98%'
 if ans is None:row['diagnosis']='clean null' if row['null_clean'] else 'readable null / false accept'
 write(out,row)

def preverify(tag):
 case=read(R/('CASE_'+tag+'.json'));assert case['status']=='SEALED';seal=read(R/('SEAL_DECODE_'+tag+'.json'));checks=[]
 for first in range(0,seal['count'],4096):
  spec=G/'inputs'/f'VERIFY_{tag}_{first}.json';out=G/'outputs'/f'VERIFY_{tag}_{first}.json';write(spec,dict(input=str(G/'inputs'/('DECODE_'+tag+'.txt')),bank=str(ROOT/case['final_bank']['path']),stream=str(G/'outputs'/('DECODE_'+tag+'.json.witnesses.gz')),language='fi' if tag.startswith('FI') else 'en',begin=first,end=first+4096));timed([PY,'-B',__file__,'verify',spec,out],f'VERIFY_{tag}_{first}',120);checks.append(read(out))
 checkpoint('CERTIFY_'+tag,status='PASS',witnesses=sum(c['witnesses'] for c in checks),messages=sum(c['messages'] for c in checks),characters=sum(c['characters'] for c in checks),chunks=checks,input=pin(G/'inputs'/('DECODE_'+tag+'.txt')),stream=pin(G/'outputs'/('DECODE_'+tag+'.json.witnesses.gz')),bank=case['final_bank'],answers_read=False)

def gradeall():
 assert read(R/'STAGE1.json')['status']=='OUTPUTS_SEALED';beg=clock('GRADE_BEGIN');grades=[]
 for tag in TAGS:
  if not (R/('BANK_'+tag+'.json')).exists():
   ps=[read(p) for p in sorted(R.glob('POOL_'+tag+'_*.json'))];grades.append(dict(tag=tag,status='PARTIAL_BUILDER_TIME_LIMIT' if ps else 'NOT_LAUNCHED_TIME_LIMIT',diagnosis='Frozen builder incomplete at stage time limit' if ps else 'Not launched: projected finish exceeds stage cap',old1372_coverage={'EN_b':26,'FI_c':27,'EN_c':25,'FI_b':27}.get(tag),builder_worker_seconds=sum(p['seconds'] for p in ps),sealed_pool_restarts=len(ps)));continue
  casefile=R/('CASE_'+tag+'.json');case=read(casefile) if casefile.exists() else {}
  if case.get('status')=='SEALED':
   old=R/('CERTIFY_'+tag+'.json')
   if old.exists():
    v=read(old);assert v['status']=='PASS' and v['witnesses']==read(R/('SEAL_DECODE_'+tag+'.json'))['count'];assert v['input']==pin(G/'inputs'/('DECODE_'+tag+'.txt')) and v['stream']==pin(G/'outputs'/('DECODE_'+tag+'.json.witnesses.gz')) and v['bank']==case['final_bank']
   else:preverify(tag)
  out=G/'outputs'/('GRADE_'+tag+'.json');timed([PY,'-B',__file__,'worker',tag,out],'GRADE_'+tag,120);row=read(out);row['independent_certificate_replay']=read(R/('CERTIFY_'+tag+'.json')) if (R/('CERTIFY_'+tag+'.json')).exists() else None;checkpoint('GRADE_'+tag,**row);grades.append(row)
 checkpoint('GRADES',status='COMPLETE',rows=grades,seconds=clock('GRADE_END')-beg,scope='Opened synthetic development; no owner-gate or Eye credit')

if __name__=='__main__':
 if sys.argv[1]=='preverify':preverify(sys.argv[2])
 elif sys.argv[1]=='verify':verifyworker(*sys.argv[2:])
 elif sys.argv[1]=='worker':gradeworker(*sys.argv[2:])
 elif sys.argv[1]=='all':gradeall()
