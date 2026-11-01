print('793_PILOT_ENTRY',flush=True); import faulthandler; faulthandler.enable()
from base793 import *
from observer793 import observe,violations,ancestry,classify_run

def direct(pt,s):
 # Independent exhaustive start-pair oracle, not the historical code.
 hits=[]
 for i,j in itertools.combinations(range(len(pt)),2):
  for a in range(len(pt[i])):
   for b in range(len(pt[j])):
    if a==b or (a and b and pt[i][a-1]==pt[j][b-1]):continue
    n=0
    while a+n<len(pt[i]) and b+n<len(pt[j]) and pt[i][a+n]==pt[j][b+n]:n+=1
    if n>=24+s:hits.append([i,j,b-a,a+s,a+n])
 return sorted(hits)

def base():
 pt=[[100000+i*1000+t for t in range(n)] for i,n in enumerate(L)]
 for t in range(max(OPEN)+1):
  seen=set()
  for i in range(9):
   if i in seen:continue
   group=[j for j in range(i,9) if j==i or PREFIX[list(itertools.combinations(range(9),2)).index((i,j))]>t]
   for j in group:pt[j][t]=10000+t*10+i;seen.add(j)
 assert opening(pt)==PREFIX
 return pt

def insert(pt,members,starts,text,donor=0):
 plan=[]
 for i,a in zip(members,starts):
  n=min(len(text),len(pt[i])-a);pt[i][a:a+n]=text[:n]
  plan.append(dict(body=i,start=a,end=a+len(text),donor=donor,kind='supplied-donor',text=text))
 return plan

def render(rows):
 lines=['|fixture|s|R|J|M|largest|forbidden|','|---|---:|---:|---:|---:|---:|---:|']
 for r in rows:lines.append('|'+ '|'.join(str(r[k]) for k in ('fixture','s','R','J','M','largest','forbidden'))+'|')
 return '\n'.join(lines)+'\n'

def validate(r):
 hist=r['histogram'];assert r['J']==sum(hist.values()) and r['R']==sum(int(k)*n for k,n in hist.items())
 assert r['largest']==max(map(int,hist),default=1) and r['M']==len(r['windows'])
 assert r['effect']==(r['largest']>5 or r['forbidden']>0)
 if 'expected' in r:
  for k,v in r['expected'].items(): assert r[k]==v,(r['fixture'],k,r[k],v)
 assert not r['ancestry_unexplained']
 return True

def chain(name,pt,plan,s,expected=None):
 c=observe(pt,s);tags=ancestry(pt,plan,OPEN);bad=violations(pt)
 runs=[classify_run(pt,tags,r) for r in bad]
 r=dict(fixture=name,s=s,**c,forbidden=len(bad),effect=c['largest']>5 or bool(bad),ancestry_unexplained=sum(x['unexplained'] for x in runs),ancestry=runs)
 if expected is not None:r['expected']=expected
 r=json.loads(canon(r));validate(r);return r

def decision(flags):
 for label,key in [('FAILED_CONTROL','failed'),('CONTROL_ORDER_MISSED','late'),('INPUT_INCOMPLETE','missing'),('INCOMPLETE','incomplete'),('SOURCE_NUMERIC_FAULT','fault')]:
  if flags.get(key):return label
 return 'SOURCE_FACT_REPLICATED'

