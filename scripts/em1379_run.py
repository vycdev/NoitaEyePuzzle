"""EMITBRANCH synthetic-only bounded runner; all solver/checker children reaped.
Regenerate: python -B scripts/em1379_build.py; em1379_run.py init stage0 stage1 stage2 stage3 replay (one action at a time).
"""
import os,sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import ast,ctypes,datetime as dt,hashlib,itertools,json,math,random,resource,shutil,subprocess,time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/em1379';R=ROOT/'results/emitbranch_1379_20261117';OLD=ROOT/'generated/wr1377'
D=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/hw1321');S=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/lb1370')
PY='/Users/vycdev/eyeloop/venv/bin/python';ABC='abcdefghijklmnopqrstuvwxyz ';LIMIT=12600;MARGIN=.00533242768
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
ctypes.CDLL(None).pthread_set_qos_class_self_np(0x09,0)
libproc=ctypes.CDLL('/usr/lib/libproc.dylib')
# Reuse exact serialization and independent physical replay from the allowed predecessor.
names={'utc','awake','read','write','pin','event','clock','checkpoint','rss','childlimits','wave','timed','readers','legal','encrypt','decode','prefix','serialize','packet','seal','score','verify'}
nodes=[n for n in ast.parse((ROOT/'scripts/wr1377_run.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name in names]
assert {n.name for n in nodes}==names
exec(compile(ast.Module(body=nodes,type_ignores=[]),'wr1377_allowed_reuse','exec'),globals());_MODELS={}
_oldverify=verify
def verify(tag,plant):
 _oldverify(tag,plant)
 z=read(R/('VERIFIED_'+tag+'.json'));raw=read(G/'outputs'/(tag+'.json'))
 for k in ('branching','emission_branches','dependency_branches','scored_characters','score_calls','expanded_decided','maximum_decided'):z[k]=raw.get(k,0)
 z['scored_characters_per_1000_nodes']=1000*z['scored_characters']/max(1,z['nodes'])
 z['expanded_decided_per_1000_nodes']=1000*z['expanded_decided']/max(1,z['nodes'])
 write(R/('VERIFIED_'+tag+'.json'),z)
def job(plant,tag,cap,key=None,mode='best',law='W4',branch='emit',width=20000,memory=256<<20,p=None,nodes=0,baseline=False):
 p=p or packet(plant);ip=serialize(p,tag,cap,key,mode,width,memory);op=G/'outputs'/(tag+'.json');assert not op.exists(),tag
 args=[G/('baseline' if baseline else 'refill'),ip,op,mode]
 if not baseline:args += [law,branch,nodes]
 return tag,args,cap+15

def init():
 for sub in ('tmp','cache','inputs','outputs'):(G/sub).mkdir(parents=True,exist_ok=True)
 R.mkdir(parents=True,exist_ok=True);(G/'.gitignore').write_text('*\n');assert not (R/'START.json').exists()
 start=dt.datetime.fromisoformat('2026-11-17T16:48:34+00:00');elapsed=(dt.datetime.now(dt.timezone.utc)-start).total_seconds()
 write(R/'START.json',dict(start_utc=start.isoformat(),recorded_utc=utc(),start_awake=awake()-elapsed,free_bytes=68800000*1024,hard_cap_seconds=LIMIT,workers=2,threads_each=1,rss_limit_bytes=3*1024**3,synthetic_only=True))
 for la in ('en','fi'):shutil.copyfile(OLD/f'lm_{la}.bin',G/f'lm_{la}.bin')
 tags=['toy']+[p+f'_p{f}' for p in ('w4_en0','w4_en1','w4_fi0','w4_fi1','null') for f in (75,50)]
 for tag in tags:shutil.copyfile(OLD/'inputs'/(tag+'.json'),G/'inputs'/(tag+'.json'))
 for f in ('toy_given.json','toy_brute_W4.json','toy_brute_L1249.json'):shutil.copyfile(OLD/f,G/f)
 checkpoint('METHOD_FREEZE',status='FROZEN_BEFORE_ANY_DEV_RUN',source=pin(ROOT/'scripts/em1379_refill.cpp'),builder=pin(ROOT/'scripts/em1379_build.py'),runner=pin(Path(__file__)),predecessor=pin(ROOT/'scripts/wr1377_refill.cpp'),S=[pin(S/f'S_{la}.bin') for la in ('en','fi')],LM=[pin(G/f'lm_{la}.bin') for la in ('en','fi')],inputs=[pin(G/'inputs'/(tag+'.json')) for tag in tags],catalogue='Unchanged W4 support<=4 / row0 identity / 221474 moves at29cards',branch='Earliest hidden position, tie message; multiway letter observation; backward exact path from supplied prefix state; MRV forced-endpoint dependency cells before next letter; prefix MRV only after no emission pending. Singleton endpoint filtering uses unchanged reduce/propagate; unresolved observations retained in each frontier state.',S_rule='Unchanged mean order5 S +.35*decided fraction; empty -3.5. Assigned emission letters count as decided under their retained exact observation. Return top certified S, abstain gap<=.00533242768.',frontier_states=20000,frontier_bytes=256<<20,stage_caps=[2700,2400,3600,2400],budgets=dict(p75=600,p50_fallback=600,p50_expanded=1200,mrv_stats=60,ladder=300,ix83=600),rule1360=read(ROOT/'results/portfolio_1360_20261117/FREEZE.json')['rule'],ladder='Top7 nonzero letters by hidden-suffix occurrence; ties letter ID, nested top4 only if7certifies',source_provenance='Same open1321 plants/seeds as1377; no fresh plant or source fetch; no S change')
 checkpoint('INPUTS',pins=[pin(G/'inputs'/(tag+'.json')) for tag in tags])

def toy_check():
 out={}
 for law,want in [('W4',5),('L1249',2)]:
  expected={tuple(map(tuple,t)) for t in read(G/('toy_brute_'+law+'.json'))};assert len(expected)==want
  for branch in ('mrv','emit'):
   for mode in ('dfs','best'):
    tag=f'toy_{law}_{branch}_{mode}';raw=read(G/'outputs'/(tag+'.json'));assert raw['status']=='ALL',(tag,raw['status'])
    texts=set();p=packet('toy')
    for line in (G/'outputs'/(tag+'.json.texts.jsonl')).open():
     w=json.loads(line)['witness'];key=dict(q=w['q'],T=w['T']);assert legal(key,7,4,law) and encrypt(w['plaintext'],key,7,4)==p['ciphertext'];texts.add(tuple(map(tuple,w['plaintext'])))
    assert texts==expected,(tag,len(texts));out[tag]=len(texts)
 checkpoint('TOY',status='PASS',sets=out,brute_candidates=dict(W4=544320,L1249=226800),brute_reference=[pin(OLD/('toy_brute_'+law+'.json')) for law in ('W4','L1249')],source='Predecessor independent exhaustive permutation enumeration, replayed text sets and every new certificate')
def baseline_check():
 a=read(G/'outputs/mrv_reference128.json');b=read(G/'outputs/mrv_replay128.json')
 fields=('nodes','deepest_emissions','deepest_fixed_rows','deepest_fixed_names','deepest_partial','root_domains','failures','propagator_operations','frontier_peak','beam_pruned','distinct_texts')
 assert all(a[k]==b[k] for k in fields),[(k,a[k],b[k]) for k in fields if a[k]!=b[k]]
 assert a['nodes']==128
 checkpoint('MRV_REPLAY',status='PASS',fixed_node_budget=128,fields_equal=list(fields),nodes=b['nodes'],deepest_emissions=b['deepest_emissions'],same_input=True,baseline='Byte-identical1377 search plus128node external stop')
def controls_check():
 rows=[]
 for la in ('en','fi'):
  ans=read(D/'answers'/('w4_'+la+'0.json'));p=packet('w4_'+la+'0_p50');z=read(G/'outputs'/('knownkey_'+la+'.json'))
  assert legal(ans['key'],29,27) and encrypt(ans['plaintext'],ans['key'],29,27)==p['ciphertext'] and decode(p['ciphertext'],ans['key'],29,27)==ans['plaintext']
  assert z['distinct_texts']==1 and z['certified_best']['plaintext']==ans['plaintext'];rows.append(dict(language=la,lengths=list(map(len,ans['plaintext'])),characters=1027))
 z=read(G/'outputs/oracle.json');ans=read(D/'answers/w4_en0.json');assert z['status']=='ALL' and z['distinct_texts']==1 and z['certified_best']['plaintext']==ans['plaintext']
 assert read(G/'outputs/oracle_wrong.json')['status']=='UNSAT'
 w=z['certified_best'];p=packet('w4_en0_p50');assert legal(w,29,27) and encrypt(w['plaintext'],w,29,27)==p['ciphertext'];assert abs(score(w['plaintext'],p)-w['S_unknown_mean'])<1e-10
 checkpoint('ROUNDTRIP_ORACLE',status='PASS',rows=rows,oracle_correct=1027,wrong_prefix='UNSAT',branch='emit')

def stage0():
 beg=clock('stage0_start');timed(['clang++','-O3','-std=c++17',ROOT/'scripts/em1379_refill.cpp','-o',G/'refill'],'build',120)
 timed(['clang++','-O3','-std=c++17','-I',ROOT/'scripts',G/'baseline.cpp','-o',G/'baseline'],'build_baseline',120)
 checkpoint('BUILD',source=pin(ROOT/'scripts/em1379_refill.cpp'),binary=pin(G/'refill'),baseline=pin(G/'baseline'))
 key=read(G/'toy_given.json')
 for law in ('W4','L1249'):
  for mode in ('dfs','best'):wave([job('toy',f'toy_{law}_{br}_{mode}',120,key,mode=mode,law=law,branch=br,width=0) for br in ('mrv','emit')])
 timed([PY,'-B',__file__,'toy_check'],'toy_check',60)
 wave([job('w4_en0_p75','mrv_reference128',120,branch='mrv',baseline=True),job('w4_en0_p75','mrv_replay128',120,branch='mrv',nodes=128)])
 timed([PY,'-B',__file__,'baseline_check'],'baseline_check',30)
 p=packet('w4_en0_p50');ans=read(D/'answers/w4_en0.json');key=dict(q=[-1]*29,T=ans['key']['T']);wrong=json.loads(json.dumps(p));wrong['crib'][0][0]=(wrong['crib'][0][0]+1)%27
 wave([job('w4_en0_p50','oracle',180,key),job('w4_en0_p50','oracle_wrong',180,key,p=wrong)])
 wave([job('w4_'+la+'0_p50','knownkey_'+la,60,read(D/'answers'/('w4_'+la+'0.json'))['key']) for la in ('en','fi')])
 timed([PY,'-B',__file__,'controls_check'],'controls_check',90)
 assert clock('stage0_finish')-beg<2700;checkpoint('STAGE0',status='PASS',seconds=clock('stage0_checkpoint')-beg)
def run_calls(cases,cap,prefix_tag,branch='emit'):
 calls=[]
 for offset in range(0,len(cases),2):
  pair=cases[offset:offset+2];wave([job(p,prefix_tag+p,cap,branch=branch) for p in pair])
  for p in pair:seal(prefix_tag+p)
  wave([('verify_'+prefix_tag+p,[PY,'-B',__file__,'verify',prefix_tag+p,p],180) for p in pair])
  calls.extend(read(R/('VERIFIED_'+prefix_tag+p+'.json')) for p in pair)
 return calls
def stage1():
 assert read(R/'STAGE0.json')['status']=='PASS';beg=clock('stage1_start')
 calls=run_calls(['w4_en0_p75','w4_fi0_p75','null_p75'],600,'s1_')
 controls=run_calls(['w4_en0_p75','w4_fi0_p75','null_p75'],60,'mrv75_',branch='mrv')
 go=any(z['returned'] and z['returned']['correct']>=1007 for z in calls if not z['plant'].startswith('null'))
 checkpoint('STAGE1',status='COMPLETE',calls=calls,mrv60=controls,expanded50=go,seconds=clock('stage1_finish')-beg);assert clock('stage1_cap')-beg<2400

def stage2():
 beg=clock('stage2_start');expanded=read(R/'STAGE1.json')['expanded50'];cases=['w4_en0_p50','w4_fi0_p50','null_p50']
 if expanded:cases+=['w4_fi1_p50','w4_en1_p50']
 calls=run_calls(cases,1200 if expanded else 600,'s2_')
 controls=run_calls(['w4_en0_p50','w4_fi0_p50','null_p50'],60,'mrv50_',branch='mrv')
 checkpoint('STAGE2',status='COMPLETE',calls=calls,mrv60=controls,expanded=expanded,comparison1334=dict(en=618,fi=596,certificate=False),seconds=clock('stage2_finish')-beg);assert clock('stage2_cap')-beg<3600

def stage3():
 beg=clock('stage3_start');calls=[];supplied={}
 for count in (7,4):
  jobs=[]
  for la in ('en','fi'):
   if count==4 and not any(z['tag']=='ladder7_'+la and z['distinct_texts'] for z in calls):continue
   ans=read(D/'answers'/('w4_'+la+'0.json'));p=packet('w4_'+la+'0_p50');freq={x:sum(y==x and cr is None for row,crib in zip(ans['plaintext'],p['crib']) for y,cr in zip(row,crib)) for x in range(1,27)}
   letters=sorted(freq,key=lambda x:(-freq[x],x))[:count];supplied[str(count)+'_'+la]=letters
   key=dict(q=[-1]*29,T=[row if x in letters or x==0 else [-1]*29 for x,row in enumerate(ans['key']['T'])]);jobs.append(job('w4_'+la+'0_p50',f'ladder{count}_'+la,300,key))
  if jobs:
   checkpoint('LADDER_FREEZE_'+str(count),letters=supplied,definition='Most frequent hidden nonzero letters; ties ID; allnames blank; identity also supplied')
   wave(jobs)
   for tag,args,cap in jobs:seal(tag)
   wave([('verify_'+tag,[PY,'-B',__file__,'verify',tag,'w4_'+tag.rsplit('_',1)[1]+'0_p50'],180) for tag,args,cap in jobs])
   calls.extend(read(R/('VERIFIED_'+tag+'.json')) for tag,args,cap in jobs)
 olddepth={'w4_en0_p75':24,'w4_fi0_p75':27,'null_p75':55,'w4_en0_p50':9,'w4_fi0_p50':62,'null_p50':55}
 deep=any(z['deepest_emissions']>=3*olddepth[z['plant']] for st in (1,2) for z in read(R/f'STAGE{st}.json')['calls'])
 checkpoint('STAGE3_W4',status='COMPLETE',ladder=calls,threefold_deeper=deep,seconds=clock('stage3_w4_finish')-beg)
 # Optional83-card diagnostics are separately launched only within this stage cap.
 if deep:ix83(beg)
 checkpoint('STAGE3',status='COMPLETE',ladder=calls,threefold_deeper=deep,ix83='run' if deep else 'SKIPPED_RULE_no_threefold_depth',seconds=clock('stage3_finish')-beg);assert clock('stage3_cap')-beg<2400

def ix83(beg):
 # Same compiled flag and unchanged1375 L1249 catalogue; W4 copy differs only catalogue selector.
 old=ROOT/'generated/ix83_1375';jobs=[]
 for name in ('en75','null75'):
  ip=G/'inputs'/('ix83_'+name+'.txt');lines=(old/'inputs'/('B_'+name+'.txt')).read_text().splitlines();head=lines[0].split();head[3]='600';lines[0]=' '.join(head);ip.write_text('\n'.join(lines)+'\n');op=G/'outputs'/('ix83_'+name+'.json')
  jobs.append(('ix83_'+name,[G/'refill',ip,op,'best','L1249','emit','0'],615))
 assert clock('ix83_start')-beg+800<2400
 wave(jobs)
 for tag,_,_ in jobs:seal(tag)
 checkpoint('IX83',status='SEALED',calls=[dict(tag=t,**{k:v for k,v in read(G/'outputs'/(t+'.json')).items() if k in ('nodes','distinct_texts','deepest_emissions','deepest_fixed_rows','deepest_fixed_names','status','maximum_decided')}) for t,_,_ in jobs])

def replay():
 frozen=read(R/'METHOD_FREEZE.json');assert pin(ROOT/'scripts/em1379_refill.cpp')==frozen['source']
 assert pin(ROOT/'scripts/em1379_run.py')==frozen['runner']
 for p in frozen['S']+frozen['LM']+frozen['inputs']:assert pin(ROOT/p['path'])==p
 assert pin(G/'refill')==read(R/'BUILD.json')['binary']
 for f in sorted(R.glob('SEAL_*.json')):
  z=read(f)
  for name in ('input','output','stream'):
   if z[name]:assert pin(ROOT/z[name]['path'])==z[name]
 events=[json.loads(line) for line in (R/'CHILDREN.jsonl').open()];launched=[e['pid'] for e in events if e['event']=='launch'];reaped=[e['pid'] for e in events if e['event'] in ('reap','cleanup_reap')];assert [p for p in launched if p not in reaped] in ([],[os.getpid()])
 checkpoint('FINAL_REPLAY',status='PASS',source_binary_S_inputs_unchanged=True,other_children_reaped=True,peak_rss_bytes=max(e.get('peak_rss_bytes',0) for e in events),synthetic_only=True)
def final_replay():timed([PY,'-B',__file__,'replay'],'final_replay',120)
if __name__=='__main__':
 if sys.argv[1]=='verify':verify(*sys.argv[2:])
 else:globals()[sys.argv[1]]()
