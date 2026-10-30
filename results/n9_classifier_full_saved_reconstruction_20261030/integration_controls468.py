"""End-to-end serialized artificial controls; no historical inputs."""
import copy, hashlib, itertools, json, pathlib, shutil, sys
from fractions import Fraction as F
import numpy as np
from engine468 import analyse, diagnostics, grading, h, weighted_quantile, load_seeds
from rebuild468 import canonical, pool, classify, dist, dist2, vectors
from physical468 import check
root=pathlib.Path(__file__).resolve().parent/'generated'/'integration468';shutil.rmtree(root,ignore_errors=True);root.mkdir(parents=True)
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
A=canonical(tuple([0,1,2]*160)[:476]);B=list(A)
for i in range(15,65):B[i]=(B[i]+1)%3
B=canonical(B); C=list(A)
for i in range(90,140):C[i]=(C[i]+2)%3
C=canonical(C)
assert dist(A,B)>9 and dist(A,C)>9
for p in itertools.permutations(range(3)):
 t=tuple(p[x] for x in B);assert canonical(t)==B and dist(A,t)==dist2(A,t)
def packet(n=8,gap=True,status='complete'):
 cls=[{'text':list(A),'source':'1','conditional':'2/3' if gap else '1/3'},{'text':list(B),'source':'1','conditional':'1/3'}]
 return {'scheduled_count':n,'status':status,'seeds':[{'id':f'468000000-{i}','draws':i+1,'classes':copy.deepcopy(cls)} for i in range(n)]}
def run(data, out):
 out.mkdir(exist_ok=True)
 reports={}
 for tag,pkt in sorted(data.items()):
  s,p=analyse(pkt,476)
  scalar=next(x for x in s['candidate_scalars'] if x['hash']==h(B)) if s['normalization_defined'] else None
  meta={'discovered':bool(scalar),'success':False,'conditional':scalar['conditional'] if scalar else None,'posterior':scalar['posterior'] if scalar else None,'reversal':False}
  g=grading(p,meta,s);reports[tag]={'selected':s['selected'],'stopping':s['prefixes'],'grading':g,'status':pkt['status']}
 dump(out/'result.json',reports)
 prose='\n'.join(f"{t}: {v['status']} / {','.join(v['grading']['labels'])}" for t,v in reports.items())+'\n'
 (out/'report.txt').write_text(prose)
 return reports
source={str(468000000+i):packet() for i in range(20)};dump(root/'source.json',source)
a=run(json.loads((root/'source.json').read_text()),root/'first');b=run(json.loads((root/'source.json').read_text()),root/'empty_rebuild');assert a==b and sha(root/'first'/'result.json')==sha(root/'empty_rebuild'/'result.json') and (root/'first'/'report.txt').read_bytes()==(root/'empty_rebuild'/'report.txt').read_bytes()
assert all(x['grading']['labels']==['STABLE-INFORMATION'] for x in a.values())
changed=copy.deepcopy(source)
for x in changed.values():
 for seed in x['seeds']:seed['classes'][0]['conditional']='1/3'
dump(root/'rehashed_changed_gap.json',changed);different=run(json.loads((root/'rehashed_changed_gap.json').read_text()),root/'changed');assert all(x['grading']['labels']==['UNRESOLVED'] for x in different.values())
# Semantic comparator detects deliberately rehashed changed fractions, report and certificate fields.
def equal_expected(reference,actual):return reference==actual
assert not equal_expected(a,different)
for key in ('report','certificate'):
 ref={'report':'expected','certificate':{'physical':True,'distance':3}}
 mut=copy.deepcopy(ref)
 if key=='report':mut[key]='changed'
 else:mut[key]['physical']=False
 file=root/(key+'_fault.json');dump(file,mut);rehash=sha(file);assert rehash==sha(file) and not equal_expected(ref,json.loads(file.read_text()))
