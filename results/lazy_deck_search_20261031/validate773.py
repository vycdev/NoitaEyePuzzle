print('773_VALIDATE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from common773 import *
from native773 import Eval,mutate,legal,randkey
from independent773 import lazy,replay
from beam_reference773 import beam
from plant773 import truth,model
from source773 import probability,tree
from reducers773 import rstar
from consumers773 import finalize,validate,instrument
import copy,runpy
clock('validation_before')
land=read('LANDSCAPE_ROWS.json');assert len(land)==504 and sum(r['n'] for r in land)==504000
randoms=read('RANDOM_FRESH.json');assert len(randoms)==14 and sum(r['draws'] for r in randoms)==1400000 and sum(r['DL_draws'] for r in randoms)==140000
# Every data path is an exact synthetic allowlist; no broad repository scan.
reproduced=[]
for idx in [0,35,36,71,100,200,350,503]:
 s=land[idx];tag=s['tag'];p=packet(tag)['params'];plant=truth(tag)['key'];kind={'mixed':-1,'pair':0,'S':1,'reader':2}[s['kind']];path=ROOT/f'generated/landscape{tag}_{s["kind"]}_{s["dose"]}.jsonl';oldrows=[json.loads(l) for l in path.open()];assert len(oldrows)==1000
 for j,row in enumerate(oldrows):
  k=mutate(plant,p,row['seed'],s['dose'],kind);assert legal(k,p);x=Eval(packet(tag)).run(k);new=dict(seed=row['seed'],**{v:x[v] for v in ['D','DL','nodes','capped','exact']});assert new==row,(idx,j)
 # Independent positions recount on one seed per regenerated summary row.
 k=mutate(plant,p,oldrows[0]['seed'],s['dose'],kind);ref=lazy(packet(tag),k);assert all(ref[v]==oldrows[0][v] for v in ['DL','nodes','capped']);reproduced.append(dict(index=idx,tag=tag,kind=s['kind'],dose=s['dose'],regenerated=1000,independent_python=True))
# Every returned positive-source class: independent Python DL plus two replay codecs.
returns=[]
for name in ['pilot','instrument','random_instrument']:
 raw=read('generated/'+name+'_rows.json')
 for r in raw:
  if r['status']!='FOUND':continue
  pk=packet(r['tag']);p=pk['params'];k=r['key'];tx=r['text'];x=lazy(pk,k);assert x['DL']==sum(p['lengths']);assert legal(k,p) and replay(k,tx)==pk['ciphertext'] and model.encode(k,tx)==pk['ciphertext'];assert tree(tx)==p['prefix'] and probability(p,tx)>0;returns.append(dict(tag=r['tag'],phase=r['phase'],seed=r['seed'],DL=x['DL'],nodes=x['nodes'],capped=x['capped'],two_physical_replays=True))
# All pre-cohort256 pairs replay as an independent recount.
checks=read('DECODER_CONTROLS.json')['native_python_256'];assert len(checks)==256
for old in checks:
 pk=packet(old['tag']);k=randkey(pk['params'],773010000+old['i']);x=lazy(pk,k);assert all(x[v]==old[v] for v in ['DL','nodes','capped'])
# Beam validation streams lane1 again and never writes its inputs.
full=read('FULL_SIZE_ROWS.json');assert len(full)==81
B=Path('/Users/vycdev/code/NoitaEyePuzzle/results/clean_class_corner_20261031/generated/main/packets.jsonl');beamrows=[]
with B.open() as f:
 for line in f:
  block=json.loads(line)
  if block.get('id')!='K0_W1' or block.get('control') or block['index']>7:continue
  k=block['key'];k={**k,'n':83,'a':len(k['read']),'m':len(k['core_pairs'][0]),'pairs':k['core_pairs'],'F':k['regionF']};pk=dict(params=dict(n=83,a=k['a'],m=k['m'],f=41,lengths=list(map(len,block['S']))),ciphertext=block['S']);assert replay(k,block['pt'])==block['S'];x=beam(pk,k);old=next(r for r in full if r['cell']=='K0_W1' and r['index']==block['index'] and r['dose']==0);assert x['DL']==old['DL']['median'] and x['nodes']==old['nodes']['median'] and int(x['capped'])==old['capped'];beamrows.append(dict(index=block['index'],**x))
  if len(beamrows)==8:break
pk=packet(749300000);k=truth(749300000)['key'];x=beam(pk,k);old=next(r for r in full if r['cell']=='N13' and r['dose']==0);assert x['DL']==old['DL']['median'] and x['nodes']==old['nodes']['median'];beamrows.append(dict(tag=749300000,**x))
# Rebuild all decision tables in an empty directory; assert raw row counts first.
target=ROOT/'generated/empty_rebuild';target.mkdir(parents=True,exist_ok=False);(target/'generated/tmp').mkdir(parents=True)
def write(name,obj):
 (target/name).write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def compare(name):assert json.loads((target/name).read_text())==read(name),name
write('SLOPE.json',dict(rstar=rstar([r for r in land if r['tag'] in [749200000,749200001]+list(range(753500000,753500006))]),A4_packets_completed=8));compare('SLOPE.json')
a=read('generated/instrument_rows.json');b=read('generated/random_instrument_rows.json');assert len(a)==12 and len(b)==12
strip=lambda rows:[{k:v for k,v in r.items() if k not in ['key','text','canonical']} for r in rows]
write('INSTRUMENT_GATE.json',dict(pass_all=instrument(a,b),anneal=strip(a),random=strip(b)));compare('INSTRUMENT_GATE.json')
pilot=read('generated/pilot_rows.json');assert len(pilot)==12
import statistics
def rank(s):
 hits=[r for r in pilot if r['schedule']==s and r['status']=='FOUND'];return (-len(hits),statistics.median([r['evaluations'] for r in hits]) if hits else float('inf'),s)
schedule=read('SCHEDULE.json');rebuilt={**schedule,'selected':min(range(3),key=rank),'rows':strip(pilot)};write('SCHEDULE.json',rebuilt);compare('SCHEDULE.json')
for name in ['LEDGER.json','LEDGER_SEAL.json']:(target/name).write_bytes((ROOT/name).read_bytes())
write('FINAL_LABEL.json',validate(target));compare('FINAL_LABEL.json')
# Descriptive summaries rebuilt through actual writer, identical timing primitives preserved.
import common773
realroot=common773.ROOT
for name in ['START.json','LANDSCAPE_ROWS.json','FULL_SIZE_ROWS.json']:(target/name).write_bytes((ROOT/name).read_bytes())
common773.ROOT=target
try:runpy.run_path(str(realroot/'summary773.py'),run_name='__main__')
finally:common773.ROOT=realroot
for name in ['LANDSCAPE_SUMMARY.json','INSTRUMENT_SUMMARY.json','FULL_SIZE_SUMMARY.json']:compare(name)
# Frozen prior scientific pins retained.
pins=read('PINS.json');assert all(sha(REPO/p['path'])==p['sha256'] for p in pins)
save('VALIDATION.json',dict(pass_all=True,returned_classes=len(returns),returns=returns,landscape_seed_replays=reproduced,random_input_rows=1400000,landscape_input_rows=504000,independent_decoder_recounts=256,beam_independent=beamrows,empty_rebuild=['SLOPE.json','INSTRUMENT_GATE.json','SCHEDULE.json','FINAL_LABEL.json','LANDSCAPE_SUMMARY.json','INSTRUMENT_SUMMARY.json','FULL_SIZE_SUMMARY.json'],all_prior_pins_retained=True,overall_label=finalize(ROOT)['label'],repair_budget_pass=False))
clock('validation_checkpoint')
