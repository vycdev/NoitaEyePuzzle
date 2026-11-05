"""Frozen counts-first leader-framing census; no puzzle naming or text search."""
from lf1046_io import *
from scipy.stats import binomtest

def freeze():
 clock('stage3_freeze_before');pilot=read(R/'PILOT1046.json');powered=pilot['powered'];assert powered
 menus_meta=[m for m in read(R/'FRAMINGS1046.json')['menus']]
 write(R/'CENSUS_PROTOCOL1046.json',dict(status='FROZEN_BEFORE_EYE_PAYLOAD',utc=dt.datetime.now(dt.timezone.utc).isoformat(),frames=powered,arms=[27,30],primary_arm=27,secondary_arm=30,
  order='A27all4nulls for every entry and every powered framing; seal compact counts and push; only then A27Eye counts. If noStage4admission and time remains, A30same nulls-first protocol. No Eye text outputs, q, naming fit or readability selection.',
  menus=menus_meta,framing=pin(R/'FRAMINGS1046.json'),controls=pin(R/'CONTROLS1046.json'),pilot=pin(R/'PILOT1046.json'),
  eye_packet_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',
  eye_input_candidates=['results/marathon79_1044_20261105/generated/EYE_INPUT1044.json','results/finnish_natural_1004_20261104/generated/EYE_INPUT.json'],
  null_seed='1046900000+4*j+i, i=0..3, j=stable transported unique entry index. Same seed law in each framing and alphabet; common nulls are paired/calibration, not independent new observations.',
  null_law='Frozen1030/959/947kernel; suffix ct[h:] with lengthsL-h and fixed opening lengthsSHAPE-h, independent959certificate and detector crosscheck, then unchanged common leader prepended. No redraw. Each null uses its entryindexseed even when samefixedopeningwouldotherwisepermit reuse.',
  root_domains=read(R/'FRAMINGS1046.json')['root_domains'],cap_seconds_per_entry=30,batch_size=128,absolute_census_cutoff_minutes=165,
  primary_test='One-sided exact paired conditional binomial: E=Eye-only entries,N=i0null-only entries,p=P(Binomial(E+N,.5)>=E),p=1for0discordances. Any unresolved entry makes that framing UNRESOLVED.',
  signal='p<0.01/(2*number_powered_framings); reserve multiplicity for both predeclared alphabets even if arm2is unrun. Eye survivors also required forStage4.',
  primary_family_tests=2*len(powered),signal_threshold=.01/(2*len(powered)),
  other_nulls='i1..3descriptive repeats, no threshold tuning or p-value selection.',
  recheck='For each alphabet/framing50random deadEye and50random deadi0null entries whereavailable, plus every surviving entry of everykind, full exact reduced rootsets checked with independent physical forward-position implementation lf1046_checker.cpp. Seeds1046920000+A*100+frame_index.',
  anatomy='Also census original offset0cribs for each menu entry, nulls first, under identical canonical propagation, solely to describe paired framed-position first contradictions. No additional signal test. Compare to transported roots as prescribed inFRAMINGS1046. Label mixed distributionsMIXED; no forced binary claim.',
  preexisting_all_nine_facts='959lengths/83labels/no doubles/36forks and blocks;1013/1019frozen opening menus; prior legality deaths inbody0positions2..20; sharedfirst2framedsymbols. All nine have been exposed; this is calibration, not heldoutmessage9.',
  unexamined_prediction='Does any transported frozen opening retain a compatibleA4root after a common1or2symbol leader, with more survivingentries than matchednulli0at the reserved familythreshold?',
  stage4='OnlySIGNALplusEye survivors admits a separately frozen fresh4English P1owner gate with8negatives;>=98percent and explicit ciphertext-equivalence certificates, exact physical replay ofallbodies;3/4passes and no readable/nullcriterionfailure. No newreadabilityjudgeis adopted. Gate protocol, budget and evaluator must be frozen before any gateplants. Gatepass alone admits one survivor-onlyEye decode. OtherwiseNOT_ADMITTED.',
  implementations=[pin(ROOT/'scripts'/s)for s in ['lf1046_roots.cpp','lf1046_checker.cpp','lf1046_io.py','lf1046_census.py','lf1046_null_detect.cpp','hy1019_engine.cpp','hy1019_actions.py','cr1033_physical.py','cl1030_null_kernel.cpp','efrt959_nulls.py']],
  binaries=[pin(G/s)for s in ['roots','checker','null947.dylib']],tables=[pin(tablepath(83,a))for a in [27,30]]))
 checkpoint('stage3 freeze both opening arms before Eye payload access')

