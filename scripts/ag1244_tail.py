"""Fresh development-only ciphertext-rung diagnostics after the frozen gate."""
from ag1244_gate import *
import ag1244_runtime as runtime

def single_plant(seed,lang,book_index,opening):
 # Read-only source reference: ot1240_model.py at13d2f33ef. This uses its
 # corrected candidate-wise prefix products when the shared anchor class also
 # occurs before an anchor. The full-law plant generator remains frozen.
 rng=random.Random(str(seed)+':source');raw=[];prov=[];books=corpus(lang)[book_index:book_index+1]
 for n in L:
  bid,s=rng.choice(books);off=rng.randrange(len(s)-n);raw.append([ABC.index(c)for c in s[off:off+n]]);prov.append(dict(book=bid,offset=off))
 for b in range(9):raw[b][:12]=[ABC.index(c)for c in opening[b]]
 ds=DSU()
 for cl in classes():
  for c in cl[1:]:ds.join(cl[0],c)
 ds.join((5,54),(7,58))
 for b in(0,1):
  for t in(24,32):ds.join((b,t),(b,t+3));ds.join((b,t+1),(b,t+2))
 owner={(b,t):ds.find((b,t))for b,n in enumerate(L)for t in range(n)};rr=random.Random(str(seed)+':classes');vals={x:raw[x[0]][x[1]]for x in sorted(set(owner.values()))}
 fixed={}
 for b in range(9):
  for t,ch in enumerate(opening[b]):fixed[owner[b,t]]=ABC.index(ch)
 vals.update(fixed)
 neq=[(owner[a,f],owner[b,f])for(a,b),f in geometry().items()]+[(owner[0,t],owner[1,t])for t,e in enumerate(MASK)if not e];adj=collections.defaultdict(set)
 for a,b in neq:adj[a].add(b);adj[b].add(a)
 for x in sorted(adj):
  if x not in fixed and any(vals[x]==vals[y]for y in adj[x]):vals[x]=rr.choice([v for v in range(27)if all(v!=vals[y]for y in adj[x])])
 anchor=owner[5,54];aa=actions();opts=[]
 for v in range(27):
  if any(vals[y]==v for y in adj[anchor]):continue
  vz=dict(vals);vz[anchor]=v;zz=[[vz[owner[b,t]]for t in range(n)]for b,n in enumerate(L)];ps=[]
  for b,end in((5,54),(7,58)):
   h=list(range(83))
   for q in zz[b][:end]:h=[h[aa[q][1][x]]for x in range(83)]
   ps.append(h)
  if ps[0]!=ps[1]and ps[0][v]==ps[1][v]:opts.append((v,zz))
 if not opts:return None
 v,z=rr.choice(opts);sig=random.Random(str(seed)+':naming').sample(range(83),83);p=render(z)
 assert legal(z,bridge='single')and not legal(z,bridge='full');assert replay(sig,p)==encode(sig,z)
 assert [''.join(ABC[v]for v in row[:12])for row in z]==opening
 return dict(seed=seed,language=lang,source=prov,latent=z,plaintext=p,sigma=sig,bridge='single_card',iid=False)

def parse_single(out,ct):
 # Parse without invoking the full-product legality check in frozen parse().
 ss=out.read_text().split();r=dict(status=ss[0],nodes=int(ss[1]),leaves=int(ss[2]),native_seconds=float(ss[3]),max_depth=int(ss[4]),restarts=int(ss[5]),transport_checks=int(ss[6]),hall_checks=int(ss[7]),beam_pruned=int(ss[8]),domain_cuts=int(ss[9]),output=pin(out))
 mp=Path(str(out)+'.meta');pp=Path(str(out)+'.partial')
 if mp.exists():
  rss,size=map(int,mp.read_text().split());r.update(peak_RSS_bytes=rss,state_bytes=size)
 if pp.exists():
  x=list(map(int,pp.read_text().split()));grid,nvar=schema();assert len(x)==9+nvar;r.update(partial_positions=x[:9],partial_latent=[[x[9+c]if x[9+c]!=255 else-1 for c in row]for row in grid],partial=pin(pp))
 if r['status']=='SAT':
  sig=list(map(int,ss[10:93]));vals=list(map(int,ss[93:]));grid,nvar=schema();assert len(vals)==nvar;z=[[vals[c]for c in row]for row in grid];p=render(z)
  assert sorted(sig)==list(range(83))and legal(z,bridge='single')and replay(sig,p)==ct
  r.update(sigma=sig,latent=z,plaintext=p,exact_reencryption=True,source_legal=True)
 return r

