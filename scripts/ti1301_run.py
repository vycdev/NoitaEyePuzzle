"""Whole-class equality proposals on synthetic small-deck practice puzzles.

Owned paths only. No Eye ciphertext is opened. Timed outputs are sealed before
answer-based grading; this is procedural separation, not operating-system blinding.
"""
import os, sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import ast, collections, ctypes, datetime as dt, hashlib, itertools, json, math, random, re, shutil, signal, subprocess, time, unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/ti1301';R=ROOT/'results/tcties_1301_20261111'
OLD=ROOT/'results/tcladder_1283_20261110/v2';OG=ROOT/'generated/tq1283/v2'
START=dt.datetime.fromisoformat('2026-11-11T05:22:30+00:00');PY='/Users/vycdev/eyeloop/venv/bin/python'
ABC='abcdefghijklmnopqrstuvwxyz ';L=[98,102,117,101,136,123,118,119,113]
NODES=[(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
for d in ('tmp','cache','inputs','answers','outputs','ties'):(G/d).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=G/'tmp'/('atomic_'+hashlib.sha256(str(p).encode()).hexdigest());tmp.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False,ensure_ascii=False)+'\n');os.replace(tmp,p)
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
 p=Path(p);b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def event(n,x):
 with (R/(n+'.jsonl')).open('a')as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage,solver=False,**kw):
 elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();free=shutil.disk_usage(ROOT).free;event('CLOCK',dict(stage=stage,charged_awake_seconds=elapsed,free_bytes=free,**kw));assert elapsed<14400,'FOUR_HOUR_LIMIT'
 if solver:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
 return elapsed

def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names];assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/tq1283_common.py',{'normalize','readers','inverse','defect','legal','keygen','encrypt','decrypt','certificate'},globals())
base_certificate=certificate
import numpy as np
from scipy.optimize import linear_sum_assignment
defs(ROOT/'scripts/tq1283_model.py',{'source','Union','lm_score','make'},globals())
defs(ROOT/'scripts/tq1283_child.py',{'parse'},globals())

def violations(text,groups):return sum(text[b][t]!=text[g[0][0]][g[0][1]]for g in groups for b,t in g)
def certificate(p,key,text):return base_certificate(p,key,text) and not violations(text,p['ties'])
def partition(edges):
 off=[sum(L[:b])for b in range(9)];u=Union(sum(L));dd=collections.defaultdict(list)
 for (b,t),(c,v)in edges:u.join(off[b]+t,off[c]+v)
 for b,n in enumerate(L):
  for t in range(n):dd[u.find(off[b]+t)].append([b,t])
 return sorted(dd.values(),key=lambda g:g[0])
def opening_edges():
 edges=[]
 for depth,children in NODES:
  for child in children:
   for b in child[1:]:edges.extend([[[child[0],t],[b,t]]for t in range(depth)])
 return edges

def groups_for(windows):
 geo=read(ROOT/'results/eyegeom_1279_20261110/EYE_GEOMETRY.json')['S3'];edits=set(map(tuple,geo['edit_cells']));edges=opening_edges()+geo['fixed_background']
 for w in windows:
  for k in range(w['n']):
   x=[w['i'],w['s']+k];y=[w['j'],w['t']+k]
   if tuple(x)not in edits and tuple(y)not in edits:edges.append([x,y])
 groups=partition(edges)
 assert all(len(g)==1 for g in groups if any(tuple(c)in edits for c in g));return groups

def shuffle_groups(groups,p,seed):
 # Fix the opening tree, supplied cells and excluded edit cells. Permute only
 # the remaining cells: this preserves the size profile and the exact number
 # of letters propagated from supplied prefixes, without consulting answers.
 fixed={tuple(c)for g in partition(opening_edges())if len(g)>1 for c in g}
 fixed|={tuple(c)for c in read(ROOT/'results/eyegeom_1279_20261110/EYE_GEOMETRY.json')['S3']['edit_cells']}
 fixed|={(b,t)for b,row in enumerate(p['crib'])for t,x in enumerate(row)if x is not None}
 cells=[(b,t)for b,n in enumerate(L)for t in range(n)if(b,t)not in fixed];perm=cells[:];random.Random(seed).shuffle(perm);mapping=dict(zip(cells,perm))
 out=sorted([sorted([list(mapping.get(tuple(c),tuple(c)))for c in g])for g in groups],key=lambda g:g[0])
 assert sorted(map(len,out))==sorted(map(len,groups));assert all(len(g)==1 for g in out if any(tuple(c)in {tuple(v)for v in read(ROOT/'results/eyegeom_1279_20261110/EYE_GEOMETRY.json')['S3']['edit_cells']}for c in g))
 return out

