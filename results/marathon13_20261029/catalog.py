from common import *
clock('Stage1 ideas and overlap before catalog')
oldfiles=['notes/RAPID_FIRE_MARATHON_20261025.md','notes/RAPID_FIRE_MARATHON_2_20261025.md','notes/RAPID_FIRE_MARATHON_3_20261027.md','notes/IDEA_MARATHON_4_20261027.md','notes/IDEA_MARATHON_5_20261028.md','notes/IDEA_MARATHON_6_20261029.md','notes/MARATHON7_FINGERPRINT_20261029.md','notes/MARATHON8_20261029.md','notes/MARATHON8B_20261029.md','notes/MARATHON9_20261029.md','notes/MARATHON10_20261029.md','notes/MARATHON11_20261029.md','notes/MARATHON12_20261029.md']
oldroles={
 'M1':['no role-based personas'],
 'M2':['Game designer','Classical cryptographer','Card magician','Finnish C++ programmer','Puzzle-hunt writer'],
 'M3':['puzzle-hunt designer','classical cryptanalyst','Finnish developer/card magician','mathematician','transcription skeptic','Lua/C++ programmer'],
 'M4':['ARG designer','Finnish linguist','Noita modder','information theorist','pixel artist','statistician'],
 'M5':['algebraic topologist','automated card-sorter engineer','microcode archivist','rotor-machine conservator','grammar-compression theorist'],
 'M6':['Bletchley bombe-menu cryptanalyst','Hagelin lug-and-pin mechanic','chess-engine search programmer','bioinformatics alignment specialist','CP-SAT modeller','reversible cellular-automaton designer'],
 'M8B':['change-ringing bell ringer','telegraph codebook clerk','speedrunner manipulating RNG','jacquard-loom weaver','railway interlocking signalman','responsorial psalm cantor'],
 'M9':['Rubik speedcuber','cable knitter','Noita-era Lua table programmer','contra-dance caller','printer compositor','tide-table computer'],
 'M10':['packet-traffic modeller','industrial servo engineer','database replication engineer','statistical-mechanics modeller'],
 'M11':['seismologist','immunologist','queueing-network analyst','magnetic-recording engineer'],
 'M12':['mechanical-watch escapement designer','ribosome quality-control biologist','tape-loop musician','optical-fibre mode-coupling engineer']}
# Read exact prior catalogs solely to collect role labels omitted from their prose.
for name,rel in [('M7','results/marathon7_20261029/CATALOG.json'),('M8','results/marathon8_20261029/ENCODERS.json')]:
 p=ROOT/rel
 if p.exists():
  z=json.loads(p.read_text());found=set()
  def collect(v):
   if isinstance(v,dict):
    for k,x in v.items():
     if k.lower() in ['persona','role','perspective'] and isinstance(x,str):found.add(x)
     else:collect(x)
   elif isinstance(v,list):
    for x in v:collect(x)
  collect(z);oldroles[name]=sorted(found);oldfiles.append(rel)