def single_batch(entries,cap,binary="single_solver"):
 # Keep the frozen worker watchdog, disk checks, budget and export format.
 # Only switch this module's worker binary and legality parser.
 import ag1244_runtime as rt
 oldparse=rt.parse;oldpopen=rt.subprocess.Popen
 def launch(cmd,*args,**kwargs):
  if cmd[0]==str(G/'fast_solver'):cmd=[str(G/binary),*cmd[1:]]
  return oldpopen(cmd,*args,**kwargs)
 try:
  rt.parse=lambda out,ct,*a:parse_single(out,ct);rt.subprocess.Popen=launch
  return rt.batch(entries,cap)
 finally:rt.parse=oldparse;rt.subprocess.Popen=oldpopen

def build_single():
 clock('tail_single_build');disk('tail_single_build');src=ROOT/'scripts/ag1244_solver.cpp';s=src.read_text()
 block="   if(s.captured>>bi[0]&1){if(!capture(s,bi[1],s.snap[bi[0]]))return false;}\n   if(s.captured>>bi[1]&1){if(!capture(s,bi[0],s.snap[bi[1]]))return false;}"
 assert s.count(block)==1;s=s.replace(block,'   // Single-card source prior: no equality of full prefix decks is imposed.')
 dst=ROOT/'scripts/ag1244_single_solver.cpp';dst.write_text(s);subprocess.run(['clang++','-O3','-std=c++17',str(dst),'-o',str(G/'single_solver')],check=True,env=os.environ.copy(),stderr=(G/'tmp/single_compile.log').open('w'));subprocess.run([str(G/'single_solver'),'selftest'],check=True)

def build_boundary():
 clock('tail_boundary_build');disk('tail_boundary_build');s=(ROOT/'scripts/ag1244_single_solver.cpp').read_text();old='Factor f;f.n=n;';assert s.count(old)==1
 s=s.replace(old,old+'if(t-n+1<12&&t>=12)continue;',1);dst=ROOT/'scripts/ag1244_boundary_solver.cpp';dst.write_text(s)
 subprocess.run(['clang++','-O3','-std=c++17',str(dst),'-o',str(G/'boundary_solver')],check=True,env=os.environ.copy(),stderr=(G/'tmp/boundary_compile.log').open('w'));subprocess.run([str(G/'boundary_solver'),'selftest'],check=True)
 checks=[]
 for c in read(G/'tail2_cases.json'):
  a=read(ROOT/c['answer']['path']);ct=read(ROOT/c['input']['path'])['ct'];e=dict(label=c['label']+'_boundary_known',ct=ct,sigma=a['sigma'],prefix=a['latent'],language=c['language']);r=single_batch([e],30,'boundary_solver')[0];assert r['status']=='SAT'and r['latent']==a['latent'];bad=[row.copy()for row in ct];bad[7][58]=(bad[5][54]+1)%83;q=single_batch([dict(e,label=c['label']+'_boundary_fault',ct=bad)],30,'boundary_solver')[0];assert q['status']=='UNSAT';checks.append(dict(case=c['label'],positive=r['output'],negative=q['output'],status='PASS'))
 dump('BOUNDARY_CONTROLS1244',dict(utc=utc(),rows=checks,scope='Already sealed and graded round2packets; supplied full key/plaintext engineering replay only, no unknown-search rerun or recovery credit.'))