def validate():
 f=read(R/'CENSUS_PROTOCOL1046.json');assert f['status']=='FROZEN_BEFORE_EYE_PAYLOAD'
 for p in f['implementations']+f['binaries']+f['tables']:assert sha(p['path'])==p['sha256'],p['path']
 return f

def parent_payload(f):
 # Only Stage3calls this. No raw game file, droppedc0, or historical answer.
 local=G/'EYE_INPUT1046.json'
 if local.exists():assert sha(local)==f['eye_packet_sha256'];return read(local)['ciphertext']
 candidates=[]
 for root in [ROOT,ROOT.with_name('NoitaEyePuzzle-lane3')]:
  for rel in f['eye_input_candidates']:candidates.append(root/rel)
 pp=next(p for p in candidates if p.exists());raw=pp.read_bytes();assert hashlib.sha256(raw).hexdigest()==f['eye_packet_sha256'];local.write_bytes(raw)
 write(R/'EYE_ACCESS1046.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),input=pin(pp),saved_input=pin(local),protocol=pin(R/'CENSUS_PROTOCOL1046.json'),purpose='Frozen counts-only null construction and legality census; no language/naming fitting'))
 parent=json.loads(raw)['ciphertext'];assert list(map(len,parent))==L
 return parent

def baseline_packet(parent,e,a):
 p=packet(parent,cribs(e,a),'DETACH_1',a);p['h']=0;return p

def batches(tag,packets):
 outputs=[];calls=[]
 for j in range(0,len(packets),128):
  clock('stage3_batch_before',tag=tag,batch=j//128,packets=min(128,len(packets)-j))
  assert(dt.datetime.now(dt.timezone.utc)-START).total_seconds()<9900,'Stage3time limit'
  o,c=batch(tag+f'_{j//128:03}',packets[j:j+128]);outputs+=o;calls.append(c)
 return outputs,calls

def nulls(a):
 clock('stage3_nulls_before',A=a);f=validate();parent=parent_payload(f);summaries=[]
 # Original menu is used only for paired descriptive offset0anatomy.
 original,_=menus(a,0);original=[dict(prefixes=e['prefixes'],original_indices=e['original_indices'])for e in original]
 baseline_done=False
 for h in [1,2]:
  frames=[fr for fr in f['frames']if parameters(fr)[0]==h]
  if not frames:continue
  entries,meta=menus(a,h);assert len(original)==len(entries),'Offset0pairingmustuseoriginalindices'
  ctx=null_context(h);suffix=[c[h:]for c in parent];hits=ctx['independent_blocks'](suffix)
  lib=ctx['library']();hs=(ctx['Hit']*4096)();nh=lib.discover881(ctx['arr'](sum(suffix,[])),hs,4096);assert 0<=nh<4096
  native=[{k:getattr(hs[i],k)for k in ['i','j','s','t','u','v','d','n','rich','literal']}for i in range(nh)];assert native==hits
  nullpath=G/f'nulls_A{a}_h{h}.jsonl';assert not nullpath.exists();packets={fr:[]for fr in frames};base=[];certrows=[]
  with nullpath.open('w')as file:
   for j,e in enumerate(entries):
    for i in range(4):
     child,cert=make_null(parent,h,1046900000+4*j+i,hits)
     file.write(canon(dict(entry=j,replicate=i,ciphertext=child))+'\n')
     certrows.append(dict(entry=j,replicate=i,seed=cert['seed'],changed=cert['changed_positions'],certified=cert['label']=='NULL_CERTIFIED',certificate_sha256=digest(cert)))
     for fr in frames:packets[fr].append(packet(child,cribs(e,a),fr,a))
     if i==0:base.append(baseline_packet(child,original[e['original_indices'][0]],a))
    if j%300==0:clock('stage3_null_build_progress',A=a,h=h,entries=j)
  # Save every exact certificate under ignoredstorage, compact committed seal.
  cp=G/f'null_certificates_A{a}_h{h}.json';write(cp,certrows)
  for fr in frames:
   out,calls=batches(f'census_A{a}_{fr}_null',packets[fr])
   path=R/f'COUNTS_A{a}_{fr}_NULL1046.jsonl';path.write_text(''.join(canon([j//4,j%4,o['survivor_ids']])+'\n'for j,o in enumerate(out)))
   write(G/f'census_A{a}_{fr}_null_full.json',out)
   summaries.append(dict(frame=fr,entries=len(out),survivors=sum(bool(o['survivor_ids'])for o in out),root_survivors=sum(len(o['survivor_ids'])for o in out),counts=pin(path),calls=calls))
  # Baseline differs by null suffix law for eachh. Keep both pairings.
  bout,bcalls=batches(f'baseline_A{a}_h{h}_null0',base);write(G/f'baseline_A{a}_h{h}_null0.json',bout)
  write(R/f'NULL_CERTIFICATE_A{a}_h{h}1046.json',dict(status='PASS',nulls=len(certrows),certified=sum(c['certified']for c in certrows),minimum_changes=min(c['changed']for c in certrows),certificates=pin(cp),null_packets=pin(nullpath),native_and_independent_detector_equal=True,detected_blocks=len(hits),baseline_calls=bcalls))
 write(R/f'NULL_SEAL_A{a}1046.json',dict(status='SEALED_BEFORE_EYE_COUNTS',utc=dt.datetime.now(dt.timezone.utc).isoformat(),A=a,frames=summaries,protocol=pin(R/'CENSUS_PROTOCOL1046.json')))
 clock('stage3_all_nulls_complete',A=a,survivors=[dict(frame=s['frame'],count=s['survivors'])for s in summaries])
 checkpoint(f'stage3 A{a} all four matched null counts sealed before Eye counts')

def eyes(a):
 clock('stage3_eye_before',A=a);f=validate();seal=R/f'NULL_SEAL_A{a}1046.json';assert read(seal)['status']=='SEALED_BEFORE_EYE_COUNTS'
 # Require the null seal to be committed and already present at origin/main.
 subprocess.run(['git','merge-base','--is-ancestor','HEAD','origin/main'],check=True)
 parent=parent_payload(f);original,_=menus(a,0)
 baseline,bcall=batches(f'baseline_A{a}_eye',[baseline_packet(parent,e,a)for e in original]);write(G/f'baseline_A{a}_eye.json',baseline)
 summaries=[];checks=[];anatomies=[]
 for fi,fr in enumerate(f['frames']):
  clock('stage3_eye_frame_before',A=a,frame=fr);h,_=parameters(fr);entries,meta=menus(a,h);packets=[packet(parent,cribs(e,a),fr,a)for e in entries]
  out,calls=batches(f'census_A{a}_{fr}_eye',packets);write(G/f'census_A{a}_{fr}_eye_full.json',out)
  path=R/f'COUNTS_A{a}_{fr}_EYE1046.jsonl';path.write_text(''.join(canon([j,o['survivor_ids']])+'\n'for j,o in enumerate(out)))
  nout=read(G/f'census_A{a}_{fr}_null_full.json');n0=nout[::4];E=sum(bool(e['survivor_ids'])and not n['survivor_ids']for e,n in zip(out,n0));N=sum(bool(n['survivor_ids'])and not e['survivor_ids']for e,n in zip(out,n0));p=float(binomtest(E,E+N,.5,alternative='greater').pvalue)if E+N else 1.
  es=sum(bool(e['survivor_ids'])for e in out);ns=[sum(bool(nout[4*j+i]['survivor_ids'])for j in range(len(entries)))for i in range(4)]
  row=dict(A=a,frame=fr,status='COMPLETE',entries=len(entries),Eye=es,nulls=ns,Eye_roots=sum(len(o['survivor_ids'])for o in out),null_roots=[sum(len(nout[4*j+i]['survivor_ids'])for j in range(len(entries)))for i in range(4)],eye_only=E,null_only=N,p=p,threshold=f['signal_threshold'],SIGNAL=p<f['signal_threshold'],unresolved=0,counts=pin(path),calls=calls)
  # Independent physical full rootset comparisons; allsurvivors ofallnulls.
  rng=random.Random(1046920000+a*100+fi);selected=[]
  for kind,rows in [('eye',out),('null',n0)]:
   dead=[j for j,o in enumerate(rows)if not o['survivor_ids']]
   selected +=[(kind,j,0)for j in rng.sample(dead,min(50,len(dead)))]
  selected +=[('eye',j,0)for j,o in enumerate(out)if o['survivor_ids']]
  selected +=[('null',j//4,j%4)for j,o in enumerate(nout)if o['survivor_ids']]
  need={(j,i)for kind,j,i in selected if kind=='null'};nct={}
  for line in (G/f'nulls_A{a}_h{h}.jsonl').read_text().splitlines():
   z=json.loads(line);key=z['entry'],z['replicate']
   if key in need:nct[key]=z['ciphertext']
  ps=[packet(parent if kind=='eye'else nct[j,i],cribs(entries[j],a),fr,a,cap=60)for kind,j,i in selected]
  ref,rcall=batch(f'recheck_A{a}_{fr}',ps,checker=True)
  for (kind,j,i),r in zip(selected,ref):assert r['survivor_ids']==(out[j]if kind=='eye'else nout[4*j+i])['survivor_ids'],('INDEPENDENT_DISAGREEMENT',a,fr,kind,j,i)
  checks.append(dict(A=a,frame=fr,status='PASS',dead_eye=sum(k=='eye'and not out[j]['survivor_ids']for k,j,i in selected),dead_null0=sum(k=='null'and i==0 and not nout[4*j+i]['survivor_ids']for k,j,i in selected),all_survivors=sum(bool((out[j]if k=='eye'else nout[4*j+i])['survivor_ids'])for k,j,i in selected),comparisons=len(ref),call=rcall))
  nbase=read(G/f'baseline_A{a}_h{h}_null0.json')
  for kind,rows,base in [('Eye',out,baseline),('null0',n0,nbase)]:
   fixed=moved=comparable=0;shifts=collections.Counter();hist=collections.Counter();bhist=collections.Counter();bodyhist=collections.Counter();paired=[]
   for j,o in enumerate(rows):
    b=base[entries[j]['original_indices'][0]]
    for cur,old in zip(o['base_deaths'],b['base_deaths']):
     if cur<0 or old<0:continue
     cb,ct=divmod(cur,200);ob,ot=divmod(old,200);hist[ct]+=1;bhist[ot]+=1;bodyhist[cb]+=1
     if cb==ob:comparable+=1;fixed+=ct==ot;moved+=ct-ot==h;shifts[ct-ot]+=1
   verdict='DEATHS_FIXED'if comparable and 2*fixed>=comparable else'DEATHS_MOVE'if comparable and 2*moved>=comparable else'MIXED'
   anatomies.append(dict(A=a,frame=fr,kind=kind,verdict=verdict,coordinates='zero-based framed; suffix-first P1order',comparable_same_body_roots=comparable,same_framed_position=fixed,shift_by_h=moved,fixed_fraction=fixed/max(1,comparable),shift_h_fraction=moved/max(1,comparable),position_histogram=dict(sorted(hist.items())),offset0_position_histogram=dict(sorted(bhist.items())),shift_histogram=dict(sorted(shifts.items())),body_histogram=dict(sorted(bodyhist.items())),root_death_scope='canonical suffix deaths; all leading choices share these contradictions. Any extra leader-binding deaths are in full-output death_histogram and excluded from paired base-root anatomy.'))
  summaries.append(row);write(R/f'CENSUS_A{a}1046.json',dict(status='IN_PROGRESS',frames=summaries));clock('stage3_eye_frame_complete',A=a,frame=fr,Eye=es,nulls=ns,p=p,SIGNAL=row['SIGNAL'])
 write(R/f'CENSUS_A{a}1046.json',dict(status='COMPLETE',frames=summaries,offset0_call=bcall,language_calls=0,naming_branches=0,key_outputs=0))
 write(R/f'RECHECK_A{a}1046.json',dict(status='PASS',frames=checks));write(R/f'ANATOMY_A{a}1046.json',dict(status='COMPLETE',rows=anatomies))
 clock('stage3_arm_complete',A=a,signals=sum(r['SIGNAL']for r in summaries),survivors=sum(r['Eye']for r in summaries))
 checkpoint(f'stage3 A{a} Eye legality census and independent rechecks')
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='freeze':freeze()
 elif cmd=='nulls':nulls(int(sys.argv[2]))
 elif cmd=='eyes':eyes(int(sys.argv[2]))
