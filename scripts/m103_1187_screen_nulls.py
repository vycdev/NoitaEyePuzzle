"""Matched block-preserving synthetic null applications for A3/A4."""
from m103_1187_models import *
from m103_1187_certifier import certify
from concurrent.futures import ThreadPoolExecutor

def one(name):
 a=read(G/f'answers/dev_{name}.json');ni=G/f'inputs/screennull_{name}.json';no=G/f'outputs/screennull_{name}.json';write(ni,dict(parent=a['ciphertext'],seed=1187150000));cr=child('scripts/m103_1187_null.py',[ni,no],30,'screennull_build_'+name);assert no.exists() and read(no)['status']=='PASS',cr;null=read(no);ct=null['ciphertext'];rows=[]
 for screen,crib,cap in [('A3',None,60),('A4',[[v if t<24 else None for t,v in enumerate(row)] for row in a['plaintext']],600)]:
  tag=f'screennull_{screen}_{name}';ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';write(ip,dict(name=name,ct=ct,crib=crib,seconds=cap,tag=tag));cc=child('scripts/m103_1187_engine.py',[ip,op],cap+8,tag);r=read(op) if op.exists() else dict(status='CAPPED');cert=certify(name,ct,r);rows.append(dict(screen=screen,status=r['status'],same_cap_as_positive=cap,readable=cert['readable'],certification=cert,output=pin(op) if op.exists() else None,interpretation='UNINFORMATIVE' if screen=='A3' and r['status']=='SAT' else 'UNINFORMATIVE_READABLE_NULL' if screen=='A4' and cert['readable'] else 'UNKNOWN_CAPPED' if r['status']=='CAPPED' else 'MATCHED_NULL_REJECTED' if r['status']=='UNSAT' else 'NO_READABLE_NULL'))
 return dict(name=name,seed=1187150000,block_preserving_null=pin(no),changes=null['changes'],checks=null['checks'],seed_replayed=null['seed_replayed'],rows=rows,scope='A3fullpointmatchednullapplication,notsubstitutefor16-stringmedian. EqualA4cap600,unchangedNH24. Sameproseparent,public/detectedblocksandhistogramsretained,nosolveroutcomeconditioning.')

def main():
 names=[r['name'] for r in read(R/'A2C1187.json') if r['verdict']=='PASS'];clock('stage2_matched_nulls_before');write(R/'SCREEN_NULL_FREEZE1187.json',dict(names=names,seed=1187150000,law=pin('scripts/m103_1187_null.py'),A3='Full1027unknownnamingpoint60s,nodecodeobjective;notamedianreplacement',A4='NH24same600sbudgetasplant,scoreisreportonly',before_generation=True,rule='AnyacceptednullscreenUNINFORMATIVE;CAPPEDunknown,notfavorableevidence.'));checkpoint('stage2 matched isomorph-preserving null screen application freeze')
 with ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(one,names))
 write(R/'SCREEN_NULLS1187.json',dict(rows=rows));clock('stage2_matched_nulls_complete');checkpoint('stage2 A3 and A4 matched block-preserving null screen results')
if __name__=='__main__':main()