def tail_grade(c,single):
 if not single:return grade(c)
 r=read(ROOT/c['output']['path']);a=read(ROOT/c['answer']['path']);g=dict(case=c['label'],language=c['language'],kind='plant',status=r['status'],native_seconds=r['native_seconds'],max_depth=r['max_depth'],nodes=r['nodes'],beam_pruned=r['beam_pruned'],correct=0,owner_success=False,strict_Klein=False,readable=False)
 if 'partial_latent'in r:
  known=[(b,t,v)for b,row in enumerate(r['partial_latent'])for t,v in enumerate(row)if v>=0];wrong=[(b,t)for b,t,v in known if v!=a['latent'][b][t]];g.update(partial_assigned=len(known),partial_latent_correct=sum(v==a['latent'][b][t]for b,t,v in known),partial_first_wrong=wrong[0]if wrong else None)
 if r['status']=='SAT':
  ct=read(ROOT/c['input']['path'])['ct'];assert legal(r['latent'],bridge='single')and replay(r['sigma'],r['plaintext'])==ct
  correct=sum(x==y for p,q in zip(a['plaintext'],r['plaintext'])for x,y in zip(p,q));g.update(correct=correct,exact=correct==1027,owner_success=correct>=1007 and r['native_seconds']<=c['budget'],differences_certified=True,readable=runtime.features(r['plaintext'])['accepted_v3'])
  for perm in itertools.permutations((23,24,25)):
   m=list(range(27))
   for x,y in zip((23,24,25),perm):m[x]=y
   if all(m[x]==y for p,q in zip(a['latent'],r['latent'])for x,y in zip(p,q)):g['strict_Klein']=g['owner_success'];break
 return g