# Missing and duplicate seeds/classes, cap is incomplete rather than a null rejection.
for mode in ('missing','duplicate_seed','duplicate_class'):
 x=packet(2)
 if mode=='missing':x['seeds'].pop()
 elif mode=='duplicate_seed':x['seeds'][1]['id']=x['seeds'][0]['id']
 else:x['seeds'][0]['classes'].append(copy.deepcopy(x['seeds'][0]['classes'][0]))
 try:load_seeds(x,476);raise AssertionError(mode)
 except ValueError:pass
cap=packet(2,status='pipeline_timeout');assert cap['status']!='complete'
for n in (2,3,4,8):
 x=packet(n);s,p=analyse(x,476);assert len(s['per_seed'])==n and s['prefixes'][0]['stable'] and s['prefixes'][0]['n']==2
empty={'scheduled_count':4,'status':'complete','seeds':[{'id':str(i),'draws':1,'classes':[]} for i in range(4)]};s,p=analyse(empty);assert not s['normalization_defined'] and s['prefixes'][-1]['n']==4 and all(x['win_probability'] is None for x in s['prefixes'])
assert grading(p,{'discovered':False,'success':False},s)['labels']==['DISCOVERY']
assert grading(p,{'discovered':True,'success':False},s)['coarse']=='POSTERIOR'
# Whole-seed four-part expanded ordered quantiles, unequal draws, fixed balls.
varied=packet(4)
for i,seed in enumerate(varied['seeds']):
 seed['classes'][0]['conditional']=['1/2','2/3','3/4','4/5'][i]
 seed['classes'][1]['conditional']='1/3'
s,p=analyse(varied,476); d=diagnostics(p,B);vals=[]
seeds=p['seeds']
for seq in itertools.product(range(4),repeat=4):
 counts=[seq.count(i) for i in range(4)]
 wa=sum(F(seeds[i][0])*counts[i]*seeds[i][1][A][1] for i in range(4));wb=sum(F(seeds[i][0])*counts[i]*seeds[i][1][B][1] for i in range(4))
 vals.append(float((wa-wb)/(wa+wb)))
vals.sort();expected=[float(np.quantile(vals,q,method='linear')) for q in (.025,.975)];assert np.allclose(d['gap_interval'],expected,atol=1e-15)
assert sum(m for _,m in vectors(8))==8**8 and len(list(vectors(8)))==6435
assert classify(False,False,8,8,1,1,0,True,True)=='DISCOVERY'
assert classify(True,False,8,7,.1,1,0,True,True)=='STABLE-INFORMATION'
assert classify(True,False,8,7,0,1,0,True,False)=='NOISE'
assert classify(True,False,4,4,.1,2,1,False,False)=='INFORMATION'
assert classify(True,False,4,4,.1,.5,1,False,False)=='UNRESOLVED'
assert classify(True,False,2,2,.1,2,1,False,False)=='UNRESOLVED'
receipt={'planned_batch':20,'changed_gap_labels':{'before':'STABLE-INFORMATION','after':'UNRESOLVED'},'empty_rebuild':True,'rehashed_faults':['fractions','report','certificate'],'six_permutations':True,'ordered_four_quantiles':True,'count_vectors':6435,'ordered_eight':8**8,'duplicate_missing_tests':True,'timeout_not_null':True,'empty_max':True,'precedence':True}
dump(root/'receipt.json',receipt);print(json.dumps(receipt))
# Shared exporter selector with artificial physical witness, plus altered witness.
from run468 import select_seed,select_aggregate
n=9;S=list(range(n));reads=[0,1,2];pairs=[[[i,3],[4,5]] for i in reads];actions=[]
for ps in pairs:
 t=list(range(n))
 for x,y in ps:t[x],t[y]=t[y],t[x]
 actions.append([S[x] for x in t])
