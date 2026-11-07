"""Freeze literal A27C12 menu and equal tree-shaped unigram decoys before Eye access."""
from tf1172_common import *
from tf1172_sources import tree_check,decoy_entry,TREE,FORMULAS,UNIGRAM,fork

def main():
 clock('stage3_menu_before')
 assert read(R/'REGRADE1169.json')['status']=='AGREES'
 assert read(R/'PREFILTER1172.json')['status']=='PASS'
 selection=read(G/'menu_selection.json');menu=selection['entries'];M=selection['M'];assert len(menu)==M and M<=4096
 rng=random.Random(1172500000);decoys=[dict(id=f'D{i:04d}',prefixes=decoy_entry(rng),provenance=dict(law='A27 unigram draws with sequential rejection of declared tree fork collisions',seed=1172500000,index=i))for i in range(M)]
 # The same random permutation treats both equal-sized banks identically.
 order=list(range(M));random.Random(1172500002).shuffle(order);menu=[menu[i]for i in order];decoys=[decoys[i]for i in order]
 all_menu=selection['all_entries'];null_indices=list(range(len(all_menu)));random.Random(1172300100).shuffle(null_indices)
 null_menu=[all_menu[null_indices[i%len(null_indices)]]for i in range(64)]
 checks=[tree_check(e['prefixes'])and len(e['prefixes'])==9 and all(len(x)==12 and set(x)<=set(ABC)for x in e['prefixes'])for e in menu+decoys+null_menu];assert all(checks)
 old=read(ROOT/'results/b2_eye_crib_20261102/MENU_COMPACT.json');witnesses=[]
 for t in old.get('templates',[]):
  w=t.get('witnesses',{}).get('27',{}).get('body_prefixes')
  if w:
   assert all(next((k for k,(a,b)in enumerate(zip(w[i],w[j]))if a!=b),min(len(w[i]),len(w[j])))==n for i,j,n in TREE);witnesses.append(t.get('id'))
 assert witnesses,'921 public tree receipts not found'
 gp=G/'menu';gp.mkdir(exist_ok=True);write(gp/'MENU.json',menu);write(gp/'DECOYS.json',decoys);write(gp/'NULL_MENU64.json',null_menu)
 # Compact ordered literals are reviewable in Git; detailed per-body provenance
 # stays in ignored bulk, committed by exact hash and source-regeneration command.
 compact=R/'MENU_LITERALS1172.json';compact.write_text(canon(dict(schema='Five ordered unique prefixes at bodies0,3,4,5,6; expand as0,0,0,1,2,3,4,4,4',menu=[[e['id'],[e['prefixes'][i]for i in (0,3,4,5,6)]]for e in menu],decoy=[[e['id'],[e['prefixes'][i]for i in (0,3,4,5,6)]]for e in decoys],null64=[[e['id'],[e['prefixes'][i]for i in (0,3,4,5,6)]]for e in null_menu]))+'\n')
 if compact.stat().st_size>1024**2:
  destination=gp/compact.name;destination.write_bytes(compact.read_bytes());compact.unlink();compact=destination
 write(R/'MENU1172.json',dict(M=M,A27='RUN',A30='UNRUN',menu=pin(gp/'MENU.json'),decoy=pin(gp/'DECOYS.json'),null_menu64=pin(gp/'NULL_MENU64.json'),ordered_literals=pin(compact),total_tree_entry_checks=len(checks),all36relations_per_entry=True,tree=TREE,tree921=pin(ROOT/'results/b2_eye_crib_20261102/MENU_COMPACT.json'),tree921_witnesses=witnesses,formula_pool=FORMULAS,unigram=UNIGRAM,decoy_seed=1172500000,equal_random_permutation_seed=1172500002,per_entry_provenance='Full ordered nine-body provenance is retained in MENU.json; no new Eye values enter menu construction.',source_books=read(R/'RESERVATIONS1172.json')['books']))
 code=['scripts/tf1172_reference.py','scripts/tf1172_named.py','scripts/tf1172_models.py','scripts/tf1172_prefilter.py','scripts/tf1172_eye.py','scripts/tf1172_stage3.py','scripts/tf1172_nulls.py','scripts/tf1172_run.py','scripts/tf1172_limit.py','scripts/tf1172_readability.py','scripts/m86_1084_nulls.py','scripts/rt1065_native.cpp','scripts/m74g_1014_v3.py']
 write(R/'FREEZE1172.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),model='TOFFOLI19/A27/19phases/triangular Boolean monomial maps+mod83 shift/fixed fifth-power bank/paid unknown shared83-label naming/public body charts after49/body reset',packet='933/959 public nine framed reset bodies, c0 dropped; exactly one original-source import',packet_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',known_all_nine_facts='Lengths, opening tree, E1/W1mask,83labels/no adjacent repeats and public copied-pattern facts already known; no held-out message9claim.',authorization='Regraded1169 weakerC12 opening-crib gate plus this literal menu; no ciphertext-only recovery credit.',reg=False if read(R/'REGRADE1169.json')['status']!='AGREES'else True,natural=read(R/'NATURAL_C12.json')['successes'],menu=pin(R/'MENU1172.json'),M=M,old_gate_supplied_cells=91,menu_supplied_cells=108,cap_seconds=600,supervisor_cap_seconds=600,inner_solver_seconds=590,horizons=True,prefilter='Exact phase-image bitset arc consistency and supplied-cell injective naming; PASS is unresolved, only proved UNSAT rejects. No language or source score affects legality.',schedule='Every ordered real entry, every ordered equal-sized decoy;64 frozen menu entries on each of2strict parent nulls, seeds1172300000/1. Each call durable/sealed; full SAT text reviewed before continuing. Empirical60minute primary forecast; no smaller replacement caps.',parent_null_seeds=list(range(1172300000,1172300004)),nulls_used=[1172300000,1172300001],readability='Every SAT decryption read in full after seal; A27v3 cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69 report-only. Readable text stops immediately with exact key and entry.',optional=dict(horizon=98,cap_seconds=300,inner_solver_seconds=290,raised_control_cap_seconds=450,order=['iid0','iid1','opening0','opening1','parent0','parent1','eye'],iid_seeds=[1172600000,1172600001],opening_seeds=[1172600100,1172600101],rule='Only when all7full caps plus closeout reserve fit; no crib, exact legality only; separate from menu counts.'),code=[pin(ROOT/p)for p in code],success='Full legal SAT key must independently re-encrypt all1027cells exactly. UNSAT is exact for this fixed model/entry only; CAPPED remains UNKNOWN. No language-score rescue.',freeze_requires_commit_and_push_before_eye=True))
 clock('stage3_menu_complete',M=M)
if __name__=='__main__':main()
