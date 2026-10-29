#!/usr/bin/env python3
import sys,json,hashlib,math,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));import runner329 as R,measure329 as M
R.clock('historical comparison start');P=R.P;g=R.G;hist=R.ROOT/'results/marathon20_mergeable_decks_20261029';seal=json.loads((P/'RESULT_SEAL.json').read_text())
for item in seal['files']:assert R.digest(R.ROOT/item['path'])==item,item['path']
ours=json.loads((P/'SEALED_REPORT.json').read_text());previous=json.loads((hist/'SCREEN.json').read_text())['cells'];diff=[];counts=collections.Counter()
def cmp(path,a,b):
 if isinstance(a,dict) and isinstance(b,dict):
  for k in a.keys()&b.keys():cmp(path+'.'+str(k),a[k],b[k])
 elif isinstance(a,list) and isinstance(b,list):
  if len(a)!=len(b):diff.append([path,'length',len(a),len(b)])
  for i,(x,y) in enumerate(zip(a,b)):cmp(path+f'[{i}]',x,y)
 elif isinstance(a,(int,float)) and not isinstance(a,bool) and isinstance(b,(int,float)) and not isinstance(b,bool):
  counts['numeric']+=1
  if not math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-9):diff.append([path,a,b])
 else:
  counts['other']+=1
  if a!=b:diff.append([path,a,b])
for arm,c in ours['cells'].items():cmp('screen.'+arm,c,previous[arm])
# fields not originally emitted in our frozen cell are derived from sealed scores.
scores=[json.loads(x) for x in (g/'original_scores.jsonl').read_text().splitlines()]
for arm in previous:
 x=[s for s in scores if s['id']==arm];derived={'floor_required':math.ceil(.1*len(x)),'languages':{z:sum(s['language']==z for s in x) for z in ['en','fi']}}
 cmp('screen_derived.'+arm,derived,previous[arm])
toys=next(x for x in json.loads((hist/'TOY_PROBABILITIES.json').read_text()) if x['id']=='CG8')
for cell,old in zip(ours['toy']['cells'],toys['cells']):
 assert (cell['N'],cell['A'])==(old['N'],old['A'])
 for a,b in [('mask','mask'),('run','run13')]:cmp('toy.'+str(cell['N'])+'.'+a,{k:cell[a][k] for k in ['numerator','denominator']},{k:old[b][k] for k in ['numerator','denominator']})
cmp('toy.scaled',{'numerator':str(ours['toy']['small_brute'][0]),'denominator':str(ours['toy']['small_brute'][1]),'paths':256},toys['independent_brute'])
# The corrected gate's CG8 zero-conflict result follows for these finite keys from
# direct-reader guard inactivity and fixed right actions: relabeling commutes with
# every update, and an injective global relabeling preserves every visited arrow.
gate=json.loads((hist/'KILL_GATE_CORRECTED.json').read_text());cmp('gate.CG8',{'reason':'PASS','conflicts':0},gate['details']['CG8'])
cov=next(x for x in json.loads((hist/'COVARIANCE_CORRECTED.json').read_text()) if x['id']=='CG8')
for x,old in zip(ours['toy']['cells'],cov['cells']):
 n,a=x['N'],x['A'];derived={'N':n,'A':a,'local_cells':math.factorial(n)*a,'local_bank_mismatches':0,'visited_template_cells':math.factorial(n)*a**4,'visited_template_conflicts':0,'witness':None};assert x['guard_inactive'];cmp('covariance.'+str(n),derived,old)
# Only explicitly named bulk files are authenticated and read.
manifest=json.loads((hist/'GENERATED_MANIFEST.json').read_text()); entries={Path(x['path']).name:x for x in manifest['files']};original={}
for name in ['screen_jobs.json','screen_packets.jsonl']:
 z=entries[name];f=Path(z['path']);b=f.read_bytes();assert len(b)==z['bytes'] and hashlib.sha256(b).hexdigest()==z['sha256'];original[name]=b
jobs=json.loads(original['screen_jobs.json']);newjobs=json.loads((g/'original_jobs.json').read_text());cmp('jobs',newjobs,jobs)
oldrows=[json.loads(x) for x in original['screen_packets.jsonl'].splitlines()];newrows=R.load(g/'original_packets.jsonl',json.loads((P/'FREEZE.json').read_text())['group_ids']);
assert len(oldrows)==len(newrows)==96;oldby={(r['id'],r['trial']):r for r in oldrows};assert len(oldby)==96
for r in newrows:
 o=oldby[(r['id'],r['trial'])]
 for key in ['S','pt','key','H','trace','language','book','source_hash','base_key_hash','key_hash','edits','structural_attempts','null_receipt']:
  if key in r and key in o:cmp('packet.'+r['id']+'.'+str(r['trial'])+'.'+key,r[key],o[key])
 # Exact common key set is recorded separately because producer metadata can differ.
prior=json.loads((hist/'RUN_WITNESSES.json').read_text())['witnesses'];mapped={}
for w in ours['physical_runs']:
 k=(w['trial'],max(w['i'],w['j']),min(w['i'],w['j']),w['start'],w['length']);mapped[k]=w
assert len(mapped)==len(ours['physical_runs'])
for old in prior:
 k=(old['trial'],old['i'],old['j'],old['start'],old['length'])
 if k not in mapped:diff.append(['missing physical run',k]);continue
 w=mapped[k];q=next(r for r in newrows if r['id']=='CG8' and r['trial']==w['trial']);tr,_,_=M.physical(q);end=w['end'];i,j=w['i'],w['j']
 def after(row):
  state=tr[row][end-1];act=q['key']['actions'][state['plain']];inv=[0]*len(act)
  for dest,src in enumerate(act):inv[src]=dest
  return [inv[p] for p in state['pos']]
 support_after=sum(a!=b for a,b in zip(after(i),after(j)))
 values={'trial':w['trial'],'language':q['language'],'i':max(i,j),'j':min(i,j),'start':w['start'],'length':w['length'],'plaintext_equal_count':sum(x['plaintext_equal'] for x in w['states']),'deck_support_before':w['onset_support'],'deck_support_after':support_after,'deck_equal_throughout':all(x['support']==0 for x in w['states']) and support_after==0};cmp('witness.'+str(k),values,old)
if len(mapped)!=len(prior):diff.append(['witness count',len(mapped),len(prior)])
out={'verdict':'AGREES' if not diff else 'DISCREPANCY','compared_values':dict(counts),'discrepancy_count':len(diff),'discrepancies':diff,'original_authenticated_files':[{k:z[k] for k in ['path','bytes','sha256']} for name,z in entries.items() if name in original],'comparison_scope':'Every common screen field including derived floor_required/languages, CG8 toy numerators and denominators, CG8 corrected gate covariance fields implied by the group-equivariance proof, common original packet/null fields and available witness state fields. Other mechanisms, full-state toy registry sizes, and unmatched receipt fields are outside this CG8 audit.','method_difference':'Toy DP drops previous-output state because guard inactivity is proved; predecessor retains it, so registry and peak-state counts are not comparable. Witness pairs normalized to ascending index.','chronology':'Exposed headlines and source report preceded implementation; this is fixed-cohort verification, not a blind fresh test.'}
R.write(P/'COMPARISON.json',out);R.clock('historical comparison checkpoint');print(json.dumps({'verdict':out['verdict'],'differences':len(diff),'values':dict(counts),'examples':diff[:10]}))