def propagated(p):
 crib=[r[:]for r in p['crib']]
 for g in p['ties']:
  vals={crib[b][t]for b,t in g if crib[b][t]is not None};assert len(vals)<=1,'CONTRADICTORY_SUPPLIED_CLASS'
  if vals:
   x=next(iter(vals))
   for b,t in g:crib[b][t]=x
 return dict(p,crib=crib)

def native_input(p,path):
 z=[p['n'],p['a'],9,*p['readers']]
 for ct,crib in zip(p['ciphertext'],p['crib']):z.extend([len(ct),*ct,*[-1 if x is None else x for x in crib]])
 ids={tuple(c):i for i,g in enumerate(p['ties'])for c in g};z.extend([len(p['ties']),*[ids[b,t]for b,n in enumerate(L)for t in range(n)]])
 Path(path).write_text(' '.join(map(str,z))+'\n')

def child(args,tag,timeout):
 clock('launch_'+tag,solver=True);beg=time.monotonic();log=G/'tmp'/(tag+'.log')
 with log.open('w')as fd:
  c=subprocess.Popen([str(x)for x in args],stdout=fd,stderr=subprocess.STDOUT);event('CHILDREN',dict(event='launch',tag=tag,pid=c.pid,timeout=timeout))
  try:rc=c.wait(timeout=timeout)
  except BaseException:
   c.kill();c.wait();raise
  finally:
   if c.poll()is None:c.kill();c.wait()
   event('CHILDREN',dict(event='reap',tag=tag,pid=c.pid,returncode=c.returncode,reaped=True,seconds=time.monotonic()-beg))
 return rc

