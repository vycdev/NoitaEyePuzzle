"""Independent audit of the frozen lexical selection diagnostic."""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib, json, math, re, unicodedata
ROOT=Path(__file__).resolve().parents[2]; OUT=Path(__file__).resolve().parent
INPUT='results/context_search_trial_v1/SOLVER_INPUT.json'; PRIOR='results/recency_channel_diagnostic_v1/RESULT.json'; PREP='results/context_search_trial_v1/PREPARE_RESULT.json'; LEX='results/lexical_selection_diagnostic_v1'
REFS=[('en','data/reference_texts/kalevala_english_pg5186.txt','e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017','ABCDEFGHIJKLMNOPQRSTUVWXYZ'),('fi','data/reference_texts/kalevala_finnish_pg7000.txt','23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631','ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ')]
def sha(b): return hashlib.sha256(b).hexdigest()
def write(name,obj):
 with (OUT/name).open('x',encoding='utf-8',newline='\n') as f: json.dump(obj,f,ensure_ascii=False,indent=2,allow_nan=False); f.write('\n')
def logadd(a,b):
 if a==-math.inf:return b
 if b==-math.inf:return a
 m=max(a,b);return m+math.log1p(math.exp(min(a,b)-m))
# Freeze inputs, menu, and source before any scoring.
pins={p:sha((ROOT/p).read_bytes()) for p in [INPUT,PRIOR,PREP]}
pins.update({f'{LEX}/{x}':sha((ROOT/LEX/x).read_bytes()) for x in ['run.py','en_token_probabilities.json','fi_token_probabilities.json']})
menu=json.loads((ROOT/PRIOR).read_bytes())
menu_pin=sha(json.dumps([(r['case_id'],r['candidate'],r['status'],r['map']) for r in menu['rows']],separators=(',',':')).encode())
write('STARTED_v2.json',{'status':'FROZEN_BEFORE_SCORING','source_sha256':sha(Path(__file__).read_bytes()),'input_pins':pins,'ordered_menu_sha256':menu_pin,'candidate_rows':len(menu['rows']),'method':'Rebuild from pinned prefixes; forward-ending segmentation DP; length-only boundary normalizer.'})
prep=json.loads((ROOT/PREP).read_bytes()); prep_models={m['language']:m for m in prep['models']}; models={};training=[];checks=[]
for lang,rel,expected,alphabet in REFS:
 raw=(ROOT/rel).read_bytes();assert sha(raw)==expected
 text=raw.decode('utf-8');starts=list(re.finditer(r'^\*\*\* START OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$',text,re.M));ends=list(re.finditer(r'^\*\*\* END OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$',text,re.M));assert len(starts)==len(ends)==1 and starts[0].end()<ends[0].start()
 body=unicodedata.normalize('NFC',unicodedata.normalize('NFC',text[starts[0].end():ends[0].start()]).upper());normalized=''.join(c for c in body if c in alphabet);cut=3*len(normalized)//5;words=Counter();seen=0
 for match in re.finditer('['+alphabet+']+',body):
  w=match.group();seen+=len(w)
  if seen<=cut:words[w]+=1
  else:break
 letters=Counter(normalized[:cut]);total=sum(words.values());ltotal=sum(letters.values());probs={w:.5*c/total for w,c in words.items()}
 for c in alphabet:probs[c]=probs.get(c,0)+.5*(letters[c]+.5)/(ltotal+.5*len(alphabet))
 assert abs(sum(probs.values())-1)<1e-12
 meta={'language':lang,'training_end':cut,'training_sha256':sha(normalized[:cut].encode()),'word_tokens':total,'word_types':len(words),'max_word_length':max(map(len,words))};pm=prep_models[lang];assert meta['training_end']==pm['training_end'] and meta['training_sha256']==pm['training_sha256']
 saved=json.loads((ROOT/f'{LEX}/{lang}_token_probabilities.json').read_bytes());assert saved.keys()==probs.keys() and max(abs(saved[k]-v) for k,v in probs.items())<1e-15
 models[alphabet]=(probs,meta);training.append(meta);checks.append({'language':lang,'distribution_sum':sum(probs.values()),'saved_table_matches_rebuild':True,'prefix_matches_PREPARE_RESULT':True})
def score(text,probs):
 n=len(text);by_first=defaultdict(list);mass=Counter()
 for tok,p in probs.items():by_first[tok[0]].append((tok,math.log(p)));mass[len(tok)]+=p
 f=[-math.inf]*(n+1);f[0]=0.
 for end in range(1,n+1):
  for tok,lp in by_first.get(text[end-1],()):
   start=end-len(tok)
   if start>=0 and text[start:end]==tok:f[end]=logadd(f[end],f[start]+lp)
 z=[0.]+[-math.inf]*n
 for end in range(1,n+1):
  for length,p in mass.items():
   if length<=end:z[end]=logadd(z[end],z[end-length]+math.log(p))
 return f[n]-z[n]
cases={c['case_id']:c for c in json.loads((ROOT/INPUT).read_bytes())['cases']}; rows=[]
for row in menu['rows']:
 out={k:row[k] for k in ['case_id','candidate','status']}
 if row['map'] is not None:
  case=cases[row['case_id']];alphabet=case['alphabet'];probs=models[alphabet][0];lex=sum(score(''.join(alphabet[row['map'][c]] for c in body),probs) for body in case['ciphertext_bodies'])
  out.update(exact_key=row['exact_key'],violations=row['violations'],lexical_score=lex,source_score=next(x['lexical_score'] for x in json.loads((ROOT/f'{LEX}/RESULT.json').read_bytes())['rows'] if x['case_id']==row['case_id'] and x['candidate']==row['candidate']))
  for ch in ['uniform','coverage_first']:
   cp=row[ch+'_channel']['log_probability'];out[ch+'_joint']=None if cp is None else lex+cp
 rows.append(out)
assert len(rows)==40
summaries=[]
for cid in cases:
 group=[r for r in rows if r['case_id']==cid and 'lexical_score' in r];truth=next(r for r in group if r['candidate']=='known_true_key');s={'case_id':cid}
 for metric in ['lexical_score','uniform_joint','coverage_first_joint']:
  wrong=[r for r in group if not r['exact_key'] and not r['violations'] and r[metric] is not None];best=max(wrong,key=lambda r:r[metric]) if wrong else None
  s[metric]={'truth':truth[metric],'best_legal_wrong':None if best is None else best['candidate'],'wrong_minus_truth':None if best is None else best[metric]-truth[metric],'strict_wrong_above_truth':[r['candidate'] for r in wrong if r[metric]>truth[metric]+1e-8]}
 summaries.append(s)
write('RESULT_v2.json',{'status':'INDEPENDENT_AUDIT_COMPLETE','training':training,'rebuild_checks':checks,'rows':rows,'summaries':summaries,'dp':'Forward recurrence over token endings; normalized by renewal mass conditional on ending boundary. Per-body reset.','findings':['Training cut and normalized-prefix SHA-256 match PREPARE_RESULT for both languages.','Rebuilt token tables match saved tables to <1e-15; each sums to 1.','Scorer computes exact marginal over all segmentations conditioned on boundary at each body edge.','Post-answer menu includes truth and known-answer repairs; results cannot establish blind recovery or generalization.','One book per language and complete-word body-edge assumptions limit external validity; OOV fallback is letter unigrams.'],'eye_input_access':False,'recovery_claim':False})
print(json.dumps({'status':'COMPLETE','summaries':summaries}))

