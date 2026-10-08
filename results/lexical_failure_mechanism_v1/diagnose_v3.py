"""Post-answer mechanism diagnosis for the frozen FI_065 selection error."""
from pathlib import Path
import hashlib,json,math
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
paths=['results/lexical_recovery_trial_v1/SOLVER_INPUT.json','results/lexical_recovery_trial_v1/TRUTH_SEPARATE.json','results/lexical_recovery_trial_v1/attempt02/SELECTION.json','results/lexical_selection_diagnostic_v1/run.py','results/lexical_selection_diagnostic_v1/fi_token_probabilities.json']
def sha(b):return hashlib.sha256(b).hexdigest()
def write(n,x):
 with (OUT/n).open('x',encoding='utf8',newline='\n') as f:json.dump(x,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')
# Freeze the authorized inputs, candidate pair, and analysis source before scoring.
pins={p:sha((ROOT/p).read_bytes()) for p in paths}
write('STARTED_v3.json',{'status':'FROZEN_BEFORE_SCORING','source_sha256':sha(Path(__file__).read_bytes()),'input_pins':pins,'case':'FI_065','pair':'selected frozen map vs public generated truth map','method':'Exact token-segmentation forward/backward marginal, Viterbi paths, per-body counterfactual score and token posterior around changed label positions.'})
fixture=json.loads((ROOT/paths[0]).read_bytes());truthdoc=json.loads((ROOT/paths[1]).read_bytes());selection=json.loads((ROOT/paths[2]).read_bytes());probs=json.loads((ROOT/paths[4]).read_bytes())
case=next(c for c in fixture['cases'] if c['case_id']=='FI_065');truth=next(c for c in truthdoc['cases'] if c['case_id']=='FI_065');selected=next(c for c in selection['cases'] if c['case_id']=='FI_065')['selected_map'];true=truth['key_label_to_plain_character'];alpha=case['alphabet'];texts=[]; changed=[]
for bi,labels in enumerate(case['ciphertext_bodies']):
 s=''.join(alpha[selected[x]] for x in labels);t=''.join(true[x] for x in labels);texts.append((s,t))
 for i,x in enumerate(labels):
  if selected[x]!=true[x]:changed.append({'body':bi,'offset':i,'label':x,'selected':alpha[selected[x]],'truth':true[x],'context_truth':t[max(0,i-18):i+19],'context_selected':s[max(0,i-18):i+19]})
print('DIAG',len(changed),sorted(set(x['label'] for x in changed))); assert len(changed)==6
# Group tokens by first and last symbol for efficient exact recurrences.
byfirst={};bylast={};lm={}
for token,p in probs.items():
 lp=math.log(p);byfirst.setdefault(token[0],[]).append((token,lp));bylast.setdefault(token[-1],[]).append((token,lp));lm[len(token)]=lm.get(len(token),0)+p
def la(a,b):
 if a==-math.inf:return b
 if b==-math.inf:return a
 m=max(a,b);return m+math.log1p(math.exp(min(a,b)-m))
def analyze(s,focus):
 n=len(s);f=[-math.inf]*(n+1);f[0]=0.;v=[-math.inf]*(n+1);v[0]=0.;back=[None]*(n+1)
 for e in range(1,n+1):
  for tok,lp in bylast.get(s[e-1],()):
   b=e-len(tok)
   if b>=0 and s[b:e]==tok:
    f[e]=la(f[e],f[b]+lp)
    if v[b]+lp>v[e]:v[e]=v[b]+lp;back[e]=(b,tok,lp)
 beta=[-math.inf]*(n+1);beta[n]=0.
 for b in range(n-1,-1,-1):
  for tok,lp in byfirst.get(s[b],()):
   e=b+len(tok)
   if e<=n and s[b:e]==tok:beta[b]=la(beta[b],lp+beta[e])
 # Reconstruct one Viterbi path and selected local posteriors.
 seg=[];e=n
 while e:
  b,tok,lp=back[e];seg.append((b,e,tok,lp));e=b
 seg.reverse();local=[]
 for pos in focus:
  mass=[]
  for b in range(max(0,pos-20),pos+1):
   for tok,lp in byfirst.get(s[b],()):
    e=b+len(tok)
    if b<=pos<e and e<=n and s[b:e]==tok:
     mass.append({'start':b,'end':e,'token':tok,'token_probability':probs[tok],'posterior':math.exp(f[b]+lp+beta[e]-f[n])})
  mass.sort(key=lambda q:(-q['posterior'],q['start'],q['token']))
  covering=next(({'start':b,'end':e,'token':tok,'token_probability':probs[tok]} for b,e,tok,lp in seg if b<=pos<e),None)
  local.append({'offset':pos,'char':s[pos],'viterbi_cover':covering,'top_posterior_tokens':mass[:12]})
 return {'raw_log_marginal':f[n],'viterbi_log_weight':v[n],'viterbi_tokens':[{'start':b,'end':e,'token':tok,'probability':probs[tok]} for b,e,tok,lp in seg],'focus':local}
body_results=[]
for bi,(s,t) in enumerate(texts):
 poss=[q['offset'] for q in changed if q['body']==bi]
 a=analyze(s,poss);b=analyze(t,poss)
 # Compare scoring a body in isolation against unconditioned whole-string score; the length normalizer cancels from P-vs-T differences per body.
 body_results.append({'body':bi,'length':len(s),'changed_offsets':poss,'selected_excerpt':s[max(0,min(poss or [0])-24):min(len(s),max(poss or [0])+25)] if poss else None,'truth_excerpt':t[max(0,min(poss or [0])-24):min(len(t),max(poss or [0])+25)] if poss else None,'selected_raw_log_marginal':a['raw_log_marginal'],'truth_raw_log_marginal':b['raw_log_marginal'],'truth_minus_selected':b['raw_log_marginal']-a['raw_log_marginal'],'selected_analysis':a,'truth_analysis':b})
write('RESULT_v3.json',{'status':'POST_ANSWER_MECHANISM_DIAGNOSIS','case_id':'FI_065','change_count':len(changed),'changed_contexts':changed,'per_body':body_results,'interpretation':{'boundary':'For a fixed body length the conditional-boundary normalizer depends only on the model and length, so it cannot cause selected-vs-truth score differences within that body. Resetting between bodies can affect segmentation opportunities near edges, which these per-body paths expose; report edge overlap separately.', 'scope':'Post-answer analysis of a frozen fresh synthetic control. No map changes, tuning, or recovery claim.'},'fresh_control_suggestion':'Before scoring, freeze a second generated Finnish control with different held-out source offset and seed, and compare selected-vs-truth lexical margins plus localization of token posterior around errors; prespecify the same one-principle scoring change for that control.'})
print(json.dumps({'status':'COMPLETE','per_body_deltas':[{'body':r['body'],'delta':r['truth_minus_selected'],'offsets':r['changed_offsets']} for r in body_results],'changed':changed}))