def build():
 text=(ROOT/'scripts/tq1283_search.cpp').read_text();assert hashlib.sha256(text.encode()).hexdigest()=='8fd09d62e49d4934210e5d363d8876055b9b4b498285114e49ee756fe15b7925'
 text=text.replace('#include <algorithm>','#include <algorithm>\n#include <cassert>')
 text=text.replace('mt19937_64 rng;','mt19937_64 rng; int classes; vector<vector<int>> tieid; vector<int> classcrib;')
 before=text[text.index('Eval evaluate('):text.index('// Exact maximum-weight assignment')]
 after=r'''Eval evaluate(const Key& k,bool retain=false){
 vector<vector<int>> push(a,vector<int>(n));
 for(int j=0;j<a;++j)for(int r=0;r<n;++r)push[j][(k.t[j][r]+1)%n]=r;
 vector<int> reset(n);for(int i=0;i<n;++i)reset[k.q[i]]=i;
 // A proposal has one letter per equality class. Assign it once, then every
 // member uses that same value, including members in later message bodies.
 vector<int> value=classcrib; vector<vector<int>> alltext; Eval e;
 for(int b=0;b<m;++b){
  vector<int> pos=reset,text;text.reserve(ct[b].size());
  for(int t=0;t<int(ct[b].size());++t){
   int r=pos[ct[b][t]],observed=lookup[r],id=tieid[b][t],forced=value[id];
   if(forced<0){
    forced=observed;
    if(forced<0){forced=0;for(int v=1;v<a;++v)if(letterlp(text,v)>letterlp(text,forced))forced=v;}
    value[id]=forced;
   }
   int x=value[id];assert(x>=0&&x<a);
   if(observed==x)++e.valid;else e.score-=12.;
   if(classcrib[id]>=0 || t>0 || b>0){
    // The original supplied-letter/physical-position objective applies to
    // members already fixed by the class. Unfixed representatives get only LM.
    if(classcrib[id]>=0 || observed!=x){
     if(r==rs[x])e.score+=20.;else{int d=abs(r-rs[x]);e.score-=.3*min(d,n-d);}
    }
   }
   if(crib[b][t]>=0&&r==rs[crib[b][t]])++e.known;
   double v=letterlp(text,x);e.lm+=v;e.score+=v;text.push_back(x);
   for(int g=0;g<n;++g)pos[g]=push[x][pos[g]];
  }
  alltext.push_back(text);
 }
 // Enabled in every evaluation, including rejected proposals and final saves.
 for(int b=0;b<m;++b)for(int t=0;t<int(ct[b].size());++t){
  assert(alltext[b][t]==value[tieid[b][t]]);
  assert(crib[b][t]<0||alltext[b][t]==crib[b][t]);
 }
 if(retain)e.text=std::move(alltext);return e;
}
'''
 text=text.replace(before,after)
 needle='lp.resize(27+27*27+27*27*27+27*27*27*27);'
 insertion='''f>>classes;assert(classes>0);tieid.resize(m);classcrib.assign(classes,-1);
 for(int b=0;b<m;++b){tieid[b].resize(ct[b].size());for(int t=0;t<int(ct[b].size());++t){int id;f>>id;assert(id>=0&&id<classes);tieid[b][t]=id;if(crib[b][t]>=0){assert(classcrib[id]<0||classcrib[id]==crib[b][t]);classcrib[id]=crib[b][t];}}}
 '''
 assert text.count(needle)==1;text=text.replace(needle,insertion+needle);(G/'search.cpp').write_text(text)
 for src,dest,extra in [(ROOT/'scripts/tq1283_search.cpp',G/'base_search',[]),(G/'search.cpp',G/'search',[]),(ROOT/'scripts/eg1279_detect.cpp',G/'detect.dylib',['-dynamiclib'])]:
  assert child(['clang++','-O3','-std=c++17',*extra,src,'-o',dest],'compile_'+dest.name,120)==0
 dump('NATIVE_PATCH',dict(base=pin(ROOT/'scripts/tq1283_search.cpp'),derived=pin(G/'search.cpp'),binary=pin(G/'search'),assertions_enabled=True,scope='Keys, names, action law, annealing schedule, LM and exact action rounding retained. All text construction is by whole class; supplied letters propagate across classes. Uncertified projections never count as decodes.'))

class Hit(ctypes.Structure):
 _fields_=[(k,ctypes.c_int)for k in ('i','j','s','t','u','v','d','n','rich','literal')]+[('f',ctypes.c_int*83)]
def detect(ct):
 lib=ctypes.CDLL(str(G/'detect.dylib'));fn=lib.discover;fn.argtypes=[ctypes.POINTER(ctypes.c_int),ctypes.POINTER(Hit),ctypes.c_int];fn.restype=ctypes.c_int
 out=(Hit*10000)();flat=(ctypes.c_int*sum(L))(*sum(ct,[]));nn=fn(flat,out,10000);assert nn>=0
 return [dict(i=h.i,s=h.s,j=h.j,t=h.u,n=h.n,rich=h.rich,literal=h.literal)for h in out[:nn]]

def prepare_dev(tag,lang,fraction,arm):
 p=read(G/'inputs'/f'p29_{lang}.json');ans=read(G/'answers'/f'p29_{lang}.json');p['crib']=[[x if t<int(fraction*len(rr))else None for t,x in enumerate(rr)]for rr in ans['plaintext']]
 ties=read(G/'ties'/f'{lang}_{arm}.json')['groups']if arm!='SHUFFLED'else shuffle_groups(read(G/'ties'/f'{lang}_TRUE.json')['groups'],p,13010000+(lang=='fi')*1000+int(fraction*100))
 p.update(ties=ties,arm=arm,fraction=fraction);prop=propagated(p);write(G/'inputs'/(tag+'.json'),p);write(G/'answers'/(tag+'.json'),ans)
 rec=dict(tag=tag,arm=arm,language=lang,fraction=fraction,input=pin(G/'inputs'/(tag+'.json')),ties_sha256=hashlib.sha256(json.dumps(ties,separators=(',',':')).encode()).hexdigest(),classes=len(ties),known=sum(x is not None for rr in p['crib']for x in rr),known_after_ties=sum(x is not None for rr in prop['crib']for x in rr),class_profile=dict(collections.Counter(map(len,ties))))
 event('INPUTS',rec);return rec

