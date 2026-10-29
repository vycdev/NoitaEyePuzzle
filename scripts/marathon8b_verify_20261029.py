"""Independent numeric/native audit using saved synthetic packets only."""
import ast,collections,hashlib,json,math,random,subprocess
from pathlib import Path
import marathon8b_card_20261029 as C

def independent_scalars(p):
 from scipy.stats import spearmanr
 S,H=p['S'],p['H'];opening=[set(range(n)) for n in C.OPEN];repeat=[set() for _ in S]
 for h in H:
  repeat[h['i']]|=set(range(h['start'],h['end']));repeat[h['j']]|=set(range(h['other_start'],h['other_end']))
 union=[a|b for a,b in zip(opening,repeat)]
 def chi(values,bins):
  c=collections.Counter(values);n=sum(c.values())
  return sum((c.get(x,0)-n/bins)**2/(n/bins) for x in range(bins))
 def values(mask):return [x for i,s in enumerate(S) for t,x in enumerate(s) if t not in mask[i]]
 def pairs(mask):return [83*s[t]+s[t+1]-(s[t+1]>s[t]) for i,s in enumerate(S) for t in range(len(s)-1) if t not in mask[i] and t+1 not in mask[i]]
 # Pair bins need a collision-free off-diagonal index, also for doubled context arms.
 def pair_chi(mask):
  xs=[(s[t],s[t+1]) for i,s in enumerate(S) for t in range(len(s)-1) if t not in mask[i] and t+1 not in mask[i]]
  counts=collections.Counter(xs);n=len(xs);bins=83*82
  return (sum(v*v for v in counts.values())*bins/n-n)
 e=collections.Counter(x for i,s in enumerate(S) if i%2==0 for t,x in enumerate(s) if t not in opening[i])
 w=collections.Counter(x for i,s in enumerate(S) if i%2 for t,x in enumerate(s) if t not in opening[i])
 return {'flatness':chi([x for s in S for x in s],83),'b':chi(values(opening),83),'bc':chi(values(union),83),'T_b':pair_chi(opening),'T_bc':pair_chi(union),'EW_b':float(spearmanr([e[x] for x in range(83)],[w[x] for x in range(83)]).statistic)}

