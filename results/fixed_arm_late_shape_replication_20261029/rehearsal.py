import json,os,time,copy,math
from pathlib import Path
from pipeline import *
from preflight import sign
from fractions import Fraction
clock('rehearsal start')
ref=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/tb3_fresh_onset_baseline_20261029/generated/main_v2_packets.jsonl')
by={'en':[],'fi':[]}
for line in ref.open():
 q=json.loads(line)
 if q['id']=='TB3' and len(by[q['language']])<64:by[q['language']].append(q)
base=by['en']+by['fi'];assert len(base)==128
ids=[q['trial'] for q in base];assert len(set(ids))==128
p=G/'fixture_base.json';p.write_text(json.dumps(base,separators=(',',':'))+'\n')
generation=json.loads((P/'REHEARSAL.json').read_text())['generation_seconds']
start=time.monotonic();valid=validate(G/'fixture_packets.jsonl',G/'fixture_scores.jsonl',ids);validation=time.monotonic()-start
ss=read(G/'fixture_scores.jsonl');a=aggregate(ss,False);assert a['groups']==128
# Exercise actual validator against truncation, duplication, source switching and
# scientifically modified ciphertext/score, even after a new file hash is made.
pack=read(G/'fixture_packets.jsonl'); paths=[];detected=[]
def check(name,pp,rr,ids=ids):
 path=G/('bad_'+name+'_packets.jsonl');sp=G/('bad_'+name+'_scores.jsonl')
 for dest,rows in [(path,pp),(sp,rr)]:
  with dest.open('w') as f:
   for x in rows:f.write(json.dumps(x,separators=(',',':'))+'\n')
 h=(sha(path),sha(sp))
 try:validate(path,sp,ids);ok=False
 except (AssertionError,ValueError,IndexError,KeyError):ok=True
 assert ok,(name,h);detected.append({'case':name,'recomputed_sha256':h})
check('missing',pack[:-1],ss[:-1]);check('duplicate',pack[:-1]+pack[:1],ss[:-1]+ss[:1]);check('truncated',pack,ss[:-1]);q=copy.deepcopy(pack);q[1]['source_hash']=pack[3]['source_hash'];check('switched_pair',q,ss)
q=copy.deepcopy(pack);q[0]['S'][0][30]=(q[0]['S'][0][30]+1)%83; r=copy.deepcopy(ss);r[0]=enc(row_score(q[0]));check('scientific_cipher_corruption',q,r)
q=copy.deepcopy(ss);q[0]['S2']+=1;check('scientific_score_corruption',pack,q)
# Exact tests for all-tie, threshold, quantile ranks, infinity and Holm branch.
assert sign([Fraction(0)]*128)['holm_floor']==1
assert quant([float('inf'),0,1,None])['median']==1
assert quant(list(range(128)))['ranks']==[4,125]
assert sign([Fraction(1)]*8)['holm_floor']<.01 and sign([Fraction(1)]*7)['holm_floor']>=.01
finalizer(G/'fixture_scores.jsonl',a)
for name in ['verdict','infinity','quantile']:
 wrong=copy.deepcopy(a)
 if name=='verdict':wrong['directional']['FA16']['outcome']='WRONG'
 if name=='infinity':wrong['cells']['TB3']['all']['ratio']['median']='+inf' if wrong['cells']['TB3']['all']['ratio']['median']!='+inf' else 0
 if name=='quantile':wrong['cells']['TB3']['all']['E8']['ranks'][0]+=1
 try:finalizer(G/'fixture_scores.jsonl',wrong);raise RuntimeError('undetected '+name)
 except AssertionError:pass
dump(P/'REHEARSAL.json',{'status':'PASS','validation':valid,'generation_seconds':generation,'validation_seconds':validation,'detected':detected,'quantile_ranks':[4,125],'all_tie_floor':1,'aggregate_mismatch_detection':['wrong verdict','wrong infinity','wrong quantile'],'scope':'384-row real exporter and independent physical/count validator; corruptions rehashed; fixture sources from authenticated saved stream'})
clock('rehearsal checkpoint')
