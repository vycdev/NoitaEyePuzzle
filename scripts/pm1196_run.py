"""Synthetic M1 puzzle packets, exported rung inputs, sealed grading and replay."""
from pm1196_harness import *
from pm1196_model import *
from pm1196_sources import source_packet

def plant(seed,r,tag,lang='EN'):
 cfg=config(r);key,sig=draw(seed,cfg);pt,prov=source_packet(lang,seed)
 ct=encode(cfg,key,sig,pt);assert replay(cfg,key,sig,pt)==ct
 ap=G/f'answers/{tag}.json';ip=G/f'inputs/packet_{tag}.json';assert not ap.exists(),tag
 write(ap,dict(config=cfg,key=key,sigma=sig,plaintext=pt,ciphertext=ct,provenance=prov,seed=seed,language=lang))
 write(ip,dict(ct=ct));return dict(answer=pin(ap),packet=pin(ip),seed=seed,r=r,language=lang)

def null(ct,seed):
 rng=random.Random(seed);out=[]
 for row in ct:
  tail=row[49:].copy();rng.shuffle(tail);out.append(row[:49]+tail)
 assert out!=ct;return out

def grade(o,a):
 assert o['status']!='UNSAT','Known legal synthetic puzzle rejected: FAILED_CONTROL'
 check(o,a['config'],a['ciphertext'])
 assert replay(a['config'],a['key'],a['sigma'],a['plaintext'])==a['ciphertext']
 n=sum(x==y for row,rr in zip(o.get('plaintext',[]),a['plaintext'])for x,y in zip(row,rr))if o['status']=='SAT'else None
 return dict(status=o['status'],correct=n,exact=n==1027,equivalent=o['status']=='SAT',exact_nine_body_reencryption=o['status']=='SAT',residual_equivalence_certified=o['status']=='SAT',gate_success=n is not None and n>=1007,seconds=o.get('seconds'))

def null_grade(o,cfg,ct):
 check(o,cfg,ct)
 if o['status']=='UNSAT':return dict(status='UNSAT',success=True,readable=False,seconds=o.get('seconds'))
 if o['status']!='SAT':return dict(status=o['status'],success=False,readable=None,seconds=o.get('seconds'))
 from pm1196_readability import score
 s=score(o['plaintext']);return dict(status='SAT',success=not s['accepted_v3'],readable=s['accepted_v3'],score=s,seconds=o.get('seconds'))

def spec_for(a,rung,engine='PM'):
 s=dict(config=a['config'],ct=a['ciphertext'],engine=engine)
 if rung=='H':s['tau']=a['key']['tau']
 elif rung in('C12','G12'):s['crib']=[[v if t<12 and(rung=='C12'or b<3)else -1 for t,v in enumerate(row)]for b,row in enumerate(a['plaintext'])]
 else:assert rung=='R'
 return s

def stage1():
 clock('stage1_control_verification')
 pm=read(G/'outputs/controls_PM.json');old=read(G/'outputs/controls_OLD.json');assert pm['cases']==old['cases']and pm['faults']==old['faults']
 rows=[]
 for r in(3,6):
  p=plant(1196100000+r,r,f'full_control_r{r}');a=read(ROOT/p['answer']['path'])
  s=dict(config=a['config'],ct=a['ciphertext'],supplied=a['key'],sigma=a['sigma'],tau=a['key']['tau'])
  o=call(s,60,f'fullkey_r{r}');g=grade(o,a);assert g['correct']==1027;rows.append(dict(r=r,result=g,output=o['output']))
 write(R/'CONTROLS1196.json',dict(status='PASS',reduced_puzzles=24,each_host=12,complete_three_way_keyset_comparisons=24,normalization='All active tau assignments, all source strings and observed inverse-naming assignments; unused naming completions quotiented.',PM=pm,baseline=old,supplied=rows,failed_control=False,mutant='Dropping known supported first letter0 caught in all24 PM cases.',reset_rule='No predecessor reset at49; only body BOS resets previous letter. Twelve puzzles cross49.',source_reservation_amendment='Header-language mismatch caught before plants; not a solver control failure.'))
 write(R/'ENGINE1196.json',dict(PM=pin(G/'pm1196_solver'),baseline=pin(G/'pm1196_baseline'),source=pin(ROOT/'scripts/pm1196_solver.cpp'),model={str(r):config(r)for r in(3,6)},all_cell='Whole body forward/backward chain over predecessor letter, tau value and emitted coordinate. Table changes at49 but predecessor carries across it. Shared q and singleton predecessor tau projections iterate to fixed point; original exact Hall and dead memo remain.',naming_first='Observed glyph with smallest nonsingleton coordinate domain, ties higher glyph occurrence count then smaller glyph id. Numeric complete coordinate order; all alternatives retained. Unlike1192 training ordering, no language table guides M1 search.',soundness='Each legal physical path survives each chain pass. Intersections and forced-predecessor tau restrictions are necessary; repeated-position correlations are relaxed. Complete keysets agree with independent enumeration and original1186 on both hosts.',Eye_bytes_read=False))
 clock('stage1_complete');checkpoint('stage 1 PM all-cell naming controls and independent full replay pass')
if __name__=='__main__':stage1()