def setup():
 clock('stage0_before',solver=True);dump('START',dict(utc=START.isoformat(),free_bytes_at_start=19520000*1024,first_observation_UTC='2026-11-11T05:22:30Z',hard_seconds=14400,workers=2,head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),synthetic_only=True,owned=['scripts/ti1301*','generated/ti1301','results/tcties_1301_20261111','notes/TCTIES_20261111.md','notes/IDEAS.md','data/research-map.json'],input_allowlist='1283v2 pinned sources/metadata/dev synthetic plants; 1279 public S3 geometry and detector source; 1300 compact report/summary for ledger only; pending ledger rows. No Eye ciphertext or private fixture.'))
 dump('SOURCES',read(OLD/'SOURCES.json'));defs(ROOT/'scripts/tz1294_run.py',{'restore_check'},globals());restore_check();build()
 dev=[]
 for name in ('GRADE_p29_en_p29_fi','GRADE_p29_en_known50_p29_fi_known50','GRADE_p29_en_known75_p29_fi_known75'):
  for row in read(OLD/(name+'.json'))['rows']:
   prior=next(r for r in read(OLD/'SUMMARY.json')['rows']if r['tag']==row['tag']);assert row==prior;dev.append({k:row[k]for k in ('tag','known_letters','characters_correct','certified','selected_LM','oracle_LM')})
 dump('OLD_DEV_REPLAY',dict(status='PASS',receipt_only=True,no_reruns=True,rows=dev))
 geo=read(ROOT/'results/eyegeom_1279_20261110/EYE_GEOMETRY.json')['S3'];true=groups_for(geo['windows']);assert len(true)==651
 dropped=sorted(random.Random(13011218).sample(range(18),6));detected=groups_for([w for w in geo['windows']if w['id']not in dropped]);tie_rows=[]
 for lang in ('en','fi'):
  ans=read(G/'answers'/f'p29_{lang}.json');p=read(G/'inputs'/f'p29_{lang}.json');hits=detect(p['ciphertext']);assert violations(ans['plaintext'],true)==0 and violations(ans['plaintext'],detected)==0
  for arm,groups in [('TRUE',true),('DETECTED',detected)]:write(G/'ties'/f'{lang}_{arm}.json',dict(groups=groups,arm=arm))
  tie_rows.append(dict(language=lang,TRUE=pin(G/'ties'/f'{lang}_TRUE.json'),DETECTED=pin(G/'ties'/f'{lang}_DETECTED.json'),true_violations=0,detected_violations=0,pinned_detector_hits=hits,pinned_detector_hit_count=len(hits)))
 dump('TIES',dict(rows=tie_rows,TRUE_classes=651,DETECTED_classes=len(detected),dropped_windows=dropped,drop_seed=13011218,DETECTED_mode='Frozen 12/18-window thinning fallback, not inferred geometry. eg1279 has calibration only at83 cards; its 24-long/3-repeat signature thresholds are unvalidated at29, so actual hits are diagnostic only. Fallback is selected for lack of29-card validation, not by answer quality.',SHUFFLED='Opening-tree, supplied and edit cells fixed; uniformly permute every other physical position. Exactly preserves TRUE size profile and supplied-letter propagation count; ciphertext is unchanged so no-double constraint remains. Uses authorized crib only.'))
 trips=[]
 for j in range(3):
  p=make('roundtrip'+str(j),29,('en','fi','en')[j],130100100+j);ans=read(G/'answers'/('roundtrip'+str(j)+'.json'));p['ties']=true;assert violations(ans['plaintext'],true)==0
  stem=G/'tmp'/f'key{j}';native_input(p,str(stem)+'.in');Path(str(stem)+'.warm').write_text(' '.join(map(str,ans['key']['q']+sum(ans['key']['T'],[]))))
  assert child([G/'search',str(stem)+'.in',G/f'lm_{p["language"]}.bin',str(stem)+'.out','0','1283',str(stem)+'.warm'],'roundtrip'+str(j),20)==0
  out=parse(str(stem)+'.out');assert out['plaintext']==ans['plaintext']and certificate(p,out['key'],out['plaintext']);assert abs(out['lm']-lm_score(out['plaintext'],p['language']))<1e-7
  bad=[r[:]for r in out['plaintext']];g=next(g for g in true if len(g)>1);b,t=g[-1];bad[b][t]=(bad[b][t]+1)%27;assert violations(bad,true)>0 and not certificate(p,out['key'],bad)
  trips.append(dict(case=j,characters=1027,mismatches=0,native_roundtrip=True,broken_tie_rejected=True))
 dump('ROUNDTRIPS',dict(status='PASS',rows=trips,characters=3081))
 # Every pilot arm, the positive control and both tie sets are pinned before
 # any graded call; additional rungs use the same frozen construction/seeds.
 inputs=[prepare_dev('positive75','en',.75,'TRUE')]
 for lang,frac in [('en',.5),('fi',.25)]:
  for arm in ('TRUE','SHUFFLED'):inputs.append(prepare_dev(f'pilot_{lang}_{arm}',lang,frac,arm))
 dump('PROTOCOL',dict(frozen_utc=utc(),source=pin(Path(__file__)),native=pin(G/'search.cpp'),inputs=inputs,seed=1283,law='L1249 shared reset emit D(reader), advance, identity/3cycle/two swaps; names unknown; p29 A27',ties=pin(R/'TIES.json'),calls_seconds=1200,zero_known_seconds=1800,positive='EN75 TRUE must certify >=1007; failure stops',pilot='EN50 and FI25, TRUE and SHUFFLED; lift iff BOTH cells qualify: TRUE passes that cell OR TRUE-SHUFFLED>=150 correct on that cell; all4 outputs seal before grading',stage2='After lift: TRUE FI10 then0 and EN25 then0, stop each language first failure; DETECTED at lowest TRUE pass; shuffle-corpus null with TRUE at each lowest passing rung',stage3='Only DETECTED passes both languages: freeze inputs/source/solver/budget, 4fresh p29 per language at respective rung plus2nulls; seal all before reveal. Not an Eye run.',success='>=1007/1027 AND legal all-nine exact independent re-encryption with ties/crib; certifies every residual difference as equivalent',smoother='Pinned1283/1266; propagate supplied letters through classes then take longest fully known prefix per body; <=120s. Unchanged exact action rounding. All native text proposals and final texts satisfy full classes by assertion.',nulls='Original1283 shuffle-before-same-geometry, legal L1249; no certified readable output',prohibited='No Eye ciphertext read/hash/fit, other-clone writes, private fixture, other processes, system/power changes, posts or contacts'))
 clock('stage0_setup_checkpoint')

