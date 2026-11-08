"""Stronger C24-matched development nulls; no Eye or gate-seed access."""
from m103_1187_models import *
from m103_1187_certifier import certify
from concurrent.futures import ThreadPoolExecutor

def one(name):
 a=read(G/f'answers/dev_{name}.json');ip=G/f'inputs/c24null_build_{name}.json';op=G/f'outputs/c24null_build_{name}.json';write(ip,dict(parent=a['ciphertext'],seed=1187150001));cr=child('scripts/m103_1187_null_c24.py',[ip,op],30,'c24null_build_'+name);assert op.exists() and read(op)['status']=='PASS',cr;x=read(op);assert all(x['ciphertext'][b][:24]==a['ciphertext'][b][:24] for b in range(9));tag='c24null_decode_'+name;si=G/f'inputs/{tag}.json';so=G/f'outputs/{tag}.json';crib=[[v if t<24 else None for t,v in enumerate(row)] for row in a['plaintext']];write(si,dict(name=name,ct=x['ciphertext'],crib=crib,seconds=600,tag=tag));cc=child('scripts/m103_1187_engine.py',[si,so],608,tag);r=read(so) if so.exists() else dict(status='CAPPED');cert=certify(name,x['ciphertext'],r);return dict(name=name,seed=1187150001,status=r['status'],readable=cert['readable'],certification=cert,changes=x['changes'],all_C24_cells_unchanged=True,all_public_and_detected_blocks=True,seed_replayed=x['seed_replayed'],null=pin(op),output=pin(so) if so.exists() else None,cap=600)

def main():
 clock('stage2_stronger_crib_null_before');write(R/'NULL_C24_FREEZE1187.json',dict(before_generation=True,reason='Public-openinglocks donotnecessarilycoverall24providedplaintextcellsinshort-forkbodies. Strongercontrolsretainfirst24ciphercellseverybody,sotheentireauthorizedC24/C12/C8cribremainstrueunderoriginalkey. Originalnullrecordsarenotdiscarded.',new_law=pin('scripts/m103_1187_null_c24.py'),seed=1187150001,source='Samefrozendevelopmentparents,newreservednullseed;no gatecasesgenerated.',solver_cap=600,readability=pin(R/'READABILITY1187.json')));checkpoint('stage2 stronger crib-matched null law before fresh control generation')
 names=[x['name'] for x in read(R/'A2C1187.json') if x['verdict']=='PASS']
 with ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(one,names))
 write(R/'NULL_C24_CONTROLS1187.json',dict(rows=rows,readable=sum(r['readable'] for r in rows),equal600second_caps=True));clock('stage2_stronger_crib_null_complete');checkpoint('stage2 correctly matched C24 null results with every supplied crib cell retained')
if __name__=='__main__':main()
