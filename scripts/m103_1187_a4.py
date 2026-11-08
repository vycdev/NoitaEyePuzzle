"""Naming-hidden development is separate from all fresh recovery gates."""
from m103_1187_models import *
from m103_1187_source import source_packet

def runone(name):
 clock('stage2_A4_design_before',design=name);seed=1187100000;pt,prov=source_packet('EN',seed);key=key_draw(name,seed);ct=encode(name,key,pt);assert physical(name,key,pt)==ct
 ap=G/f'answers/dev_{name}.json';write(ap,dict(name=name,seed=seed,plaintext=pt,key=key,ciphertext=ct,provenance=prov));tag='a4_'+name;ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';crib=[[a if t<24 else None for t,a in enumerate(row)] for row in pt]
 write(ip,dict(name=name,ct=ct,crib=crib,seconds=600,tag=tag));cr=child('scripts/m103_1187_engine.py',[ip,op],610,tag)
 rr=read(op) if op.exists() else dict(status='CAPPED',reason=cr['reason']);seal=pin(op) if op.exists() else None
 # Output hash is written before reading the separate evaluator answer object.
 write(R/f'A4_SEAL_{name}1187.json',dict(input=pin(ip),output=seal,answer=pin(ap),before_grading=True))
 answer=read(ap);correct=0;reenc=False
 if rr.get('witnesses'):
  w=rr['witnesses'][-1];correct=sum(a==b for a,b in zip(sum(w['plaintext'],[]),sum(answer['plaintext'],[])));reenc=physical(name,w['key'],w['plaintext'])==ct;assert reenc
 row=dict(name=name,seed=seed,status=rr['status'],correct=correct,threshold=1007,powered=correct>=1007 and reenc,seconds=rr.get('seconds'),input=pin(ip),output=seal,exact_reencryption=reenc,source='FrozensegmentedA27proseprior, notstructuralrootcolorings',score_guided=False)
 # The ambiguity test has its own300s budget; it does not tune the decoder.
 ai=G/f'inputs/alternative_{name}.json';ao=G/f'outputs/alternative_{name}.json';write(ai,dict(name=name,ct=ct,original=pt,seconds=300));ac=child('scripts/m103_1187_alternative.py',[ai,ao],310,'alternative_'+name)
 ar=read(ao) if ao.exists() else dict(status='CAPPED',reason=ac['reason']);row['alternative']=dict(status=ar['status'],changed_cells=ar.get('changed_cells'),seconds=ar.get('seconds'),output=pin(ao) if ao.exists() else None);row['identifiability']='UNIDENTIFIABLE' if ar['status']=='SAT' else 'NO_GT2PCT_ALTERNATIVE' if ar['status']=='UNSAT' else 'UNKNOWN_CAPPED'
 row['A4']='PASS' if row['powered'] and ar['status']=='UNSAT' else 'UNIDENTIFIABLE' if ar['status']=='SAT' else 'UNPOWERED' if not row['powered'] else 'UNRESOLVED_IDENTIFIABILITY'
 rp=R/f'A4_{name}1187.json';write(rp,row);clock('stage2_A4_design_complete',design=name,correct=correct,verdict=row['A4']);return row
if __name__=='__main__':runone(sys.argv[1])