def solve(tag,cap):
 beg=time.monotonic();p=read(G/'inputs'/(tag+'.json'));stem=G/'outputs'/tag
 try:os.nice(10)
 except PermissionError:pass
 qos=getattr(ctypes.CDLL(None),'pthread_set_qos_class_self_np',None)
 if qos:qos(9,0)
 native_input(p,str(stem)+'.in');warm=Path(str(stem)+'.warm')
 if any(x is not None for rr in p['crib']for x in rr):
  defs(ROOT/'scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise'},globals());defs(ROOT/'scripts/nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'},globals());defs(ROOT/'scripts/tq1283_soft.py',{'prepare'},globals())
  soft=prepare(propagated(p),stem,min(120.,cap-30));assert child([G/'search','--round',soft,warm],tag+'_round',max(1,cap-(time.monotonic()-beg)-10))==0
 remaining=cap-(time.monotonic()-beg)-3;assert remaining>0
 assert child([G/'search',str(stem)+'.in',G/f'lm_{p["language"]}.bin',str(stem)+'.native',str(remaining),'1283',warm],tag+'_native',remaining+1)==0
 out=parse(str(stem)+'.native');assert legal(out['key'],29)and violations(out['plaintext'],p['ties'])==0
 out.update(certificate=certificate(p,out['key'],out['plaintext']),seconds=time.monotonic()-beg,tie_violations=0);out['status']='CERTIFIED'if out['certificate']else'CAPPED';write(G/'outputs'/(tag+'.json'),out)

