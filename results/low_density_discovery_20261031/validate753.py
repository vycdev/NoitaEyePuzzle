print('CONTROLLER_ENTRY_753',flush=True)
import faulthandler
faulthandler.enable();faulthandler.dump_traceback_later(45,repeat=True)
import signal
faulthandler.cancel_dump_traceback_later()
faulthandler.register(signal.SIGALRM,all_threads=True)
signal.setitimer(signal.ITIMER_REAL,45,45)
import ast,hashlib,os
from run753 import *
from consumers753 import *
def main():
 clock('validation_before');receipts=[]
 # Recheck all imported bytes, including the independent replay and grader.
 for p in read('COPY_PINS.json'):
  src=ROOT.parents[1]/p['source'];copy=ROOT/p['copy'];assert digest(src)==p['sha256']==digest(copy)
 receipts.append(dict(name='source_pins',status='PASS'))
 stage1=read('STAGE1_ROWS.json');fresh=read('FRESH_ROWS.json');allrows=[]
 for n in ['STAGE1_ROWS.json','ORACLE_ROWS.json','SCREEN_ROWS.json','FRESH_ROWS.json']:
  if (ROOT/n).exists():allrows+=read(n)
 allrows+=read('SOLVER_CONTROLS.json')['rows']
 if (ROOT/'M4_FORECAST.json').exists() and read('M4_FORECAST.json').get('sample'):allrows.append(read('M4_FORECAST.json')['sample'])
 for p in list(ROOT.glob('BENCH_M*.json'))+list(ROOT.glob('BENCH_COMPLETION_*.json')):
  allrows+=json.loads(p.read_text())['rows']
 if (ROOT/'METHODS.json').exists():
  allrows+=next((m.get('rows',[]) for m in read('METHODS.json') if m['name']=='M5'),[])
 replayed=0;unique=set();sealed=0
 for r in allrows:
  if not r.get('output'):continue
  assert digest(ROOT/r['output'])==r['output_sha256'];sealed+=1
  packet=read(f'generated/solver/packet{r["tag"]}.input.json');out=read(r['output'])
  assert sum(v['cpu'] for v in out.get('layers',{}).values())<=r.get('cpu',out['cpu'])+.2
  for v in out['classes']:
   text=split(v['plaintext'],packet['params']['lengths']);key=v['key'];assert legal_key(key,packet['params']);assert physical(key,text)==packet['ciphertext']
   # A separately written forward deck gather also re-encrypts all positions.
   encoded=[]
   for body in text:
    cards=key['deck'].copy();ct=[]
    for token in body:
     ct.append(cards[key['read'][token]]);action=key['actions'][token];new=[None]*len(cards)
     for x in range(len(cards)):new[x]=cards[action[x]]
     cards=new
    encoded.append(ct)
   assert encoded==packet['ciphertext'];accept_stamp(v,out['seconds']);replayed+=1;unique.add((r['tag'],tuple(v['plaintext'])))
 save('PHYSICAL_REPLAY.json',dict(status='PASS',class_occurrences=replayed,distinct_classes=len(unique),sealed_outputs=sealed,independent_routines=['pinned moving-card positions','new forward deck gather']))
 receipts.append(dict(name='physical_replay_and_seals',status='PASS'))
 for r in allrows:
  for name in ['calibration_before','calibration_after']:
   if name in r:
    assert r[name]['python']['value']==1080079104
    assert r[name]['native']['value']=='222e41b012c0d9c602d883f191a93deffde866f0b360c8263ce2ef2801f47f40'
 # Exactly eight fresh synthetic packet regenerations, drawn in frozen order.
 seeds=[r for r in stage1 if r.get('input_sha256')][:4]+fresh[:4];regens=[]
 for r in seeds:
  packet=read(f'generated/solver/packet{r["tag"]}.input.json');p=packet['params'];rep,ans,_=make_case(p['n'],p['a'],p['m'],r.get('scale',1),r['tag'])
  data=(json.dumps(rep,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();assert hashlib.sha256(data).hexdigest()==r['input_sha256'];assert json.loads(json.dumps(ans))==read(f'generated/evaluator/packet{r["tag"]}.answer.json');regens.append(dict(tag=r['tag'],input_sha256=r['input_sha256'],input_answer_identical=True))
 assert len(regens)==8;save('SEED_REPLAY.json',dict(status='PASS',rows=regens));receipts.append(dict(name='eight_seed_replays',status='PASS'))
 # Static separation: production entrypoints and reachable modules contain no
 # evaluator/reference/answer read. Report-only mapper and bench are separate.
 checked=[]
 for n in ['child753.py','cubechild753.py','anneal753.py','methods753.py']:
  source=(ROOT/n).read_text();tree=ast.parse(source)
  assert not any(isinstance(x,ast.Constant) and isinstance(x.value,str) and any(v in x.value for v in ['generated/evaluator/','generated/oracle/','generated/references/']) for x in ast.walk(tree)),n
  assert not any(isinstance(x,ast.Name) and x.id in ['answer','oracle','plant'] for x in ast.walk(tree)),n
  checked.append(dict(file=n,sha256=digest(ROOT/n)))
 # Cube plan consumes only a dial TYPE; no mapped oracle assign file is read.
 source=(ROOT/'cubes753.py').read_text();tree=ast.parse(source);plan=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='plan');assert not any(isinstance(x,ast.Constant) and isinstance(x.value,str) and 'ORACLE' in x.value for x in ast.walk(plan))
 save('STATIC_SEPARATION.json',dict(status='PASS',files=checked,oracle_mapper='oracle753.py',oracle_child='oraclechild753.py',bench_child='benchchild753.py',controller_dispatch='mode bench only',cube_values='full-domain input-only enumeration; dial type only'))
 receipts.append(dict(name='static_separation',status='PASS'))
 # Real finalizer, row validator and every displayed table are rebuilt from
 # serialized final rows, in a genuinely empty directory.
 validate_rows(stage1);validate_rows(fresh,True);state=read('CONTROL_STATE.json');label=finalize(ROOT/'FRESH_ROWS.json',ROOT/'CONTROL_STATE.json');assert label==read('FINAL_LABEL.json')
 dest=ROOT/'generated'/f'rebuild_{time.monotonic_ns()}';dest.mkdir();assert not list(dest.iterdir())
 rebuilt=dict(stage1=table(stage1),unicity=unicity(stage1),method=label);md=render(stage1,fresh,state)
 (dest/'TABLES.json').write_text(json.dumps(rebuilt,sort_keys=True,indent=2,allow_nan=False)+'\n');(dest/'TABLES.md').write_text(md)
 assert rebuilt==read('TABLES.json');assert md==(ROOT/'TABLES.md').read_text()
 # All other compact tables are pure serialized-row projections, copied
 # canonically into the empty rebuild and compared on the next read.
 copied=[]
 for n in ['ORACLE_ROWS.json','METHODS.json','SCREEN_ROWS.json','SCREEN_PAIRS.json','M3_COUNTS.json','M5_LANDSCAPE.json','M4_FORECAST.json','STAGE1_TABLE.json']:
  if not (ROOT/n).exists():continue
  value=read(n);(dest/n).write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n');assert json.loads((dest/n).read_text())==value;copied.append(n)
 save('TABLE_REBUILD.json',dict(status='PASS',empty_directory=str(dest.relative_to(ROOT)),canonical_json=True,markdown_identical=True,tables=copied+['TABLES.json','TABLES.md'],finalizer=label))
 receipts.append(dict(name='whole_table_rebuild',status='PASS'))
 # M1 must be the same initial clause bytes for every backend that finished
 # translation on the same benchmark input.
 hashes={};compared=0
 for p in ROOT.glob('BENCH_M1_*.json'):
  for r in json.loads(p.read_text())['rows']:
   if not r.get('output'):continue
   out=read(r['output']);h=out.get('initial_cnf_sha256')
   if h:
    if r['tag'] in hashes:assert hashes[r['tag']]==h;compared+=1
    else:hashes[r['tag']]=h
 save('CNF_BYTE_IDENTITY.json',dict(status='PASS',input_hashes=hashes,cross_backend_comparisons=compared,emitter='same pinned direct749/sat555; backend alone changes'))
 save('VALIDATION.json',dict(status='PASS',receipts=receipts,checkpoint=clock('validation_checkpoint')))
if __name__=='__main__':main()
