"""Control the prefix scheduler and push the complete pre-Eye freeze."""
from pm1196_run import *
def main():
 clock('stage4_start')
 m=child(['clang++','-O3','-std=c++17',ROOT/'scripts/pm1196_frontier.cpp','-o',G/'pm1196_frontier'],120,'build_frontier',True);assert m['reason']=='EXIT'
 m=child(['scripts/pm1196_null.py','build'],120,'build_null_native');assert m['reason']=='EXIT'
 rows=[]
 for r in(3,6):
  a=read(G/f'answers/full_control_r{r}.json')
  for k in(49,98):
   ct=[row.copy()for row in a['ciphertext']];b,t=(0,k)if k<98 else(1,0);ct[b][t]=(ct[b][t]+1)%83
   s=dict(config=config(r),ct=ct,crib=a['plaintext'],supplied=a['key'],sigma=a['sigma'],tau=a['key']['tau'],engine='FRONT')
   o=call(s,30,f'frontier_fault_r{r}_{k}');check(o,config(r),ct);assert o['status']=='UNSAT'and o['first_death_cell']==k+1,(r,k,o)
   rows.append(dict(r=r,first_death=k+1,result=o,independent_proof='Complete key/naming/tau and current letters supplied; literal replay first differs exactly at this cell. All earlier cells have the original legal witness.'))
 write(R/'FRONTIER_CONTROLS1196.json',dict(status='PASS',rows=rows,rule='Full menu search for each chosen prefix. SAT gives literal legal prefix witness; only completed UNSAT sets upper bound. A capped probe changes only a temporary search ceiling.',scheduler='Start49 atmin(60s,total/2), grow2x after SAT, use bisection under UNSAT or capped computational ceiling; cap never proves UNSAT.'))
 # Synthetic parent control before any Eye bytes; identical seed replay.
 ip=G/'inputs/null_control.json';op=G/'outputs/null_control.json';a=read(G/'answers/full_control_r3.json');write(ip,dict(parent=a['ciphertext'],seed=1196010199))
 m=child(['scripts/pm1196_null.py',ip,op],60,'parent_null_control');assert m['reason']=='EXIT';nc=read(op);assert nc['status']=='PASS'and nc['seed_replayed'];write(R/'NULL_CONTROL1196.json',dict(status='PASS',certificate=nc['certificate'],output=pin(op)))
 gate=read(R/'OWNER_GATE1196.json');sel=read(R/'SELECTION1196.json');Rgate=gate.get('gate_authorizes_R',False);probe=read(R/'PROBE49_1196.json');route='ONE_GATED_R_DECODE'if Rgate else'EXACT_FIRST_DEATH_CENSUS'if probe['status']=='CERTIFIED49'else'SKIP_CENSUS_UNPOWERED49'
 old=read(ROOT/'results/coldecay_1186_20261108/FREEZE1186.json')
 # Only path/hash metadata here; do not open/stat/hash the Eye packet.
 packet_path=old['packet_path'];lane3=ROOT.parent/'NoitaEyePuzzle-lane3';source=str(lane3/'generated/cd1186/inputs/eye_cached.json')
 reserve=read(R/'RESERVATIONS1196.json');reserve['Eye_parent_nulls']=list(range(1196300000,1196300008));reserve['pre_Eye_extension']='Eight matched controls reserved before Eye access for the legality census.';write(R/'RESERVATIONS1196.json',reserve)
 f=dict(route=route,host=sel['selected']['r'],decode_engine=sel['engine'],census_engine='FRONT',gate=pin(R/'OWNER_GATE1196.json'),selection=pin(R/'SELECTION1196.json'),probe49=pin(R/'PROBE49_1196.json'),decoder_freeze=pin(R/'DECODER_FREEZE1196.json')if (R/'DECODER_FREEZE1196.json').exists()else None,code=[pin(p)for p in sorted((ROOT/'scripts').glob('pm1196_*'))],binaries=[pin(G/x)for x in('pm1196_solver','pm1196_baseline','pm1196_frontier','independent.dylib')],packet_source=source,packet_expected_sha256=SHA,packet_lengths=L,prior_all9_exposure='All nine public tree/mask/copied-span facts; 1186/1189 M1 profile and exposed first-death limits are already known. No held-out message or new independent cipher SIGNAL claim.',unexamined='Whether frozen gated R decoder returns a legal full Eye text, or exact M1 first-death relation against eight structural Eye-parent nulls.',recovery_cap=gate.get('cap_each',300),census_cap=120,census_controls=8,parent_seeds=list(range(1196300000,1196300008)),parent_law='1191/1192 strict4-cell block shuffle: freeze openings, E1/W1first49, detected isomorph spans and borders, exact body histograms; strict no doubles for Eye; >=30changed cells, noncommon-renaming;10000fixed attempts, seed replay.',decode_order=['null0','null1','null2','null3','Eye'],census_order=[f'null{i}'for i in range(8)]+['Eye'],rank_rule='Only exact one-based body-major first-death cells receive exact ranks. Also report all intervals and pairwise proved comparisons; capped points never set UNSAT bounds.',tail=dict(rung='R',cap_each=1800,workers=2,host=sel['selected']['r'],engine=sel['engine'],seeds_start=1196700000,languages='Alternate EN/FI pairs; fresh plants sealed before answers; no retroactive gate credit, no extra Eye run.',admission='Only full1800s calls finishing by deadline minus25min; stop when a full pair no longer fits. If both languages SAT, write REQUEST_DRAFT_1196 for a fresh frozen R gate, with no submission.'),Eye_bytes_read=False,freeze_before_any_Eye_bytes=True)
 write(R/'FREEZE1196.json',f);clock('stage4_complete',route=route);checkpoint('FREEZE1196 complete settings before any Eye bytes')
 head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();write(G/'pinned/FREEZE_COMMIT1196.json',dict(commit=head,freeze=pin(R/'FREEZE1196.json')))
if __name__=='__main__':main()