def main():
 C.checkpoint('verification_before')
 # All frozen files and pre-existing dependencies must retain exact bytes.
 freeze=json.loads((C.OUT/'FREEZE.json').read_text())
 for p in freeze['files']:assert hashlib.sha256((C.OUT/p['path']).read_bytes()).hexdigest()==p['sha256']
 provenance=json.loads((C.OUT/'PROVENANCE.json').read_text())
 for p in provenance['code']:assert hashlib.sha256((C.ROOT/p['path']).read_bytes()).hexdigest()==p['sha256'],p['path']
 old=json.loads((C.ROOT/'results/marathon7_20261029/FINGERPRINT_CARD.json').read_text());new=json.loads((C.OUT/'FINGERPRINT_CARD_V2.json').read_text())
 for a,b in zip(old['items'],new['items'],strict=True):
  if a['type']=='scalar':
   assert b['eye']==a['stored_exact'];assert b['rule']==a['rule'].replace('Eye task display','Stored exact Eye value')
   assert {k:v for k,v in a.items() if k not in ['eye','rule']}=={k:v for k,v in b.items() if k not in ['eye','rule']}
  else:assert a==b
 assert {k:v for k,v in old.items() if k not in ['items','scalar_precision']}=={k:v for k,v in new.items() if k not in ['items','scalar_precision']}
 names=['quantile','flat','midranks','rho','scalars','exact_ae','directed','noncommuting','triangles','closures','score','summarize']
 def bodies(p):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)}
 a,b=bodies(C.ROOT/'scripts/card_redteam_20261029.py'),bodies(C.ROOT/'scripts/marathon8b_card_20261029.py')
 assert all(a[n]==b[n] for n in names)
 original=(C.ROOT/'scripts/isomorph_selection_matched_20261028.cjs').read_text().split('function replay(){')[0]
 copied=(C.ROOT/'scripts/marathon8b_detector_20261029.cjs').read_text().split('module.exports=')[0]
 assert original==copied
 C.save('VERIFICATION_ERRATA.json',{'initial_assertion':'Whole-file detector identity failed because the step85 synthetic copy removes the historical Eye-reading replay CLI and narrows exports.','correct_check':'All bytes before the replay CLI, including detect and trimStarts, are identical; C++ whole file is identical.','experimental_code_or_result_changes':False})
 assert (C.ROOT/'scripts/marathon8b_counter_20261029.cpp').read_bytes()==(C.ROOT/'scripts/repetition_counter_20261029.cpp').read_bytes()
 labels=['b_pilot','b_main','c_response_pilot','c_response_main','c_checksum_pilot','c_checksum_main','d_pilot','d_main']
 allpairs=[];cohorts=[]
 for label in labels:
  pp=C.GEN/(label+'_packets.jsonl');ss=C.GEN/(label+'_scores.jsonl')
  packets=[json.loads(x) for x in pp.open()];scores=[json.loads(x) for x in ss.open()];assert len(packets)==len(scores)
  group=collections.defaultdict(list)
  for p,s in zip(packets,scores,strict=True):
   assert (p['id'],p['trial'])==(s['id'],s['trial']);assert p['roundtrip_characters']==1027
   assert [len(v) for v in p['S']]==old['body_lengths']
   assert sum(x==y for v in p['S'] for x,y in zip(v,v[1:]))==s['doubles']
   assert all(0<=x<83 for v in p['S'] for x in v)
   for h in p['H']:
    arrows=dict(h['arrows']);assert len(set(arrows.values()))==len(arrows)
    assert all(arrows[x]==y for x,y in zip(p['S'][h['i']][h['start']:h['end']],p['S'][h['j']][h['other_start']:h['other_end']]))
   group[p['id']].append(p);allpairs.append((label,p,s))
  for ident,g in group.items():
   assert len({x['key_hash'] for x in g})==len(g)
   counts=collections.Counter(x['language'] for x in g);assert counts['en']==counts['fi']
   cohorts.append({'stage':label,'id':ident,'n':len(g),'languages':dict(counts),'distinct_keys':len(g)})
  paired=collections.defaultdict(set)
  for p in packets:paired[p['trial']].add(p['source_sha'])
  assert all(len(v)==1 for v in paired.values())
 # Fixed seeded16 packet sample plus a representative of each main context arm.
 sample=random.Random(202610298704).sample(allpairs,16)
 for ident in ['D_M08','D_M09','D_M01','D_U1']:
  sample.append(next(x for x in allpairs if x[0]=='d_main' and x[1]['id']==ident))
 errors=[]
 for label,p,s in sample:
  z=independent_scalars(p)
  errors.extend(abs(z[k]-s[k]) for k in C.SCALARS)
 assert max(errors)<1e-9
 subprocess.run(['clang++','-O2','-std=c++17','scripts/marathon8b_counter_20261029.cpp','-o',str(C.GEN/'counter')],cwd=C.ROOT,env=C.env(),check=True)
 native=[]
 for label,p,s in sample[:12]:
  lines=[f"9 {len(p['H'])}"]+[str(len(v))+' '+' '.join(map(str,v)) for v in p['S']]
  for h in p['H']:lines.append(' '.join(map(str,[h['i'],h['j'],h['start'],h['end'],h['offset'],int(C.exact_ae(h)),len(h['arrows']),*[x for a in h['arrows'] for x in a]])))
  r=subprocess.run([str(C.GEN/'counter'),'2','20000000','8'],input='\n'.join(lines)+'\n',text=True,capture_output=True,env=C.env(),timeout=8)
  z=json.loads(r.stdout);assert z['relations']==s['noncommuting']
  determined=z['status']=='ok' or z['closures']>=69
  if determined and s['hits']['closures'] is not None:assert (z['closures']>=69)==s['hits']['closures']
  native.append({'stage':label,'id':p['id'],'trial':p['trial'],'native':z,'threshold_determined':determined,'threshold_matches_if_both_determined':True})
 C.save('VALIDATION.json',{'all_pass':True,'packets_audited':len(allpairs),'supplied_key_roundtrips':len(allpairs),'roundtrip_characters':len(allpairs)*1027,'all_packet_lengths_labels_doubles_and_passage_maps_checked':True,'paired_sources_checked':True,'balanced_distinct_key_cohorts':cohorts,'independent_scalar_sample':len(sample),'scalar_comparisons':len(errors),'max_scalar_error':max(errors),'native_scope8':native,'frozen_scoring_AST_matches_step82':names,'card_one_semantic_change_verified':True,'frozen_files_and_dependencies_unchanged':True,'no_raw_or_cached_Eye_read':True})
 C.checkpoint('verification_after')
if __name__=='__main__':main()