def run():
 clock('stage1_before');assert read(D/'WATCH_CONTROL.json')['pass']
 protocol=read(VENDOR/'results/fingerprint_catalogue_20261029/PROTOCOL.json')
 paths=[HIST/n for n in ['sources781.py','common781.py','census781.cpp','source781.cjs','independent_source781.py','CENSUS_BRIEF.json','CENSUS_TABLES.json','CENSUS_COUNTS_PART0.json','CENSUS_COUNTS_PART1.json','GENERATED_MANIFEST.json','BOOK_REPEAT_CAPACITY.json','PRIOR_SOURCE_ARITHMETIC.json','UNBUILT_IDEAS.json','CATALOG.json','PINS.json','REPRODUCE.md']]
 paths += [ROOT/'results/key_selected_return_20261031/boot754.py',ROOT/'results/old_floor_evidence_20261101/watch790.cpp',VENDOR/'results/fingerprint_catalogue_20261029/PROTOCOL.json']
 paths += [BULK/n for n in ['census0.jsonl','census1.jsonl','sources0.jsonl','sources1.jsonl','main/part0/sources.jsonl','main/part1/sources.jsonl']]
 books=[]
 for b in protocol['source']['books']:
  p=ROOT/'results/sticky_class_dose_20261030/generated/public'/b['path']
  books.append(dict(**b,resolved=str(p),available=p.is_file()))
  if p.is_file():assert sha(p)==b['sha256'];paths.append(p)
 pins=[dict(path=str(p),available=p.is_file(),bytes=p.stat().st_size if p.is_file() else None,sha256=sha(p) if p.is_file() else None) for p in paths]
 save('INPUT_ALLOWLIST.json',dict(files=pins,books=books,source_only=True,excluded=['all raw Eye/key/answer/packet files','retired_opening_cut','lane1 step788','all scratch'],joins='(slot,law,ordinal,accepted trial,source hash); rejected=(slot,law,ordinal,drop index,rejected trial,source hash); book=trial%9 in pinned order, language en for residues0..2 else fi; no arm-copy pooling',graph=['source781.make -> source743.base -> source.cjs editedSource -> s2_robust_null.source -> pinned Books.load; source functions only, no packet/key/codec calls','source781 suffix RNG -> word/passage -> plan -> body clipping; selected laws only for recorded rejected seeds','observer793 exact24 index -> adjacency classes -> JSON summary -> renderer -> validator'],implementation_exposure='Historical common781.py source was read while locating written definitions. New observer is algorithmically independent (seed index and flood fill); no clean-room claim. Its code is frozen before any numerical output comparison.'))
 save('OBSERVER_FREEZE.json',dict(clock=clock('observer_frozen_before_comparison'),files={n:sha(D/n) for n in ['observer793.py','pilot793.py','base793.py']},settling=[0,3],native=24,shifts={'0':[20,5],'3':[22,7]},event='M>=12,largest<=5,327<=R+shiftR<=399,100<=J+shiftJ<=122',expected_per_law=2048,accepted_total=26624,stopping='fixed complete accepted census; only historical recorded rejected proposals; no effect-dependent resampling',verdict_order=['FAILED_CONTROL','CONTROL_ORDER_MISSED','INPUT_INCOMPLETE','INCOMPLETE','SOURCE_NUMERIC_FAULT','SOURCE_FACT_REPLICATED']))
 fixtures=[]
 for degree in range(2,6):
  pt=base();plan=insert(pt,range(degree),[30+4*i for i in range(degree)],list(range(500000,500032)))
  fixtures.append((f'disjoint_degree{degree}',pt,plan,{s:dict(R=degree*(32-s),J=32-s,M=math.comb(degree,2),largest=degree) for s in [0,3]}))
 for n in [23,24,26,27]:
  pt=base();plan=insert(pt,[0,1],[30,35],list(range(600000,600000+n)))
  fixtures.append((f'length{n}',pt,plan,{s:dict(R=2*(n-s) if n>=24+s else 0,J=n-s if n>=24+s else 0,M=1 if n>=24+s else 0,largest=2 if n>=24+s else 1) for s in [0,3]}))
 for name,text,starts in [('repeated_words',[7,8,9]*12,[30,35]),('equal_offsets',list(range(700000,700032)),[40,40]),('clipping',list(range(700000,700040)),[70,80]),('fork_boundary',list(range(800000,800024)),[25,30])]:
  pt=base();plan=insert(pt,[0,1],starts,text);fixtures.append((name,pt,plan,{}))
 pt=base();p=insert(pt,[0,1],[32,40],list(range(900000,900036)),0);p+=insert(pt,[1,2],[52,36],list(range(900012,900048)),1)
 fixtures.append(('overlap_transitive_chain',pt,p,{}))
 effect=base();plan=insert(effect,[0,1],[28,29],list(range(950000,950024)),0)
 insert(effect,range(2,8),[40+4*i for i in range(6)],list(range(960000,960028)),None)
 insert(effect,[0,1],[67,67],list(range(970000,970024)),None)
 null=[p[:] for p in effect];swaps=[]
 for i in range(2,8):swaps.append((i,40+4*(i-2)+14,len(null[i])-1))
 swaps += [(0,79,96),(1,79,100)]
 protected={(o['body'],t) for o in plan for t in range(o['start'],o['end'])}
 for i,a,b in swaps:
  assert a>OPEN[i] and b>OPEN[i] and (i,a) not in protected and (i,b) not in protected
  null[i][a],null[i][b]=null[i][b],null[i][a]
 assert opening(null)==opening(effect)==PREFIX
 assert all(null[o['body']][o['start']:o['end']]==effect[o['body']][o['start']:o['end']] for o in plan)
 assert all(collections.Counter(a)==collections.Counter(b) for a,b in zip(effect,null))
 fixtures += [('planted_residual_effect',effect,plan,{s:dict(effect=True) for s in [0,3]}),('matched_structure_null',null,plan,{s:dict(effect=False,forbidden=0,largest=2 if s==0 else 1) for s in [0,3]})]
 out=[]
 for name,pt,plan,expect in fixtures:
  for s in [0,3]:
   r=chain(name,pt,plan,s,expect.get(s));assert r['windows']==direct(pt,s),(name,s)
   out.append(r)
 (G/'pilot_chain.jsonl').write_text(''.join(canon(r)+'\n' for r in out))
 serialized=list(rows(G/'pilot_chain.jsonl'));assert serialized==out
 for r in serialized:validate(r)
 table=render(serialized);(D/'PILOT_TABLE.md').write_text(table)
 # Every real table number must survive serialization and validation. Inject
 # one corruption at each quoted count and prove the actual validator rejects.
 rejected=0
 for field in ['R','J','M','largest','effect']:
  r=json.loads(canon(out[0]));r[field]=not r[field] if field=='effect' else r[field]+1
  try:validate(r)
  except AssertionError:rejected+=1
 assert rejected==5
 labels=[]
 for key in ['failed','late','missing','incomplete','fault',None]:
  flags={} if key is None else {key:True};labels.append(dict(flags=flags,label=decision(json.loads(canon(flags)))))
 assert len({v['label'] for v in labels})==6
 save('PILOT.json',dict(status='PASS',fixtures=len(fixtures),observer_oracle_checks=len(out),serialized_renderer_validator=True,corruptions_rejected=rejected,whole_cohort_exact_rule=dict(replay_size=26624,effect_prototype=True,null_prototype=False,all_replicated_rows_separate=True,weighted_deterministic_enumeration=True,power_test='NOT_ADDED; exact finite identities, no statistical discrimination'),matched_null=dict(operation='K(x,x)=K(x,T(x))=1/2; T is the fixed product of eight disjoint eligible within-body transpositions, an involution. Exhaust both states, no sampling until success.',swaps=swaps,proposals=2,rejections=0,no_moves=1,moved=1,protected_donor_spans=True,opening_tree=True,body_lengths=True,residual_histograms=True,uniform_or_mixing_claim=False),verdict_rehearsal=labels,repair_count=0,late_control=False,clock=clock('stage1_after')))

if __name__=='__main__':run()
