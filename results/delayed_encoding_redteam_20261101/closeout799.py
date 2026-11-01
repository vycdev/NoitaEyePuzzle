print('799_CLOSEOUT_ENTRY',flush=True);import faulthandler;faulthandler.enable()
from runtime799 import *
from spec799 import *
from observer799 import observe,probability,canonical,patterns,legal
from cnf799 import project
from historical799 import project as historical
from pipeline799 import roundtrip,render
from validate799 import validate_row,witness
from collections import Counter
clock('stage5_before_independent_closeout')
assert not read('PILOT_GATE.json')['passed']
for row in read('INDEPENDENT_SEAL.json')['files']:assert sha(D/row['path'])==row['sha256']
selected=[p for p in cells() if name(p) in ['R6A2K1D1','R6A2K2D1']]
rebuilds=[]
for idx in (1,2):
 root=D/'generated'/('empty_rebuild'+str(idx));assert not root.exists();root.mkdir()
 summary=[]
 for p in selected:
  clock('stage5_rebuild'+str(idx)+'_before_'+name(p))
  # Literal Python push-location enumeration is independent of the C++ gather catalogue.
  source=list(texts(p));assert len(source)==counts(p)['source_texts']==32
  assert sum(probability(p,t) for t in source)==1
  cat={};nums=Counter();base=0
  for B,R in banks(p):
   for Us in itertools.product(options(p,B),repeat=p['a']):
    key=B,R,Us,tuple(range(p['n']));assert legal(p,*key);base+=1
    for text in source:
     c=canonical(sum(observe(p,*key,text),()));cat.setdefault(c,set()).add(text);nums[c,sum(text,())]+=1
  assert base==counts(p)['base_keys']
  saved={};savednums={}
  for line in (D/'generated'/('pilot_'+name(p)+'.tsv')).read_text().splitlines():
   pair,m,w=line.split('\t');c,t=pair.split('/');c=tuple(map(int,c));t=tuple(map(int,t));text=t[:5],t[5:];witness(p,c,text,w);saved.setdefault(c,set()).add(text);savednums[c,t]=int(m)
  assert cat==saved and nums==savednums
  stats=dict(cell=name(p),base_keys=base,labelled_keys=base*math.factorial(p['n']),source_texts=len(source),patterns=0,labelled_fibres=0,nonempty=0,empty=0,named_classes=0,anonymous_classes=0,rival_fibres=0,open_nonempty=0,canonical_witness_multiplicity=0,all_labelled_witness_multiplicity=0,reencrypted_representatives=len(nums),historical_compared=0,new_compared=0,mismatches=0)
  with (root/(name(p)+'.jsonl')).open('w') as f:
   for c in patterns(7,p['n']):
    truth=cat.get(c,set());got=project(p,(c[:5],c[5:]));assert truth==got;stats['new_compared']+=1
    if p['k']==2:
     h,raw=historical(p,(c[:5],c[5:]));assert truth==h;stats['historical_compared']+=1
    anon={canonical(sum(t,())) for t in truth};r=max(c)+1;stab=math.factorial(p['n']-r);orbit=math.factorial(p['n'])//stab
    weights={''.join(map(str,sum(t,()))):nums[c,sum(t,())]*stab for t in sorted(truth)}
    stats['patterns']+=1;stats['labelled_fibres']+=orbit;stats['nonempty']+=bool(truth);stats['empty']+=not truth;stats['named_classes']+=len(truth);stats['anonymous_classes']+=len(anon);stats['rival_fibres']+=len(anon)>1;stats['open_nonempty']+=bool(truth) and r>p['f'];stats['canonical_witness_multiplicity']+=sum(weights.values());stats['all_labelled_witness_multiplicity']+=sum(weights.values())*orbit
    f.write(json.dumps(dict(cipher=c,named=sorted(weights),anonymous=sorted(anon),multiplicities=weights,labelled_fibre_orbit=orbit,deck_stabilizer=stab,source_positive=[1,32],new_equal=True,historical_equal=True if p['k']==2 else None),sort_keys=True,separators=(',',':'))+'\n')
  assert stats['patterns']==876 and stats['labelled_fibres']==6**7
  assert stats['all_labelled_witness_multiplicity']==base*32*math.factorial(6)
  summary.append(stats)
 report=dict(controls=True,order=True,inputs=False,complete=False,sensitive=True,timely=False,historical_mismatch=False,confirmed=False,own_mismatch=False,fibres=sum(x['patterns'] for x in summary),classes=sum(x['named_classes'] for x in summary),empty=sum(x['empty'] for x in summary))
 result=roundtrip(report);assert validate_row(report,result)
 (root/'SUMMARY.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n');(root/'FINAL_INPUT.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');(root/'FINAL_LABEL.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');(root/'ROW.md').write_text(render(report));assert read('generated/'+root.name+'/FINAL_LABEL.json')['label']=='INPUT_LIMITED'
 files=[p.name for p in root.iterdir()];rebuilds.append(dict(directory=root.name,empty_at_start=True,files={x:sha(root/x) for x in sorted(files)},summary=summary))
 clock('stage5_rebuild'+str(idx)+'_checkpoint')
assert rebuilds[0]['files']==rebuilds[1]['files']
save('PILOT_FINITE_SUMMARY.json',rebuilds[0]['summary']);save('FINAL_INPUT.json',report);save('FINAL_LABEL.json',{**result,'stage3':'PILOT_TOO_SLOW','full_domain':'NOT_RUN','original795_source':'INPUT_LIMITED_NINE_BODY_ONLY','original795_k1':'INPUT_LIMITED_K2_ASSERTION','due_cadence_credit':False,'recovery_credit':0,'readable_eye_text':False,'proof_tool':'PROOF_TOOL_UNAVAILABLE'})
(D/'ROW.md').write_text(render(report))
save('VALIDATION.json',dict(passed_for_completed_pilot=True,whole_audit_complete=False,empty_rebuilds=rebuilds,all_expected_pilot_counts=True,independent_physical_direction=True,whole_label='INPUT_LIMITED',no_regrade795=True,required_controls_before_pilot=True,late_required_controls=0,independent_seal_preserved=True))
clock('stage5_validation_checkpoint')
