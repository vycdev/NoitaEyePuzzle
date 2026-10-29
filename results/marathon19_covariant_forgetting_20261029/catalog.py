from common import *
import re
P=['Braille refresh-cell engineer','Herbarium accession conservator','Avalanche beacon protocol designer','Pottery kiln glaze controller']
definitions=[
('LF4',0,True,'UPDATED Latin FIFO: emit at reader sum(previous3)-a modulo A; append a, retaining3. The equivalent UPDATED4 tuple offset has last coefficient -2.','IM18-FA16: affine FIFO loses core; here a Latin current-input map retains clean TC8. M7-G01 Latin transducer has no merging FIFO.', '3*ceil(log2(A+1))'),
('GC4',0,True,'UPDATED class FIFO: previous3 input-class bits plus candidate class choose one swap within that class of readers; disjoint class supports make the complete bank injective.','IM18-RA12 dense hash charts destroy floors; 281 injective tuple labels do not supply a83-site read chart.', '3'),
('AG8',1,True,'Agreement overwrite: a finite held reader tape is overwritten by a only on two consecutive equal decoded inputs; the last input is also retained.','IM18-RA12 uses unconditional12-letter expiry; IM15-VR majority replacement was already proposed, so no majority novelty is claimed.', '2*ceil(log2(A+1))'),
('SH8',1,True,'Shrinking touch set: eight-letter sparse chart omits its whole final constant-letter run; every additional agreeing repeat removes one more active tape.','SD283-K1W8 fixed support products failed pilot; IM18-BK staged word-category backoff was unrun and is acknowledged.', '8*ceil(log2(A+1))'),
('RS8',2,False,'Sentinel flush: the8-letter sparse chart queue is cleared after the keyed sentinel; chart is discarded before persistent update.','SD283-K1W8 plus IM18-PS word-end reset: explicit sentinel extension of previously proposed reset principle.', '8*ceil(log2(A+1))'),
('DS8',2,True,'Dual reader splice: two4-letter sparse buffers update each tick; two distinct sentinels select one buffer and erase the other. Only the read chart is spliced.','IM18-RA12 is one chart; IM14-SB age-eligible deck strata exchange was unrun and does not erase a reader buffer.', '8*ceil(log2(A+1))+1'),
('CT5',3,False,'Contracting register: q <- min(31,floor(q/2)+rank(a)%16); one keyed sparse read swap is selected by q.','IM18-RA12 is closed; IM18-CT explicitly proposed this contraction; now implemented only as a read register, no new contraction credit.', '5'),
('ME4',3,True,'Meet-lattice erosion:4-bit register meets a keyed three-bit mask each input; sentinel renews all4 bits; active bits select sparse reader swaps.','IM18-RA12 forgets by FIFO; IM14-QC quorum and IM11-MW voting do not use a renewing Boolean meet semilattice.', '4'),
('CY4',2,True,'Synchronizing automaton: a keyed binary class cycles four states or merges3 into0, with no single reset letter; a multi-letter word aligns the read swap state.','IM18-RA12 is closed; IM18-PG prefix repair was unrun, whereas this explicit automaton has an exhaustive synchronizing-word certificate.', '2'),
('MJ8',1,False,'Majority frame: last8 keyed binary classes choose one of two sparse read swaps, with identity on a tied vote.','IM18-RA12 closed; IM15-VR and IM11-MW explicitly proposed majority/replacement; this is a TC8 read-only lift, no new majority credit.', '8*ceil(log2(A+1))'),
('BP4',0,False,'Bit-plane eraser: q <- ((q<<1) XOR rank(a)) AND15; a sparse read swap indexed by q, with exactly4-tick loss of old state.','IM18-RA12 closed; IM18-NH and IM11-LD20 already proposed nilpotent forgetting. The short read-only lift is an extension.', '4'),
('MA8',3,False,'Minimum frame: retain8 letters and select the one with minimum keyed rank, then read through its single sparse tape.','IM14-MIN8 closed deck reset; IM14-SD2 and IM18-BK already propose content windows. This is a sparse persistent-core read lift.', '8*ceil(log2(A+1))')]
def main():
 # Exact allowlisted reports complement the inherited1..16 excluded-persona inventory.
 previous=read_prior=json.loads((ROOT/'results/marathon17_20261029/CATALOG.json').read_text())
 old=previous.get('personas',[])+previous.get('excluded_personas',[])+json.loads((PRIOR/'CATALOG.json').read_text())['personas']
 for p in P:assert p.lower() not in [x.lower() for x in old]
 inputs=['notes/IDEAS.md','data/research-map.json','notes/ISOMORPH_PRESERVATION_THEORY_20261029.md','notes/SPARSE_DELAY_CHART_20261029.md','notes/MARATHON18_LATE_RESYNC_20261029.md','notes/FINITE_MEMORY_MASK_ENUMERATION_20261029.md']
 text='\n'.join((ROOT/p).read_text() for p in inputs)
 scans={t:sum(t.lower() in line.lower() for line in text.splitlines()) for t in ['Latin','majority','semilattice','synchronizing automaton','shrinking','agreement overwrite','dual reader','UPDATED','nilpotent','minimizer']}
 ideas=[]
 for id,p,new,definition,prior,state in definitions:
  extra={}
  for A in [27,30]:
   M=math.comb(41,2)-math.comb(41-A,2)
   # Dense positional arrays: deck,S,actions,read,F; no entropy or identifiability claim.
   base=7*(83+83+83*A+A+41)
   tape=32*math.ceil(math.log2(M));order=math.ceil(math.lgamma(A+1)/math.log(2))
   if id=='LF4':added=0
   elif id=='GC4':added=order
   else:added=tape+order
   aux=eval(state,{'ceil':math.ceil,'log2':math.log2,'A':A})
   extra[str(A)]=dict(persistent_mutable_deck=581,previous_output=7,auxiliary_state=aux,total_mutable_state=588+aux,base_key_array_upper_bound=base,added_key_index_upper_bound=added,total_key_upper_bound=base+added)
  ideas.append(dict(id=id,persona=P[p],scoped_new=new,definition=definition,nearest_closed_row=prior,covariance='If reader registers agree and previous faces are related by sigma, E=sigma D persists under common semantic right actions, the same positional read frame and equivariant exclusion. Before merge require the exact live-injection condition; no unconditional short-span retention claim.',resync='Full persistent decks never merge from an unequal deck pair; conditional read-side alignment occurs under a common synchronizing input word and compatible/invisible persistent discrepancy.',bits=extra))
 save('CATALOG.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),personas=P,previous_persona_count=len(old),total=len(ideas),scoped_new=sum(a['scoped_new'] for a in ideas),ideas=ideas,bits_definition='Mechanical storage bounds, not key entropy or recovered information. Persistent mutable deck is83 seven-bit cells; previous output seven bits; auxiliary adds capped raw registers. Immutable base key explicitly stores deck,shuffle,actions,read,F; added key indices bound32 reader tapes plus alphabet order, with deterministic derived codes. GC4 stores only order; LF4 stores none. Redundant producer metadata is excluded.'))
 save('OVERLAP.json',dict(inputs=[pin(ROOT/p) for p in inputs],personas_checked_against=old,terms=scans,novelty_scope='Concrete read-only transition law relative to reviewed ledger and research map; not worldwide novelty. All nearest proposals and extensions retained.'))
 save('IDEA_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),pins=[pin(OUT/n) for n in ['CATALOG.json','OVERLAP.json','catalog.py','encoders.cjs']],before_toy_or_screen=True))
 clock('2 idea generation checkpoint')
if __name__=='__main__':main()