roles=['vacuum-tube pulse-circuit designer','chromatographic separation chemist','elevator dispatcher','muscle-recruitment physiologist']
# Exact mechanism/prior novelty only. A generic deck or memory family is not new.
data=[
 ('D4',0,'Delay only the letter perturbation by four ticks; common deck shuffle stays immediate.',True,'IM11 EC delays an inverse; IM10 BR varies size. Neither defers onset of the original perturbation.','BE3 differences dominate 1-3; deferred state damage may suppress lag4 then spread returns across5-32.',5,4),
 ('PD',0,'Four-stage pipeline carries noncommuting letter actions; a clock gate releases the complete ordered batch every fifth tick.',True,'Periodic banks/IM12 W5 select action tables; this queues unreleased input actions.','Low early state separation until release; a fifth-tick comb risks nonflat5-32.',4,2),
 ('EI',0,'Every perturbation is immediately echoed by its inverse seventeen positions later.',False,'Exact IM11 EC / IM12 T3 conceptual repeat; reject.','May create a narrow late spike rather than a flat plateau.',5,1),
 ('GL',0,'A keyed input trigger latches perturbations for four ticks, then releases them one per tick.',True,'IM11 QA resets whole deck; this retains and later replays the action queue.','A refractory latency followed by a release tail; trigger reuse risks periodic peaks.',3,2),
 ('CS',0,'Two reversible charge accumulators with different leakage clocks choose the read bank.',False,'IM11 SD and LD20 plus phase-bank extensions.','Fast early decorrelation then a lower slow tail; flatness uncertain.',4,2),
 ('Q4',1,'Four excluded F-card FIFO slots quarantine emitted cards; the remaining37 F and42 N sites share a sparse-cross common permutation.',True,'Closed fixed-rank MTF/MTB lacks a separately shuffled active reservoir and finite four-slot residence. No fixed4core; distinct from concurrent136.','A same-card gap of four is exact; a cross-pair early deficit is only a hypothesis, with reservoir mixing possibly flattening5-32.',5,5),
 ('QS',1,'Output cards enter one of two species-specific four-slot queues selected by decoded letter charge.',True,'Not IM12 B2 key-time charge sort; emitted face now spends time in separate residence queues.','Variable residence smears the early gap and may yield a mixture plateau5-32.',3,3),
 ('RT',1,'A residence-time tag on each face counts down four ticks; readers skip tagged cards and update a slow TC deck.',False,'State-tagged TTL bank extension of IM11 LR/PQ and the HG4 selected guard.','Early repeats suppressed; tags expire after4, allowing a flatter return floor.',4,3),
 ('MTF',1,'Plain fixed-rank move-to-front output list.',False,'IDEAS56-rank bound already closes EN27/FI30, map deck-class prior; exact repeat rejected.','Recency effects but short repeat gaps fail the existing capacity certificate.',5,1),
 ('MTB',1,'Plain fixed-rank read-card-to-back output list.',False,'Reflection of the same closed MTF capacity bound; exact repeat rejected.','Strong recency prohibition but already incompatible in this exact scope.',5,1),
 ('HG4',2,'Before each TC read, move each of the last four emitted faces out of the reader bank in fixed order.',True,'IM7 excludes one previous face; route locks block routes, not face identities over slow TC actions.','Each body has no repeats within4; cross-pair1-4 may drop, then a stable floor may survive.',5,4),
 ('TL',2,'Each alphabet reader gets a four-tick berth lease after emission; an alternate keyed berth serves its letter meanwhile.',True,'Nomenclator rotates homophones by count; this is a fixed-time berth occupancy rule over a shared deck.','Short lease exclusion disperses the fork, expiry may restore steady5-32 returns.',3,3),
 ('BC',2,'Two opposing FIFO card queues exchange their heads only when a decoded letter occupies both booking classes.',True,'No matching booking-class conjunction queue in reviewed ledger; not ordinary MB/SS regime.','No immediate reverse exchange; random meeting times could approximate a flat tail.',2,3),
 ('NB',2,'A deck-site walk carries its previous directed edge and forbids four-step path reversal before selecting a reader.',True,'Old nonzero-step Lua accumulator has no edge state or path constraint.','Early path rejoin suppressed, then edge-state mixing gives a constant coincidence floor.',3,2),
 ('IL',2,'Four independent decks emit in round-robin order.',False,'IM10 TI and IM12 T5 interleaves: extension, not selected.','Lag4 comb, not a generic flat5-32 rate.',5,2),
 ('TS4',3,'An ordered product of four recent-letter F-permutations transforms the readers while a slow TC deck evolves.',True,'IM11 DL alternates finite and permanent decks; this composes a fast read-frame over the same permanent deck each tick.','Fast frame difference inhibits1-4; after a short disturbance clears, the slow deck sets the5-32 floor.',4,5),
 ('MH',3,'A slow deck plus a one-bit fatigue latch at each reader; latches recover after four unvisited ticks.',True,'Not IM7 adaptive frequency ranker: bounded fatigue with physical reader-specific recovery, no ranking.','Revisited readers are refractory; many recovery clocks may smooth5-32.',3,3),
 ('SC',3,'A fast four-letter frame multiplies a slow abelian phase rather than a physical deck.',False,'Finite-context/phase banks IM9 CH8/CH9/TA extension.','Finite context clears, phase survives; low tail likely but structure risk.',4,2),
 ('MR',3,'Three slow deck replicas vote on a common fast four-letter bank, with deterministic collision-free matching to letters.',False,'IM11 MW replica/voting extension; no exact fresh novelty claimed.','May contract to common input, but high late rejoin could overshoot S2.',2,2),
 ('AA',3,'A per-reader refractory timer inhibits only the action used at the prior fork-independent decoded letter.',True,'Input-action inhibition differs from output-face guard and route exclusion; no fork is observed by machine.','Action reuse delayed about4, but many independent timers may flatten subsequent hazard.',3,2)]
ideas=[]
for ID,role,mechanism,new,overlap,prediction,cheap,plaus in data:
 ideas.append(dict(id=ID,persona=roles[role],mechanism=mechanism,scoped_new=new,overlap=overlap,prediction=prediction,cheapness=cheap,plausibility=plaus,rank_product=cheap*plaus,selected=ID in ENCODERS,preflight='SELECTED' if ID in ENCODERS else 'EXACT_REPEAT_REJECTED' if ID in ['MTF','MTB','EI'] else 'UNTESTED'))
assert sum(x['scoped_new'] for x in ideas)>=len(ideas)/2
save('CATALOG.json',dict(personas=roles,old_personas_checked=oldroles,ideas=ideas,counts=dict(total=len(ideas),scoped_new=sum(x['scoped_new'] for x in ideas),selected=len(ENCODERS)),novelty='Exact repository scopes only, not worldwide or new broad cipher families.',checked_files=[pin(ROOT/p) for p in oldfiles]+[pin(ROOT/'notes/IDEAS.md'),pin(ROOT/'data/research-map.json')]))
clock('Stage1 ideas complete checkpoint within45minutes')
