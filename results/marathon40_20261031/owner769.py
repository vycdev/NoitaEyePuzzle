print('769_OWNER_COUNTS_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base769 import *
clock('saved_owner_audit_start');counts=read(D/'SAVED_COUNTS.json');expected={'K0_W1':[4096,813,30,28,1,11,48],'K0_F1':[4096,773,11,10,2,6,37],'K0_W2':[4096,499,18,14,0,14,66],'R_6_3_W2':[4096,277,18,10,4,4,56],'R_6_3_W1':[2048,228,9,5,2,3,40],'R_6_3_F1':[2048,237,4,3,1,1,31],'TWIN41_W2':[2048,147,5,4,3,3,52]};checks=[]
for a,e in expected.items():
 c=counts['766'][a];actual=[c['n'],c['RUN5'],c['FS5'],c['NOBIN5F'],c['CM5F'],c['median_bin1_RUN5'],c['median_S2_RUN5']];checks.append(dict(scope='766',id=a,expected=e,actual=actual,status='CONFIRMED'if e==actual else'CORRECTED'))
for a,small,under,mid,high in[('R_6_3_W2',1583,1298,11,266),('K0_W1',957,143,0,813)]:
 c=counts['766'][a];x=[c['small5'],c['n5_under4'],c['n5_12_15'],c['n5_ge16']];e=[small,under,mid,high];checks.append(dict(scope='766_bimodality',id=a,expected=e,actual=x,status='CONFIRMED'if x==e else'CORRECTED'))
history=[]
for step,n,r5 in[(752,2048,3),(759,1536,3),(763,3072,10),(766,4096,4)]:
 cells=counts[str(step)];arms=[a for a in cells if a in['R_6_3','R_6_3_w2','R_6_3_W2']];assert len(arms)==1,(step,arms);c=cells[arms[0]];actual=[c['n'],sum(x>=16 for x in c['CM5_n5'])];e=[n,r5];history.append(dict(step=step,arm=arms[0],expected=e,actual=actual,status='CONFIRMED'if e==actual else'CORRECTED'))
ks=[]
for step in[752,759,763,766]:
 cells=counts[str(step)];a=next(a for a in cells if a in['K0','K0_w2','K0_W2']);c=cells[a];ks.append(dict(step=step,n=c['n'],CM5_n5_ge16=sum(x>=16 for x in c['CM5_n5'])))
rs=[augment(r)for r in rows(P766/'generated/main/rows.jsonl')if not r['control']];cut_tables={};fsfail={}
for a in sorted({r['id']for r in rs}):
 z=[r for r in rs if r['id']==a];fs=[r for r in z if r['FS5']];fsfail[a]=dict(n=len(fs),bin1_fails=sum(not r['gates']['bin1']for r in fs))
 cut_tables[a]={str(k):dict(RUN5=sum(r['largest']<=5 and r['n5']>=k for r in z),FS5=sum(r['largest']<=5 and r['n5']>=k and r['joint']and r['gates']['S2_band']for r in z),CM5F=sum(r['CM5']and r['n5']>=k for r in z),NOBIN5F=sum(r['NOBIN']and r['largest']<=5 and r['n5']>=k for r in z))for k in[8,12,16]}
actual=fsfail['K0_W1'];checks.append(dict(scope='K0W1_FS5_bin1',expected=dict(n=30,bin1_fails=28),actual=actual,status='CONFIRMED'if actual==dict(n=30,bin1_fails=28)else'CORRECTED'))
pair=read(D/'SAVED_PAIRED.json');pc=[]
for a,b,f,e in[('K0_W1','R_6_3_W2','RUN5',[763,227]),('K0_W1','R_6_3_W2','FS5',[30,18]),('K0_W1','R_6_3_W2','NOBIN5F',[28,10]),('K0_W1','R_6_3_W2','CM5F',[1,4]),('K0_W1','R_6_3_W2','bin1',[137,2655]),('TWIN41_W2','R_6_3_W2','CM',[48,27]),('TWIN41_W2','R_6_3_W2','CM5',[9,4])]:
 p=pair[a+':'+b][f];x=[p['n10'],p['n01']];pc.append(dict(pair=a+':'+b,field=f,expected=e,actual=x,p=p['p_R'],status='CONFIRMED'if x==e else'CORRECTED'))
assert sorted(counts['766']['R_6_3_W2']['CM5_n5'])==[0]*6+[2,16,17,18,20]
assert counts['766']['K0_W1']['CM5_n5']==[22]
assert sorted(counts['766']['K0_F1']['CM5_n5'])==[18,21]
save('OWNER_COUNTS_CHECK.json',dict(checks=checks,historical=history,K0_historical=ks,historical_R6_total=sum(x['actual'][1]for x in history),historical_n=sum(x['actual'][0]for x in history),paired=pc,all_confirmed=all(x['status']=='CONFIRMED'for x in checks+history+pc),exposed_posthoc=True,timing='LATE_DESCRIPTIVE: owner assertions and companion cuts after the Stage3 stop; zero verdict weight'));save('SAVED_RUN_CUTS.json',dict(status='DESCRIPTIVE_ZERO_WEIGHT',cuts=cut_tables,FS5_bin1_failure=fsfail));clock('saved_owner_audit_complete',all_confirmed=all(x['status']=='CONFIRMED'for x in checks+history+pc))
