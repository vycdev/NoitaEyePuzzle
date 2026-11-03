from m66_968_common import *
import m66_968_models as M
import m66_968_nearest as OLD
from m66_968_source import fetch,packet
PERSONAS=['1920s field-cipher clerk','puzzle-box mechanic','demoscene coder','bell-ringing composer']
NAMES=['ragged-column route cycle','packet reversal and cut','Gray-route conjugated cycle','Josephus route cycle','seven-bin stable route','hinged double reversal','alternating bells and cut','uneven in-riffle']
NEAR=['AL','TR','HE','WH','VI','PF','BR','JE']
BOOKS={'SCREEN':[20001,20002],'PILOT':[20003,20004],'GATE':[20005,20007,20008,20010]}
def cycles(P):
 seen=set();v=[]
 for i in range(83):
  if i in seen:continue
  x=i;n=0
  while x not in seen:seen.add(x);n+=1;x=P[x]
  v.append(n)
 return sorted(v)
def main():
 clock('stage1_before')
 inv=read(ROOT/'results/depth_target_966_20261103/HISTORICAL_INVENTORY.json')
 oldsrc=read(ROOT/'results/marathon65_20261103/SOURCES.json');excluded=set(oldsrc['excluded'])|{r['book']for r in oldsrc['books']}|{102,108,111,119,123,128}
 assert not excluded.intersection(sum(BOOKS.values(),[]))
 records=[fetch(b)for b in sum(BOOKS.values(),[])];write(R/'SOURCES.json',dict(books=records,phases=BOOKS,excluded=sorted(excluded),gate_disjoint_known_prior=True,source_scope='New public-book IDs; M65 inherited exclusions plus966.967 unpublished source inventory unavailable under forbidden-path rule; no967 paths touched. Fresh high-numbered gate IDs frozen before pilot; if967 disjointness cannot be established from published note/ledger before gate, defer gates rather than claim it.'))
 proposals=[];screen=[]
 for j,m in enumerate(M.IDS):
  k=M.drawkey(968010000+j);src=packet(m,BOOKS['SCREEN'][j%2],968020000+j);ct=M.encode(m,k,src['plaintext']);validate_framing(ct)
  assert M.decode(m,k,ct)==src['plaintext']and M.physical_encrypt(m,k,src['plaintext'])==ct
  no_double=all(a!=b for row in ct for a,b in zip(row,row[1:]));labels=len(set(flatten(ct)))
  pairs=src['pairs'];iso=sum(pattern(ct[b][s:s+n])==pattern(ct[c][t:t+n])for b,s,c,t,n in pairs)
  # Full action generator graph, ignoring emitted-reader restriction, and fresh random
  # input emissions provide separate reachability evidence.
  emitted=set();rng=random.Random(968030000+j)
  for rep in range(4):emitted.update(M.encode(m,k,[''.join(rng.choice(ABC)for _ in range(4096))])[0])
  P=[M.action(m,a,k[3+a%4])for a in range(27)];signature=sorted([cycles(p)for p in P])
  nearest=NEAR[j];prior=[sorted([cycles(OLD.action(nearest,d,a))for a in range(27)])for d in range(3)]
  witness=all(signature!=p for p in prior)
  assert witness,('NEED_INEQUIVALENCE_WITNESS',m,nearest)
  # Initial naming at this legal key is absent from ALL old two-symbol rotated decks.
  dd=M.deck(k);naming_new=not any(dd==OLD.deck(u,v)[q:]+OLD.deck(u,v)[:q]for u in range(27)for v in range(27)for q in range(83))
  ok=no_double and len(emitted)==83 and iso==18 and naming_new and witness
  prior_text='Three contiguous label blocks of28,28,27 have independent cyclic naming shifts. A first-seen label binds only its block shift; its28or27possibilities are tested by reader legality, not assigned a free name. Later first labels and returns in that block must use exactly the same shift. Four independent A27 keyword symbols then generate all27letter actions via w[a mod4]. This broadens the naming domain to21168structured bijections, while returns and reused keyword coordinates still couple all bodies. Broad support is a design aim, tested on fresh plants/nulls, not a guaranteed Eye depth gain.'
  proposals.append(dict(machine=m,persona=PERSONAS[j//2],description=NAMES[j],status='SCREEN_PASSES'if ok else'MECH_INCOMPATIBLE',novelty='NEW',novelty_scope='New structured naming plus action recipe absent from68machine inventory, ledger/research-map text review; not a claim of historical cryptographic originality.',nearest='M64_'+nearest,key_domain=DOM,key_count=DOMAIN,key_bits=math.log2(DOMAIN),price='3 independent block shifts28*28*27, four independent A27keyword symbols27^4; no key part, menu choice, seed, affine parameter or initial state is fitted for free. Conditional per-machine price; eight-machine menu costs+3bits if pooled.',prior=prior_text,encoder='Reset deck D0 perbody. Emit D[3*a], then Dnew[i]=D[T_a((i+1)mod83)]. T_a separately permutes BANK={0,3,..78} and its56site complement using exact rankperm source. Keyword coordinate a mod4. No delays/history/score.',no_doubles_proof='For any action and reader site3b, T_a(3b+1) is outside BANK; previous emitted face at3a is absent from next reader bank.',isomorph_proof='Common plaintext substring gives identical site trajectory from its start; distinct start decks differ by one fixed label bijection, preserving equality pattern exactly.',nearest_witness=dict(key=k,action_cycle_multiset=signature,nearest_cycle_multisets=prior,none_equal=witness,reason='Cycle types of the27named actions are invariant under slot conjugacy and letter renaming; this legal new-key signature is absent at all3nearest action settings.',new_naming_not_in_60507_prior_initial_decks=naming_new)))
  write(G/'inputs'/f'SCREEN_{m}.json',dict(model=m,ciphertext=ct));write(G/'answers'/f'SCREEN_{m}.json',dict(key=k,source=src))
  screen.append(dict(machine=m,label='SCREEN_PASSES'if ok else'MECH_INCOMPATIBLE',adjacent_doubles=not no_double,labels_in_map_plant=labels,labels_in_fresh_reach_probe=len(emitted),shifted_pairs_preserved=iso,roundtrip=True,inequivalence=witness,naming_new=naming_new,first28_novelty=[len(set(row[:28]))for row in ct]))
 write(R/'SCREEN.json',dict(rows=screen,synthetic_only=True,no_anatomy_design_gate=True,source_sha256=sha(R/'SOURCES.json')))
 protocol=dict(proposals=proposals,proposal_count=8,new_count=8,inventory_count=len(inv['rows']),inventory_sha256=sha(ROOT/'results/depth_target_966_20261103/HISTORICAL_INVENTORY.json'),stage1_before_engine=True,key_domain=DOM,bits=math.log2(DOMAIN),pilot=dict(plants=2,nulls=2,per_call_cap_seconds=45,forecast_rule='2*max measured complete plant/null joint-search nodes divided by min measured joint-search nodes/sec; must be<600seconds. Include measured setup separately. An incomplete45s census is SEARCH_TOO_SLOW/UNKNOWN, never empty.',loose_rule='>30distinct legal plant texts',pass_rule='Both selected texts exact or certified equivalent, every key reencryption; unique text must be exact. Both null censuses exhaustive and0legal. All7parts unknown. No language selection.',selection='numeric lexicographically smallest complete legal paid key',output_capacity=10000),gate=dict(plants=4,nulls=4,seconds_per_census=600,budget_stage_seconds=3600,total_stage_minutes=[10,45,60,60,40,25],rule='>=3/4at98%+certified equivalence, unique exact, all nulls exhaustive0legal; caps fail; all outputs sealed before grade'),seeds='9680xxxxx screen;9681xxxxx engine;9682xxxxx pilot;9683xxxxx gate. Eye-parent968900000+4j+i,report968910000+100j+i.',engine='Reader-driven lazy binding, key coordinate only at first dependency. Body resets, all-domain weighted partition accounting. Tiny brute-force exact key/text/depth checks each machine;6faults.',freeze_sources={str(p.relative_to(ROOT)):sha(p)for p in [ROOT/'scripts/m66_968_models.py',ROOT/'scripts/m66_968_source.py',ROOT/'scripts/m66_968_nearest.py',ROOT/'scripts/m66_968_propose.py']})
 write(R/'PROPOSALS.json',protocol);clock('stage1_checkpoint',proposals=8,new=8,screen_passes=sum(r['label']=='SCREEN_PASSES'for r in screen))
if __name__=='__main__':stage('stage1',main)
