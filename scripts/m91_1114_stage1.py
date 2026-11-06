"""Ordered proposal screens; every numerical draw remains in the record."""
from m91_1114_solver import *
def novelty():
 paths=[ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json']
 paths += sorted(p for p in (ROOT/'notes').glob('*MARATHON*.md') if p.name!='MARATHON91_20261106.md')
 corpus={str(p.relative_to(ROOT)):p.read_text() for p in paths}
 assert all(not any(persona.lower() in t.lower() for t in corpus.values()) for persona in PERSONAS)
 registry=[]
 # Prior persona descriptors only, never a scientific output inventory.
 names=subprocess.check_output(['git','ls-files','--',':(glob)results/*/PERSONAS*.json'],cwd=ROOT,text=True).splitlines()
 deny=['nt1113','kt1110','m69_queue','longjob','long_job']
 for rel in names:
  if any(s in rel.lower() for s in deny):continue
  p=ROOT/rel
  if not p.exists():continue
  x=read(p)
  def walk(x):
   if isinstance(x,dict):
    for k,v in x.items():
     if k in ['personas','persona','name','occupation','role']:
      if isinstance(v,str) and len(v)<110:registry.append(v)
      elif isinstance(v,list):registry.extend(y for y in v if isinstance(y,str) and len(y)<110)
     walk(v)
   elif isinstance(x,list):
    for v in x:walk(v)
  walk(x)
 prior_lines=[]
 for rel,t in corpus.items():
  if rel.startswith('notes/') and 'MARATHON' in rel and re.search(r'(?:MARATHON|M)(6[3-9]|[78]\d|90)',rel):
   lines=[z for z in t.splitlines() if re.search('persona|unused.*(occupation|perspective|role)',z,re.I)]
   prior_lines += [dict(path=rel,text=z) for z in lines[:5] if len(z)<2200]
 queries=['cubic.{0,60}(chart|transport)','power.ladder','reciprocal.{0,45}chart','bitreverse','ternary.reverse','quadratic.sort','cubic.sort','Gray.{0,35}chart']
 matches={q:[dict(path=p,line=t.count('\n',0,m.start())+1,text=m.group(0)) for p,t in corpus.items() for m in re.finditer(q,t,re.I)][:12] for q in queries}
 write(R/'PERSONAS1114.json',dict(personas=PERSONAS,roles='Four perspectives of one executor, no subagents.',prior_personas=sorted(set(registry)),earlier_63_90_prose=prior_lines,files=[pin(p) for p in paths],focused_matches=matches,novelty_scope='Exact finite chart/consumer recipe only. Cumulative registers, public clock49 switch, free names, polynomial and cycle-walk charts, and graph embedding are credited prior primitives. No new abstract cipher family or worldwide novelty claim.'))
def reach(model,t,n=83,A=27):
 r={0}
 for _ in range(t+1):r={(x+d)%n for x in r for d in steps(model,n,A)}
 return r
def origin_proof(model):
 early=[reach(model,t) for t in range(4)]
 assert len(early[3])==83
 common=set.intersection(*early[:3]);assert len(common)>=4
 # At t<3 the declared shared-opening tree has at most four distinct glyphs.
 # Choose distinct coordinates for these from the common early intersection.
 # All later reach sets are the whole ring; all public charts permute it.
 # This proves admission for the COMPLETE old unary/Hall core set, without
 # opening the atlas occurrence index (which would reconstruct the Eye packet).
 return dict(status='ADMITTED_NECESSARY_RELAXATION',sizes=[len(v) for v in early],common_early_sites=sorted(common),all_later_sites=83,full_core_scope='Every equality-intersection and Hall core in CORE_ATLAS1107/ATLAS1108, including all multi-occurrence groups, by the same universal containing-domain proof. No restriction to one pair and no dereference of the full Eye occurrence index.',proof='For resetq=0, four source outputs suffice to reach every register site. All later steps preserve full reachability and each chart is bijective. Before clock3 the shared opening tree contains at most4distinct observed glyphs; the common first3reach-set intersection has at least4sites, so a shared injective naming exists for these. Give every other observed glyph one of the remaining83sites. This is sufficient only for the marginal origin/naming relaxation, not one joint physical source sequence.')
def motif_controls(model):
 D=steps(model);dp={0:[]}
 for _ in range(60):
  nxt={}
  for s,p in dp.items():
   for a,d in enumerate(D):nxt.setdefault((s+d)%83,p+[a])
  dp=nxt
 assert 0 in dp
 pt=[[0]*127 for _ in range(9)];pt[4][67:127]=dp[0]
 ct=encode(model,0,pt);assert ct[4][66]==ct[4][126]
 # F is constructed after divergence: unrestricted30/31step reachable states
 # are both full. Solve the two required endpoint paths independently.
 def path(length,target):
  cur={0:[]}
  for _ in range(length):
   nxt={}
   for s,p in cur.items():
    for a,d in enumerate(D):nxt.setdefault((s+d)%83,p+[a])
   cur=nxt
  return cur[target]
 fpt=[[0]*49 for _ in range(9)];fpt[4][:31]=path(31,7);fpt[2][:32]=path(32,7)
 fct=encode(model,0,fpt);assert fct[4][30]==fct[2][31]
 return dict(F=True,F2=True,F_witness=dict(bodies=[4,2],clocks=[30,31],glyph=fct[4][30]),F2_witness=dict(body=4,clocks=[66,126],glyph=ct[4][66]),F2_rank_word=dp[0],scope='Constructive existence controls with supplied names; not a gate or fit to all Eye observations.')
def proposal(model,i,round_):
 family=model.removesuffix('_JUMP');new=family not in ['CUBIC','QUINTIC','SEPTIC','RECIPROCAL']
 return dict(id=model,round=round_,persona=PERSONAS[(FAMILIES.index(family)//3)%4],novelty='NEW' if new else 'EXTENSION',mechanism='z starts at unknownq; advance by fixed source jumpD[a], emit common arbitrary naming sigma(z) before49 and sigma(phi_b(z)) thereafter. Literal phi and D in m91_1114_models.py; body0chart is identity.',key='83!shared glyph naming and83reset; no unknown source permutation, no fitted chart. Quotient only unobserved naming completions. No language enters equations.',transport='On a genuine copy wholly after49, register differences stay delta constant. Its full transport is sigma phi_j C^delta phi_i^-1 sigma^-1, valid at nonzero position offsets. On an overlapping zero-offset closure, every observed position telescopes and returns to itself (1086 rule); unrelated observed arrows need not form a global automorphism.',key_bound_argument='Proposed: solve all observed transport equations plus common reset openings to determine sigma, then enumerate83resets. This has NO general <=2^20 proof. The exact observed-naming census checks one plant; a small whole-ciphertext count cannot establish passage-only identification. Further, full detector hits must be true copies for this equation to be sound. The plant checks that premise explicitly.',nearest_prior='1085register/finite public-body charts and irregular source jumps; IM6-M03cubic moving chart;1054/1065false detector-window warning;1058group invariants. Excluded1103static banks and1107/1108deck recipes are not rerun.',equation_mode=1 if round_==1 else 2,repair='Round2changes to a fixed irregular cubic-ranked source jump codebook and central trim4 equations. The trim is a prospective diagnostic repair, not a source-copy certificate.' if round_==2 else None)
def screen(models,round_,corpus):
 rows=[]
 for i,m in enumerate(models):
  clock('stage1_before_proposal',model=m,round=round_)
  p=proposal(m,i,round_);path=G/f'dev_{m}.json'
  if not path.exists():
   seed=1114021000+i;q=random.Random(seed).randrange(83);sig=list(range(83));random.Random(seed+3000).shuffle(sig)
   pt,prov,copies=source_join(m,q,seed,corpus);ct=encode(m,q,pt,sig);ms,hits=measures(ct,copies)
   write(path,dict(model=m,seed=seed,q=q,naming=sig,plaintext=pt,ciphertext=ct,provenance=prov,copies=copies,hits=hits,metrics=ms))
  x=read(path);ms=x['metrics'];f=facts(ms)
  invkeys=['lengths','forks','mask49','no_doubles','labels','flat','non_identity','detected','merged','closures','noncommuting']
  invariant=all(f[k] for k in invkeys);proof=origin_proof(m);motifs=motif_controls(m)
  # Positive controls are evaluated even when an earlier admission screen fails;
  # they cannot rescue that failure and earn no target exclusion credit.
  child,ncert=loose_block_null(x['ciphertext'],1114030000+100*round_+i);nm,nh=measures(child)
  eq=truth_equations(m,x,0 if round_==1 else 4);full=truth_equations(m,x,0)
  census,call=solve(m,x['ciphertext'],f'development_{m}',x['hits'],eqmode=0,cap=8)
  small=census['status']=='COMPLETE' and 0<census['accepted_keys']<=2**20
  sound=all(z['constant'] for z in eq)
  status='1054_REJECT' if not invariant else 'TRANSPORT_REJECT' if ms['copies_found']<12 or nm['detected'] else 'UNSOUND_PASSAGE_PREMISE' if not sound else 'KEYBOUND_UNPROVED'
  p.update(metrics=ms,invariant_checks={k:f[k] for k in invkeys},invariant_pass=invariant,F_F2=motifs,whole_core_inversion=proof,transport_null=dict(metrics=nm,certificate=ncert),copy_equation_check=dict(hits=len(eq),constant=sum(z['constant'] for z in eq),false_premise=sum(not z['constant'] for z in eq),full_hit_false=sum(not z['constant'] for z in full),truth_retained=sound),candidate_count_check=dict(whole_ciphertext=call,small_complete=small,passage_only_bound_established=False),status=status,survives=False,artifact=pin(path))
  rows.append(p);write(R/f'ROUND{round_}_SCREEN1114.json',dict(rows=rows,no_Eye_access=True))
 return rows
def main():
 clock('stage1_before');novelty();corpus=read(G/'development_source.json')['corpus']
 write(R/'PROPOSAL_PLAN1114.json',dict(first_round=FAMILIES,second_round=SECOND,first_round_draws_exposed='Fixed catalogue and model code were written before the first uniform synthetic engineering draw; textual receipts follow those exploratory draws. No blindness or pre-output freeze is claimed for Stage1.',ordered_screens=['1054labelling-invariant facts','F/F2','full certified core set via universal origin theorem','1085copy transport and copy-disrupting null','candidate bound and true-key equation premise'],second_round_trigger='No initial survivor; address interval-key explosion using fixed irregular jumps and detector boundary extensions using prospective trim4. Do not count a trim as a certificate.',detector=pin(ROOT/'scripts/m61_core751.cpp'),models=pin(ROOT/'scripts/m91_1114_models.py')))
 rows=screen(FAMILIES,1,corpus)
 if not any(r['survives'] for r in rows):
  clock('stage1_second_round_before');rows += screen(SECOND,2,corpus)
 write(R/'PROPOSALS1114.json',dict(personas=PERSONAS,count=len(rows),new=sum(r['novelty']=='NEW' for r in rows),round1_count=12,round1_new=sum(r['novelty']=='NEW' for r in rows[:12]),round2_count=len(rows)-12,rows=rows,kept=[],verdict='NO_SOUND_ISOMORPH_DETERMINED_SURVIVOR',anatomy='All designs admit the old marginal cores by4outputs and transport most planted copies. Full maximal detector windows routinely violate the true-key equations; trim4does not prove a copy. Complete wholeciphertext enumeration can shrink a JUMP key set, but that is a different source of information. Stage2must test this failure on controlled exact inversions and fresh naturalprose rather than open the Eye packet.'))
 clock('stage1_complete',proposals=len(rows),survivors=0)
 checkpoint('stage1 eighteen proposals ordered screens and false-copy counterexamples')
if __name__=='__main__':main()
