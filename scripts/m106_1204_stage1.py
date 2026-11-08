"""PERSONAS1204, paid counts, exact predecessor-family separation and freeze."""
from m106_1204_models import *
def nonalias(cfg):
 histories={cfg['initial']:[()]};found=None
 for t in range(1,9):
  pool={}
  for hs in histories.values():
   for h in hs:
    s=cfg['initial']
    for j,a in enumerate(h):s=advance(cfg,before(cfg,s,0,j),a,j)
    for a in [0,1,26]:
     hh=h+(a,);ns=advance(cfg,before(cfg,s,0,t-1),a,t-1);pool.setdefault((ns,a),hh)
  bylast={}
  for (s,a),h in pool.items():
   c=cfg['context'][before(cfg,s,0,t)]
   if a in bylast and bylast[a][0]!=c:
    c0,h0=bylast[a];k,_=draw(1204000100,cfg);k.update(period=13,rank=0,multiplier=1,power=1,shift=0,offsets=[0]*9)
    if 'tau_fixed'not in cfg:k['tau']=[0]*cfg['contexts'];k['tau'][c]=2
    for current in range(27):
     x=encode(cfg,k,list(range(83)),[list(h0)+( [current])])[0][-1];y=encode(cfg,k,list(range(83)),[list(h)+([current])])[0][-1]
     if x!=y:found=dict(cell=t,history_a=list(h0),history_b=list(h),last_letter=a,current_letter=current,context_a=c0,context_b=c,outputs=[x,y],key=k);break
    if found:break
   bylast[a]=(c,h)
  if found:break
  histories={}
  for(s,a),h in pool.items():histories.setdefault(s,[]).append(h)
 assert found,cfg['name']
 p=G/f'outputs/nonalias_{cfg["name"]}.json';write(p,found)
 return dict(name=cfg['name'],status='PASS',cell=found['cell'],same_clock_last_and_current=True,distinct_physical_outputs=found['outputs'],contexts=[found['context_a'],found['context_b']],witness=pin(p),against=['M1-3','M1-6','all12DESIGNS1200'],proof='For every old key and every full alphabet/glyph renaming, the pre49 output at a given clock is a function only of current and previous letter (and public reset). These two equal-length histories have identical final letter and identical next letter, hence every old encoder must give equal next outputs. The legal candidate witness gives distinct outputs; any injective output renaming preserves their inequality. This separates encoder-function families for arbitrary old AF keys, not disjointness of every ciphertext language. A common tau subfamily may coincide.')