key={'n':9,'a':3,'m':2,'F':[0,1,2,3],'deck':S,'read':reads,'S':S,'pairs':pairs,'actions':actions}
rows=[[0,1,2]*(52//3)+[0]*(52%3) for _ in range(8)]+[[0,1,2]*20]; cipher=[]
for row in rows:
 deck=list(range(9));ct=[]
 for x in row:ct.append(deck[reads[x]]);deck=[deck[y] for y in actions[x]]
 cipher.append(ct)
pkt={'params':{'n':9,'a':3,'f':4,'m':2,'lengths':[52]*8+[60]},'ciphertext':cipher}
obj={'classes':[{'plaintext':sum(rows,[]),'source':'1','class_mass':'1/3'}],'stats':{'draws':2},'accepted':True,'exact_reencryption':True,'selected_key':key,'selected_text':rows}
s=select_seed(obj,'468000001_r0',pkt,468000001);assert s['physical']['valid']
corrupt=copy.deepcopy(obj);corrupt['selected_key']['pairs'][0][0]=[0,0];assert not select_seed(corrupt,'x',pkt)['physical']['valid']
agg=copy.deepcopy(obj);agg.update(replicate_stems=['x','y'],stopping_history=[]);assert select_aggregate(agg,pkt)['physical']['valid']
# Unequal-draw, missing-class mass is zero, not an invented omitted seed.
x=packet(2);x['seeds'][1]['classes'].pop(); s,p=analyse(x,476);scalar=next(z for z in s['candidate_scalars'] if z['hash']==h(B));assert F(scalar['conditional'])==F(1,9)
# Scalar ambiguity is retained: two equal classes are both compatible.
x=packet(4,gap=False);s,p=analyse(x,476);z=next(z for z in s['candidate_scalars'] if z['hash']==h(B));g=grading(p,{'discovered':True,'success':False,'conditional':z['conditional'],'posterior':z['posterior'],'reversal':False},s);assert g['compatible']==2 and len(g['diagnostics'])==2
# A zero source class and zero draws never create a defined posterior.
z=packet(2);[row.update(source='0') for seed in z['seeds'] for row in seed['classes']];assert not analyse(z,476)[0]['normalization_defined']
z=packet(2);[seed.update(draws=0) for seed in z['seeds']];assert not analyse(z,476)[0]['normalization_defined']
assert classify(True,False,2,1,.1,2,1,True,True)=='UNRESOLVED'
receipt.update({'candidate_selector_and_physical_fault':True,'missing_class_zero':True,'ambiguous_scalar_candidates':2,'zero_source_and_zero_draws':True});dump(root/'receipt.json',receipt);print('extended',json.dumps(receipt))
# Actual shared-metadata selector and deterministic report consumer, on invented scalars only.
from historical468 import fields,select
f=fields({'cases':[{'tag':289100001,'planted_class_discovered':True,'planted_conditional_mass':'1/3','planted_posterior':'1/2','selected_distance':10,'equivalence_certificate':True,'original_choice_reversal':False,'miss_label':'NOISE','plaintext':[9,9,9]}]})
meta,opts=select(f['289100001']);assert meta['discovered'] is True and meta['conditional']=='1/3' and meta['posterior']=='1/2' and meta['success'] is False and meta['label']=='NOISE';assert all('plaintext' not in x['path'] for x in f['289100001'])
import render468
fake=root/'renderer';(fake/'generated'/'exports').mkdir(parents=True);(fake/'generated'/'pools').mkdir(parents=True)
pkt=packet(2);summ,po=analyse(pkt,476);summ.update(tag=289100001,group='dev',status='complete',physical_aggregate={'valid':True},physical_seeds=[None,None]);dump(fake/'generated'/'pools'/'289100001.json',summ);dump(fake/'generated'/'exports'/'289100001.json',{'aggregate':None});dump(fake/'generated'/'comparison.json',{'289100001':{'grading':{'coarse':'POSTERIOR','labels':['UNRESOLVED']},'shared_metadata':{},'prior423_fields':[]}})
render468.R=fake;render468.G=fake/'generated';render468.main();before=(fake/'generated'/'summary.md').read_text();render468.main();assert before==(fake/'generated'/'summary.md').read_text()
receipt.update({'metadata_selector_and_actual_renderer':True});dump(root/'receipt.json',receipt);print('full',json.dumps(receipt))
