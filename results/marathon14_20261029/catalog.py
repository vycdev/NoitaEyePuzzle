from common import *
clock('Stage1 before idea ranking freeze; no new encoder implementation or fresh draws')
roles=['Cryogenic annealing engineer','Distributed consensus protocol designer','Genomic minimizer assembler','Fluvial sedimentologist','Air-traffic wake-separation controller']
# Novelty is scoped to the concrete mechanism, not a claim that healing/reset is new.
data=[
('ER3',0,'A seven-state monotone workload takes keyed -1/0/+2 steps with saturation; its state chooses a reader frame over TC.','Shared increments gradually coalesce different workloads at a reflecting boundary; delayed coalescence can raise later occupancy, with TC residual retaining a low floor.',True,'IM11 LD20 forgets by a nilpotent shift; SD alternates registers. Neither is a saturating monotone common-noise coupling.',5,5),
('AN',0,'Annealing temperature is the number of consecutive same-sign decoded charge transitions; on the third reversal restore one contiguous deck arc.','Three reversals are needed before repair, so short-lag healing is forbidden and later repair opportunity grows.',True,'SW4 rotates unconditional repair sites; this requires a decoded reversal count before arc repair.',2,3),
('HB',0,'Two temperature thresholds latch a deck into slow or fast action mode, with an eight-tick minimum dwell after crossing.','A dwell-time lock excludes immediate reversal and can flatten the late mode-return rate.',True,'IM9 RG toggles tables and IM10 MB uses a Markov clock; neither uses two-threshold hysteresis with minimum dwell.',3,3),
('VR',0,'Rebuild from common-clock deck using noncommuting letter actions whose keyed lifetimes have triangular mass on 6..30.','No disturbance expires before six ticks; rising expiry mass broadens healing across later lags.',False,'Extension of EX16/PQ finite action leases; new heterogeneous triangular lifetime law, not a new abstract healing mechanism.',4,5),
('WH2',1,'Two consecutive completed word lengths must pass keyed parity checks; accept handoff only after an eight-tick refractory interval, then restore clock deck.','Two completed-word stages plus a dwell floor delay reset and may produce sustained equal runs after shared words.',True,'AS resets on SPACE and QA on a fixed three-token trigger; this is a word-summary two-stage refractory handshake.',5,4),
('QC',1,'Five decoded class votes form a sliding committee; two successive four-of-five quorums reset the deck.','A second quorum is a delayed commitment, so healing chance can rise after the initial committee turnover.',True,'MW votes among state replicas each tick; here decoded committees authorize a two-round reset.',3,3),
('EP',1,'A pair of decoded word hashes nominates an epoch; two equal nominations separated by one other word replace the deck.','A nonadjacent acknowledgement imposes a minimum word delay, potentially followed by a flat reset rate.',True,'QA is a fixed symbol pattern, SS a zero syndrome; this stores and compares nonadjacent word nominations.',2,3),
('RC2',1,'Repair an arc only after its local checksum is acknowledged twice by two different decoded letter classes.','Two different acknowledgers create a delayed service distribution for each damaged arc.',True,'SR/SW4 unconditionally restore sites; no arc-specific double-ack authorization in reviewed ledger.',2,3),
('MIN8',2,'A keyed hash of the latest bigram resets the deck when it is the leftmost minimum of the latest eight bigram hashes.','Old fork-dependent hashes leave the minimizer window, making anchors shared later; a shared anchor can start a long equal run.',True,'QA uses a fixed word and SS a syndrome; local relative-order minima are content-defined anchors, not either trigger.',5,4),
('SM',2,'A five-token window resets only when its central token is the unique keyed minimum.','A fork must leave the centered window before a shared content-defined anchor occurs, suppressing immediate reentry.',True,'Finite-context banks CH8 select readers every tick; this uses a centered syncmer to reset persistent deck state.',3,3),
('SD2',2,'Two minimizer windows of lengths seven and eleven must agree on the same anchor before a reset.','Agreement requires both windows to clear old fork data; overlapping renewal scales can spread late healing.',True,'Not two nilpotent registers SD: this intersects relative-order anchor decisions rather than reader outputs.',2,3),
('RA',2,'Repair only the card arc named by the lexical rank of the latest completed three-token suffix among the last eight suffixes.','Once old suffixes age out, common rank decisions restore common arcs at a roughly stationary rate.',True,'SW4 rotates positions; this is content-rank-directed sparse restoration, no fixed cyclic scan.',2,3),
('EB',3,'Each decoded class deposits a disturbance into a three-stage conveyor, and repairs occur only when the third basin overflows.','Serial basin filling induces a delayed, initially increasing release distribution rather than exponential repair.',True,'CB is one integer workload hitting zero; this is a serial overflow cascade with ordered repair outputs.',3,3),
('AV',3,'A deck arc repair threshold decreases only after two quiet decoded classes separated by a busy class.','The three-event quiet/busy/quiet history suppresses immediate healing and can create a broader late plateau.',True,'No matching two-quiet avalanche threshold in ledger; MH inhibits readers rather than repair eligibility.',2,2),
('FR',3,'A repair front advances only when a previously unvisited decoded class occurs since the last front step.','Coupon waiting times grow across a sweep, increasing delayed repair mass and spreading return opportunities.',True,'SW4 has constant four-site movement; this has novelty-triggered increasing waiting times.',3,3),
('SB',3,'Two decks exchange a buried card stratum only after the same decoded class returns with age in 8..24.','The minimum burial age forbids early exchange, while many aged classes can give a flat late service rate.',True,'TI interleaves decks; this transfers an age-eligible stratum between coupled states.',2,3),
('WD',4,'Freeze a read berth after use until two other berths from different keyed wake classes have emitted.','Two distinct intervening classes enforce a staged clearance delay, restoring a later return floor.',True,'TL has a fixed-time lease; this requires two different clearance classes rather than four elapsed ticks.',3,3),
('SR2',4,'A deck restart needs a decoded approach token, eight elapsed ticks, then a decoded landing token.','The armed timer forbids short reset paths and opens a flat landing hazard after the delay.',True,'QA fixed triple lacks a separate armed clock and lower-bounded completion gap.',3,3),
('PG',4,'Alternate two permanent decks on a fixed period and copy one deck into the other at every rendezvous.','Periodic copying could create rising reentry near a rendezvous but risks a lag comb.',False,'Extension of TI/PR periodic interleave and partial resync; no new abstract claim.',4,2),
('FE',4,'A twenty-token shift register deterministically forgets all older plaintext.','A hard expiry raises late reentry after the horizon.',False,'Exact conceptual repeat of LD20/EX16/finite-context families; reject without execution.',5,1),
]
ideas=[]
for id,ri,mechanism,pred,new,overlap,c,p in data:ideas.append(dict(id=id,persona=roles[ri],mechanism=mechanism,lag_prediction=pred,new_scoped=new,overlap=overlap,cheapness=c,plausibility=p,product=c*p))
rank=sorted(ideas,key=lambda x:(-x['product'],data.index(next(r for r in data if r[0]==x['id']))))
assert [x['id'] for x in rank[:4]]==['ER3','VR','WH2','MIN8']
# Read the full exact allowlisted ledgers; retain hashes and relevant mechanism rows.
text=(ROOT/'notes/IDEAS.md').read_text();mp=json.loads((ROOT/'data/research-map.json').read_text())
terms=['IM13-','IM11-','IM10-','IM9-','M11','reset','synchron','healing','finite-context']
prior=[dict(line=i+1,text=s) for i,s in enumerate(text.splitlines()) if s.startswith('|') and any(t.lower() in s.lower() for t in terms)]
# Map inventory is extracted from the complete parsed map, never from Eye arrays.
nodes=[]
def walk(v):
 if isinstance(v,dict):
  if 'title' in v:nodes.append({k:v[k] for k in ['id','title','status'] if k in v})
  for x in v.values():walk(x)
 elif isinstance(v,list):
  for x in v:walk(x)
walk(mp)
save('OVERLAP.json',dict(inputs=[pin(ROOT/'notes/IDEAS.md'),pin(ROOT/'data/research-map.json')],relevant_prior_rows=prior,map_inventory=nodes,rule='Scoped novelty against full current ledgers; no external historical-array inputs; no concurrent step164 outputs'))
z=dict(frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),personas=roles,ideas=ideas,new_count=sum(x['new_scoped'] for x in ideas),ranking=[x['id'] for x in rank],selected=[x['id'] for x in rank[:4]],ranking_rule='descending subjective cheapness times plausibility; stable catalog-order ties',implementation_not_started=True,scoped_novelty_only=True)
save('CATALOG.json',z);(OUT/'CATALOG.sha256').write_text(pin(OUT/'CATALOG.json')['sha256']+'\n');clock('Stage1 20 ideas ranking frozen checkpoint; top4 ER3 VR WH2 MIN8')