def main():
 clock('stage1_start');ds=designs();prior=[ROOT/'notes'/f'MARATHON{i}_2026110{7 if i<103 else 8}.md'for i in range(100,106)];checks=[]
 for pat in PERSONAS+['two.back.*clock|clock.*two.back|saturat.*clock|clock.*refractor|prefix.*automaton|parity.*register|step.*feedback|recency.*clock|prefix.frozen.*counter']:
  paths=prior if pat in PERSONAS else [ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json',*prior,ROOT/'notes/JOINTFIT_20261108.md']
  cmd=['rg','-n','-i',pat,*map(str,paths)];p=subprocess.run(cmd,capture_output=True,text=True);assert p.returncode in (0,1)
  log=G/f'outputs/novelty_{len(checks)}.txt';log.write_text(p.stdout);checks.append(dict(pattern=pat,paths=[str(p.relative_to(ROOT))for p in paths],matched_lines=len(p.stdout.splitlines()),matches=pin(log)))
 assert all(x['matched_lines']==0 for x in checks[:len(PERSONAS)])
 dump('PERSONAS1204',dict(utc=utc(),personas=PERSONAS,no_subagents=True,checks=checks,prior_notes=[pin(p)for p in prior],exact_new_scoped_mechanisms=6,extensions=6,scope='Six new complete class-driven clock mechanisms in the inherited AF puzzle host: saturating integration, refractory countdown, VCV prefix matching, three-class recency order, parity-vector state and affine previous-step feedback. Generic automata/queues/integrators are established primitives, not claimed inventions. Two-back/mod-count/word-position/prefix-latch proposals are explicit extensions. Prior1187mechanical recency and reaction encoders are credited: these are new complete finite-clock rules, not inventions of those mechanics.'))
 proofs=[nonalias(d)for d in ds];dump('NONALIAS1204',dict(status='PASS',rows=proofs,comparison='Exact full-A27 functional witness; arbitrary old host keys and bijective alphabet/glyph renamings allowed.'))
 dump('DESIGNS1204',dict(utc=utc(),round=1,designs=ds,proposed=12,exact_new=6,extensions=6,encoder='Common AF/Prouhet host, A27,83! shared naming, all inherited AF key values and post49charts. Numeric steps[0,4,9] selected by keyed tau[finite_context]; BOS uses0 regardless of tau. Emit, then deterministic class-state update. Full state resets before public28/36 and each body copy start; latch designs reset only fast state, slow vowel counter freezes after emitting cell23. Bodies reset independently. No M1 mechanism,1200design or1201/1203host variant is tested.',counting='log2(83!)+inheritedAFmechanics+contexts*log2(3); numeric tau has no3!quotient. Counts legal paid tuples, not distinct encoder functions. Unreachable/unused contexts may alias; no alias-free claim. E[surviving iid tuples]<=2^(paidbits-N*log2(83/27)), a union-bound/first-moment diagnostic, never measured flexibility.',new2020_interpretation='Require nominal first-moment expected tuple count >=1 at255; all proposals pass. No claim of measured255-cell survival.'))
 protocol=dict(utc=utc(),frozen_before_plants=True,n_per_design_language=200,independent_power_per_design_language=40,source='Fresh reserved EN/FI books; unchanged1183segmented word-boundary tree/mask/copied prose law. No mask/profile outcome conditioning.',features=['K','d1-4','d5-8','d9-16','d17-24','d25-36','d37-48','same_side','cross_side','A_A','B_B','A_B'],target=[50,3,8,12,16,9,2,28,22,4,29,17],joint_rule='JOINTFIT1190 unchanged: own class/language200-draw empirical.025/.975 inverted-CDF bands, all12 target values inside bands, exact ciphertext mask AND all12 packet features inside bands. Admission >=10/200joint in BOTH languages. Fixed estimator and original EN/FI bands pinned; new model bands estimated once, never adjusted.',power='40fresh EN+40fresh FI per design, plus40T0 and40M1-3 per language. Nearest standardized frozen1186T0/M1-3means with mask coordinate, >=32/40correct EACH language/class. Otherwise ADMISSION_UNPOWERED: rank mask rates as stated1190fallback but do not claim joint admission or start a recovery gate.',column_rule='1200 unchanged: fresh four-book A27 panel with segmented and continuous laws,200draws/populatedcell, empirical1%..99%Kband; >=half populated cells contain50 and all T0cells miss. Empty continuous support recorded.',screens=['supplied-key independent replay','power','JOINTFIT1190bothlanguages','1200columnband','reachable-historyUNARY_SCREEN1100','labelling-invariant literal joint contract','CORESCREEN2/MASKSAT1133joint literal witness'],rank='Descending min(EN,FI)jointcount, then ascending paidbits, then proposal order; at most3carried. Unpowered fallback ranks min mask count only, flagged.',structural='One joint literal plant must satisfy all36forks, exact49mask, all83labels, noadjacentdoubles, Pearson<=180,maxcount<=35, plus eighteen planted copied-block isomorphs. Constructive failure is UNKNOWN_CAP, neverUNSAT. No numeric Eye edge inventory or raw Eye packet read. No null used for discrimination unless all openings/copies/detected isomorphs certified preserved.',selector='S1199 max EN/FIadd-one4gram mean only among independently certified legal same-ciphertext identity/reflection automorphisms. General DFA reflection must pass a complete conjugacy check; no unsupported reflection applied. Language never entersR.',pilot_cap=1800,owner_gate='Fresh4EN+4FIplants and8matchednulls; >=3/4perlanguage at>=98%with all residuals certified and exact all-body reencrypt; null any legalSATfails (stronger than no readable). Equal1800scaps. Freeze before generation; all outputs sealed before answers.',actual='Only after pushed FREEZE1204. PASSauthorizes oneRcall3600s+4structuralparents atsamecap. Otherwise one legalitycall+2parents only after one syntheticprobe certifies49cells atthatcap. If probe fails, second>=4designroundthroughStage2. No extraEye call fromtail.',time='4h UTCupperawakecharge; stage0<=15min,stage1<=50min,stage2<=40min,stage3<=50min,stage4<=40min. Full frozen calls launch only if they fit remaining task time with closeout reserve; otherwise unsubmittedREQUEST_DRAFT1204.',tail='Next carried pilots, then secondproposalround, then new1800sRplants of best design until20minbeforedeadline; no gatecredit or extraEyecalls.')
 dump('ADMISSION_PROTOCOL1204',protocol);clock('stage1_complete');checkpoint('stage1 twelve finite clocks exact nonalias witnesses and admission freeze')
if __name__=='__main__':main()