def main():
 clock('stage4_tail_start');assert(R/'GATE1244.json').exists();metadata=(R/'A27V3_1244.json').read_bytes();readability_prepare();(R/'A27V3_1244.json').write_bytes(metadata);cutoff=END-dt.timedelta(minutes=25)
 # R alone first, then one source-prior change to the1240single-card bridge.
 # Fresh rounds retain the variant; no gate packet or submitted job is changed.
 roundno=0;summary=[]
 while (cutoff-dt.datetime.now(dt.timezone.utc)).total_seconds()>240:
  roundno+=1;single=roundno>=2
  remaining=(cutoff-dt.datetime.now(dt.timezone.utc)).total_seconds();cap=min(2460,int((remaining-120)//60)*60)
  if cap<120:break
  if single and not(G/'single_solver').exists():build_single()
  boundary=roundno>=3
  if boundary and not(G/'boundary_solver').exists():build_boundary()
  binary='boundary_solver'if boundary else'single_solver'if single else'fast_solver'
  source='ag1244_boundary_solver.cpp'if boundary else'ag1244_single_solver.cpp'if single else'ag1244_solver.cpp'
  specs=[]
  for j,lang in enumerate(('FI','EN')):
   bi=(roundno-1)%2;b=[b for b in read(R/'SOURCES1244.json')['books']if b['role']=='development'and b['language']==lang][bi]
   specs.append(dict(label=f'tail{roundno}{lang}',language=lang,book=b['book'],book_index=bi,seed=1244002000000+roundno*10+j))
  f=dict(utc=utc(),round=roundno,single_card=single,change='R alone: exact frozen gate variant and full source prior; no crib.'if roundno==1 else('One change: replace full prefix-product equality with1240singlematchingcard source prior, both generator and decoder; retain fixed actions, S3ties, language tables, beam and amortizedmatching.'if roundno==2 else('One change: exclude language factors crossing the spliced12character opening boundary; source law, matching and budget-to-width rule unchanged; this round cap is frozen below.'if roundno==3 else'No additional change; fresh draws replicate the same boundary-factor variant.')),rung='R',budget=cap,workers=2,specs=specs,engineering_control_seeds='Single-card round2 uses separate seeds search_seed+100000 for supplied-key witnesses and anchor faults; no retry. Unknown search answers are not opened for controls.',one_draw_rule='One deterministic paragraph-tree choice per book; no retry. A source draw with no legal singlecard anchor is explicitly UNPLANTABLE and is never replaced.',solver=pin(G/binary),source=pin(ROOT/'scripts'/source),code=pin(ROOT/'scripts/ag1244_tail.py'),reference=[pin(G/'pins'/p)for p in('ot1240_model_13d2f33ef.py','ot1240_tail_13d2f33ef.py','ot1240_solver_single0_13d2f33ef.cpp')],gate_credit=0)
  dump(f'TAIL_FREEZE_{roundno}_1244',f);checkpoint(f'stage4 freeze fresh R round{roundno} before plants')
  cases=[];unplantable=[]
  for spec in specs:
   if not single:c=make_case(spec,'development')
   else:
    book=next(b for b in read(R/'SOURCES1244.json')['books']if b['book']==spec['book']);pool,n=paragraph_trees(book);op=random.Random(str(spec['seed'])+':opening').choice(pool);a=single_plant(spec['seed'],spec['language'],spec['book_index'],op['letters'])
    if a is None:unplantable.append(dict(case=spec['label'],seed=spec['seed'],status='UNPLANTABLE_NO_SINGLE_CARD_ANCHOR'));continue
    a['opening_provenance']=op;ap=G/'evaluator'/(spec['label']+'.json');ip=G/'inputs'/(spec['label']+'.json');write(ap,a);write(ip,dict(ct=encode(a['sigma'],a['latent']),language=spec['language'],OT12=[row[:12]for row in a['latent']]))
    c=dict(spec,kind='plant',answer=pin(ap),input=pin(ip),bound_card_names=binding(op['letters']))
   cases.append(c)
  write(G/f'tail{roundno}_cases.json',cases)
  if single and roundno==2 and cases:
   # Separate-seed supplied-key engineering witnesses; unknown search answers stay sealed.
   checks=[]
   for c in cases:
    book=next(b for b in read(R/'SOURCES1244.json')['books']if b['book']==c['book']);pool,n=paragraph_trees(book);control_seed=c['seed']+100000;op=random.Random(str(control_seed)+':opening').choice(pool);a=single_plant(control_seed,c['language'],c['book_index'],op['letters'])
    if a is None:checks.append(dict(case=c['label'],control_seed=control_seed,status='UNPLANTABLE_CONTROL_NO_RETRY'));continue
    ct=encode(a['sigma'],a['latent']);e=dict(label=c['label']+'_known',ct=ct,sigma=a['sigma'],prefix=a['latent'],language=c['language']);r=single_batch([e],30)[0];assert r['status']=='SAT'and r['latent']==a['latent'];bad=[row.copy()for row in ct];bad[7][58]=(bad[5][54]+1)%83;q=single_batch([dict(e,label=c['label']+'_fault',ct=bad)],30)[0];assert q['status']=='UNSAT';checks.append(dict(case=c['label'],known_key='SAT_EXACT',anchor_fault='UNSAT',positive=r['output'],negative=q['output']))
   dump('SINGLE_CONTROLS1244',dict(utc=utc(),rows=checks,gate_credit=0));checkpoint('stage4 single-card full witness and anchor fault controls')
  entries=[dict(ct=read(ROOT/c['input']['path'])['ct'],language=c['language'],label=c['label']+'_R')for c in cases]
  rr=(single_batch(entries,cap,binary)if single else batch(entries,cap))if entries else[];outputs=[]
  for c,r in zip(cases,rr):
   p=G/'outputs'/(c['label']+'.json');write(p,r);outputs.append(dict(c,rung='R',budget=cap,output=pin(p)))
  dump(f'TAIL_SEAL_{roundno}_1244',dict(utc=utc(),outputs=outputs,unplantable=unplantable,answer_reveal_after_push=True));checkpoint(f'stage4 seal fresh R round{roundno} before grade');rows=[tail_grade(c,single)for c in outputs]
  dump(f'TAIL_ROUND_{roundno}_1244',dict(utc=utc(),rows=rows,unplantable=unplantable,gate_credit=0,elapsed=clock(f'tail_round{roundno}_complete')));summary.append(dict(round=roundno,single_card=single,cap=cap,rows=rows,unplantable=unplantable));checkpoint(f'stage4 grade diagnostic R round{roundno}');print('TAIL_ROUND',roundno,[(r['case'],r['correct'],r['max_depth'],r['status'])for r in rows],flush=True)
  if not entries:break
 dump('TAIL1244',dict(utc=utc(),rounds=summary,elapsed=clock('stage4_complete')));checkpoint('stage4 tail complete')
if __name__=='__main__':globals()[sys.argv[1]]()