def batch(tags,cap=1200,grade_now=True):
 assert len(tags)<=2;cs=[]
 for tag in tags:
  assert 14400-clock('batch_'+tag,solver=True)>cap+180;fd=(G/'outputs'/(tag+'.log')).open('w');beg=time.monotonic();c=subprocess.Popen([PY,'-B',__file__,'solve',tag,str(cap)],stdout=fd,stderr=subprocess.STDOUT);event('CONTROLLERS',dict(event='launch',tag=tag,pid=c.pid,cap=cap));cs.append((tag,c,fd,beg))
 try:
  for tag,c,fd,beg in cs:
   rc=c.wait(timeout=max(1,cap+15-(time.monotonic()-beg)));fd.close();event('CONTROLLERS',dict(event='reap',tag=tag,pid=c.pid,returncode=rc,reaped=True));assert rc==0,(tag,rc,(G/'outputs'/(tag+'.log')).read_text()[-2000:])
 finally:
  for tag,c,fd,beg in cs:
   if c.poll()is None:c.terminate();c.wait(timeout=10)
   fd.close()
 dump('SEAL_'+'_'.join(tags),dict(utc=utc(),outputs=[pin(G/'outputs'/(tag+'.json'))for tag in tags]))
 return grade(tags)if grade_now else []

def grade(tags):
 rows=[]
 for tag in tags:
  p=read(G/'inputs'/(tag+'.json'));ans=read(G/'answers'/(tag+'.json'));out=read(G/'outputs'/(tag+'.json'));pt=out['plaintext'];correct=sum(x==y for rr,tt in zip(ans['plaintext'],pt)for x,y in zip(rr,tt));cert=certificate(p,out['key'],pt);assert cert==out['certificate'];lm=lm_score(pt,p['language']);assert abs(lm-out['lm'])<1e-7
  rows.append(dict(tag=tag,language=p['language'],arm=p['arm'],fraction=p['fraction'],known=sum(x is not None for rr in p['crib']for x in rr),known_after_ties=sum(x is not None for rr in propagated(p)['crib']for x in rr),correct=correct,certificate=cert,residual_equivalence_certified=cert,success=correct>=1007 and cert,true_LM=lm_score(ans['plaintext'],p['language']),selected_LM=lm,seconds=out['seconds'],reader_hits=out['reader_hits'],crib_hits=out['crib_hits'],proposals=out['proposals'],tie_violations=violations(pt,p['ties']),names_correct=sum(x==y for x,y in zip(ans['key']['q'],out['key']['q']))))
 dump('GRADE_'+'_'.join(tags),dict(rows=rows));return rows

def positive():
 clock('stage0_positive_before');rows=batch(['positive75']);passed=rows[0]['success'];dump('STAGE0',dict(status='PASS'if passed else'FAIL',positive=rows[0],roundtrips=3,characters=3081,old_dev_replay=True));clock('stage0_checkpoint',passed=passed);print(json.dumps(rows),flush=True)
def pilot():
 assert read(R/'STAGE0.json')['status']=='PASS';clock('stage1_before');tags=[]
 for lang in ('en','fi'):
  pair=[f'pilot_{lang}_{arm}'for arm in ('TRUE','SHUFFLED')];batch(pair,grade_now=False);tags+=pair
 # Both cells and both arms are sealed before any pilot answer is opened.
 dump('PILOT_SEAL',dict(utc=utc(),outputs=[pin(G/'outputs'/(tag+'.json'))for tag in tags]));rows=grade(tags)
 gaps={lang:next(r['correct']for r in rows if r['language']==lang and r['arm']=='TRUE')-next(r['correct']for r in rows if r['language']==lang and r['arm']=='SHUFFLED')for lang in ('en','fi')}
 lift=all(any(r['success']for r in rows if r['arm']=='TRUE'and r['language']==lang)or gaps[lang]>=150 for lang in ('en','fi'));dump('STAGE1',dict(rows=rows,gaps=gaps,lift=lift,stage2_authorized=lift));clock('stage1_checkpoint',lift=lift);print(json.dumps(dict(rows=rows,gaps=gaps,lift=lift)),flush=True)

if __name__=='__main__':
 if sys.argv[1]=='setup':setup()
 elif sys.argv[1]=='solve':solve(sys.argv[2],float(sys.argv[3]))
 elif sys.argv[1]=='positive':positive()
 elif sys.argv[1]=='pilot':pilot()
