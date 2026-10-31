print('767_STUDY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common767 import *
def freeze():
 settings=[]
 def add(shape,Lq,B,e=0):
  lengths,copies=([28]*4,[3,3,3,4])if Lq==28 else([36]*3,[3,3,4])if Lq==36 else([44,44,28],[3,3,2])
  if shape=='OVERLAP':lengths=[Lq+24,Lq];copies=[3,5]
  hist=collections.Counter()
  for n,c in zip(lengths,copies):hist[c]+=n
  R0=sum(n*c for n,c in zip(lengths,copies));J0=sum(lengths)
  settings.append(dict(id=shape+(str(e)if e else'')+f'_L{Lq}_B{B}',shape=shape,L=Lq,B=B,e=e,h=4,lengths=lengths,copies=copies,prediction=dict(R_before_edits=R0,J_before_edits=J0,M_before_edits=R0-J0,histogram_before_edits={str(k):v for k,v in hist.items()},largest_before_edits=max(copies),five_tie_bins=[0,B/7,2*B/7,4*B/7,0],S2_K0=36*32/83+B*.6017828953477574,S2_R_6_3=36*32/83+B*.12905562262048473,ideal_maximal_equal_passages='Computed from exact edit coordinates on each source before any cipher draw',arithmetic_limits='Near edits split exact segments; union-find recount replaces pre-edit R/J. Relabelling restarts may be delayed after differences, so ideal literal-hit closures do not predict ciphertext restarts. Transfer rates from763 bin1 are only an extrapolation to later bins.')))
 for Lq in(28,36):
  for B in(140,210,280):add('WHOLE',Lq,B)
 add('WHOLE',44,210)
 for Lq in(36,44):
  for B in(140,210):add('NEAR_SUB',Lq,B,1)
 add('NEAR_SUB',44,210,2)
 for B in(140,210):add('NEAR_INDEL',44,B)
 for B in(140,210):add('OVERLAP',36,B)
 assert len(settings)==16
 save('SETTINGS.json',dict(settings=settings,post_hoc_choices=['edit shapes','largest<=5','block confinement','Lq 28/36/44','B140/210/280','h4','all targets and tolerances'],block_confinement='Chosen after exposed Eye within-block share1.0; public blocks only, no Eye positions or pair offsets enter source law',packing='Exact capacity allocation per body plus finite tile-partition DP. CAPACITY_INFEASIBLE is a mathematical budget failure, never rare-guard loss. Donor coordinates are hash-pinned public books. OVERLAP uses compatible windows at shift24 inside a contiguous span and a funded internal occurrence at lag40 in the longest public-block leaf.'))
 save('PROTOCOL.json',dict(start=START.isoformat(),hard_deadline=datetime.datetime.fromtimestamp(END,datetime.timezone.utc).isoformat(),reserve_seconds=1500,namespace=767000000,stages=[dict(stage=i,cap_minutes=n)for i,n in enumerate([20,15,35,25,75])],validation_minutes=20,source_audit_n=64,closure_screen_n=32,frontier_n=64,pilot_n=256,pilot_nulls=64,main_n=3072,main_nulls=1536,power_raise=[4096,2048],frontier_rank=['floors plus S2 band plus largest<=5 count','C55 count','abs(medianR-363)+abs(medianJ-111)','setting order'],eligibility='S2 pooled median45..95; ciphertext share largest<=5 >=.10; median R,J within15% of363,111',main_wait='Stage4 only after lane1 step766 commit is visible, or11:30UTC; no765/766 note/result content reads',frozen_labels=['FAILED_CONTROL','INCOMPLETE','NOT_BUILT','CLOSURE_UNREACHED','NO_ELIGIBLE_ARM','UNPOWERED','CLEAN_NULL_REACHES','CLEAN_SOURCE_CANDIDATE','CLEAN_SOURCE_PARTIAL','CLEAN_FLOOR_PRICE','CLEAN_NONE'],off_menu=['raw Eye','new machine','detector/CM/key-law changes','solver','Eye positions in source'],recovery_gate_unchanged=True))
def stage0():
 from audit767 import startup_pins,receipt_eye,saved_replay
 from controls767 import rehearsal,faults,law_controls,pipeline_control,power,ledger,seal
 clock('stage0_start');save('START.json',dict(start=START.isoformat(),deadline=datetime.datetime.fromtimestamp(END,datetime.timezone.utc).isoformat(),workers=1,numerical_threads=1,python='/Users/vycdev/eyeloop/venv/bin/python',bootstrap='results/key_selected_return_20261031/boot754.py',clock='UTC conservatively charged awake; never-sleeping Mac as supplied; no power/event logs'))
 if not(P/'REPAIRS.json').exists():save('REPAIRS.json',dict(pre_no_value=[],post_no_value=[],logic=[],formatting=[],bookkeeping=[]))
 startup_pins();freeze();native();receipt_eye();saved_replay();faults();rehearsal()
 with Node()as node:law_controls(node);pipeline_control(node);save('BOOK_PINS.json',dict(status='PASS',books=node.call(dict(mode='books'))))
 powered=power();s=ledger();s['powered']=powered;seal(s);save('CONTROL_CHECKLIST.json',dict(status='DONE',items=s['items'],descriptive_rule='Late or failed descriptive tables are LATE_DESCRIPTIVE, have no verdict role and cannot invalidate a cell.'))
 save('STAGE0_CHECKPOINT.json',dict(status='PASS',powered=powered,clock=clock('stage0_checkpoint')))
def stage1():
 from stages767 import stage1 as run
 native();run()
def stage2():
 from stages767 import source_audit,closure_screen
 source_audit();closure_screen()
def stage3():
 from campaign767 import frontier
 native();frontier()
def stage4():
 from campaign767 import main
 native();main()
def validate():
 from validate767 import run
 run()
if __name__=='__main__':globals()[sys.argv[1]]()
