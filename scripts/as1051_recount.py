"""Independent physical recount of already sealed synthetic puzzle streams."""
from as1051_common import *
def main():
 clock('closeout_recount_start');p=read(R/'PILOT1051.json');seal=read(R/'PILOT_OUTPUT_SEAL1051.json');cases={c['name']:c for c in read(R/'PILOT_INPUT_SEAL1051.json')['cases']};by={};chars=0;rows=[];native=0
 scoreseal=read(R/'PILOT_SCORE_INPUT_SEAL1051.json');assert scoreseal['status']=='SEALED_BEFORE_ANY_PILOT_GRADE'
 for row in scoreseal['inputs']:
  for key in ['score','order']:assert sha(row[key]['path'])==row[key]['sha256']
 ns={};definitions(ROOT/'scripts/hy1019_physical.py',{'physical_key','encrypt','decode'},ns)
 for stream in seal['streams']:
  case=cases[stream['case']];packet=read(case['input']['path']);assert sha(case['input']['path'])==case['input']['sha256'];witnesses=[]
  for st in stream['stages']:
   native+=1;assert sha(st['input']['path'])==st['input']['sha256'];assert sha(st['output']['path'])==st['output']['sha256'];rr=[json.loads(s)for s in Path(st['output']['path']).read_text().splitlines()];assert rr[-1]==st['summary'];witnesses +=[z for z in rr if z['type']=='witness']
  assert len(witnesses)==stream['witness_count']<=1
  for h in witnesses:
   text=ns['decode']('M61_A4',h['keyword'],h['q'],packet['ct'],27);assert text is not None and ns['encrypt']('M61_A4',h['keyword'],h['q'],text,27)==packet['ct'];assert all(t[:len(c)]==c for t,c in zip(text,packet['cr']));chars+=sum(map(len,text))
  owner=False;correct=0
  if case['kind']=='positive':
   ans=read(case['answer']['path']);assert sha(case['answer']['path'])==case['answer']['sha256'];assert ns['encrypt']('M61_A4',ans['w'],ans['q'],ans['text'],27)==packet['ct']
   if witnesses:
    correct=sum(x==y for u,v in zip(ans['text'],text)for x,y in zip(u,v));owner=correct*100>=98*1027 and stream['first_seconds']<=300
  r=dict(case=stream['case'],kind=case['kind'],arm=stream['arm'],keys=len(witnesses),correct=correct,owner_pass=owner);rows.append(r);by[(r['case'],r['arm'])]=r
 for row in p['rows']:
  fresh=by[(row['case'],row['arm'])];assert fresh['keys']==row['emissions']and fresh['owner_pass']==row['owner_pass'];assert row.get('grade',{}).get('correct',0)==fresh['correct']
 counts={a:sum(r['owner_pass']for r in rows if r['arm']==a)for a in ['P1','RX','RXR']};nulls={a:sum(r['keys']for r in rows if r['arm']==a and r['kind']=='null')for a in counts};assert counts==p['recoveries']and nulls==p['null_emissions'];admitted=[a for a in counts if counts[a]>=3 and counts[a]>=counts['P1']+2 and sum(nulls.values())==0];assert bool(admitted)==p['gate_admitted']
 # Supplement the raw chart-name comparison with physical initial-card sites.
 anatomy=read(R/'ANATOMY1051.json')
 for row in anatomy['rows']:
  stream=next(s for s in seal['streams']if s['case']==row['case']and s['arm']==row['arm']);best=max((s['summary']for s in stream['stages']),key=lambda z:z['best_fitness']);ans=read(cases[row['case']]['answer']['path']);q=best['best_q'];kw=best['best_keyword'];bound=[i for i,v in enumerate(q)if v>=0]
  rootrows=[z for s in stream['stages']for z in map(json.loads,Path(s['output']['path']).read_text().splitlines())if z['type']=='root'];assert all(z['legal']for z in rootrows if z['keyword']==ans['w'])
  selected_roots=[z for z in rootrows if z['keyword']==kw];row['best_root_initial_forced_names']=selected_roots[0]['forced']if selected_roots else None;row['best_root_initial_unbound_names']=83-selected_roots[0]['forced']if selected_roots else None
  row['all_bound_chart_names_equal_planted']=bool(bound)and row['best_bound_names_equal_planted']==len(bound)
  if min(kw)>=0:
   _,chart,_=ns['physical_key']('M61_A4',kw,list(range(83)),27);_,truth,_=ns['physical_key']('M61_A4',ans['w'],ans['q'],27)
   row['bound_physical_initial_sites_equal_planted']=sum(chart[q[i]]==truth[i]for i in bound)
  else:row['bound_physical_initial_sites_equal_planted']=None
 anatomy['physical_name_comparison']='Compare each bound label at its induced physical initial position, using separate physical charts for selected and planted keywords. This does not certify partial plaintext.';anatomy['state_selection']='Maximum reported best_fitness across native stages; earlier stage on a rounded-score tie. Initial forced/free counts come only from sealed root records.';write(R/'ANATOMY1051.json',anatomy)
 controls=read(R/'CONTROLS1051.json');assert controls['status']=='PASS'and len(controls['reduced'])==12 and len(controls['full_size'])==4 and all(controls['faults'].values())
 calls=[json.loads(z)for z in (G/'CALLS1051.jsonl').read_text().splitlines()];all_full_chars=all_full_witnesses=0
 for call in calls:
  assert sha(call['output']['path'])==call['output']['sha256'];packet=packet995(call['input']['path'])
  if packet['n']!=83:continue
  for h in map(json.loads,Path(call['output']['path']).read_text().splitlines()):
   if h['type']!='witness':continue
   text=ns['decode']('M61_A4',h['keyword'],h['q'],packet['ct'],27);assert text is not None and ns['encrypt']('M61_A4',h['keyword'],h['q'],text,27)==packet['ct'];assert all(t[:len(c)]==c for t,c in zip(text,packet['cr']));all_full_chars+=sum(map(len,text));all_full_witnesses+=1
 null_checks=[]
 def pattern(x):
  d={};return[d.setdefault(v,len(d))for v in x]
 for i in range(2):
  parent=read(cases[f'plant{i}']['input']['path'])['ct'];child=read(cases[f'null{i}']['input']['path'])['ct'];cert=read(cases[f'null{i}']['certificate']['path']);pf=cert['permutation'];off=[sum(L[:j])for j in range(9)];flat=sum(parent,[]);cf=sum(child,[]);fixed=set();mask=set()
  for b,n in enumerate(OPEN):fixed.update(range(off[b],off[b]+n+1))
  for h in cert['blocks']:
   for b,start in [(h['i'],h['s']),(h['j'],h['u'])]:
    mask.update(range(off[b]+start,off[b]+start+h['n']))
    for pos in [start-1,start+h['n']]:
     if 0<=pos<L[b]:fixed.add(off[b]+pos)
   x=child[h['i']][h['s']:h['t']];y=child[h['j']][h['u']:h['v']];assert pattern(x)==pattern(y)and len(x)-len(set(x))==h['rich']and sum(a==b for a,b in zip(x,y))==h['literal']
  eq=[a==b for a,b in zip(parent[0],parent[1])]
  for pos,v in enumerate(eq):
   if v:fixed.update([pos,off[1]+pos])
  assert eq==[a==b for a,b in zip(child[0],child[1])];assert list(map(len,child))==L and set(cf)==set(range(83))and sorted(pf)==list(range(83));assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(parent,child));assert all(a!=b for body in child for a,b in zip(body,body[1:]));assert all(lcp(parent[a],parent[b])==lcp(child[a],child[b])for a,b in itertools.combinations(range(9),2));assert all(flat[j]==cf[j]for j in fixed)and all(cf[j]==pf[flat[j]]for j in mask)
  free=set(range(1027))-fixed-mask;changed=sum(a!=b for a,b in zip(flat,cf));assert changed>=30 and sum(flat[j]!=cf[j]for j in free)>=max(1,len(free)//10);null_checks.append(dict(case=f'null{i}',changed=changed,free=len(free),blocks=len(cert['blocks']),status='PASS'))
 oldmanifest=read(ROOT/'results/root_prior_1048_20261105/GENERATED_MANIFEST1048.json');mp=locate(oldmanifest['manifest']['path']);assert sha(mp)==oldmanifest['manifest']['sha256'];manifestrows=read(mp);logpin=next(x for x in manifestrows if x['path'].endswith('tables/A4_A27.logs'));assert sha(G/'tables/A4_A27.logs')==logpin['sha256']
 preserved=0
 for row in read(R/'PINS1051.json')['files']:assert sha(row['path'])==row['sha256'];preserved+=1
 write(R/'RECOUNT1051.json',dict(status='PASS',recoveries=counts,null_emissions=nulls,pilot_streams=len(seal['streams']),pilot_native_calls=native,all_logged_native_calls=len(calls),independently_reencrypted_selected_characters=chars,independently_verified_planted_characters=4*1027,all_full_size_witnesses=all_full_witnesses,all_full_size_witness_characters=all_full_chars,independent_null_value_checks=null_checks,null_construction_calls=2,structure_discovery_calls=2,reduced_oracle_candidate_tuples=12*4*math.factorial(7),root_prediction_table_matches1048_manifest=logpin,preserved_pins=preserved,controls=dict(reduced=12,faults=3,full_size=4,pinned1019=True),verdict='PASS'if admitted else'NO_GAIN',gate_admitted=bool(admitted),rows=rows,owner_rule_recomputed=True,all_output_hashes_agree=True,physical_anatomy_added=True,eye_reads=0))
 clock('closeout_recount_complete')
if __name__=='__main__':main()
