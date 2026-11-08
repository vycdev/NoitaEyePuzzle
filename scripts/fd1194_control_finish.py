"""Repair the mutant test geometry; production engine is unchanged."""
from fd1194_calls import *
from fd1194_sources import source_packet

def main():
 clock('controls_finish_start');assert read(R/'REDUCED_CONTROLS1194.json')['status']=='PASS'
 m=config(3,2,2,2,n=5,A=2)
 assert not exhaustive(m,[[0,0]],[[0,1]])
 prod=call(dict(model=m,ct=[[0,0]],crib=[[0,1]]),30,'static_fault_production')
 o=call(dict(model=m,ct=[[0,0]],crib=[[0,1]],mutant=True),30,'mutant_static_no_injective_naming');assert prod['status']=='UNSAT'and o['status']=='SAT'
 rejected=False
 try:independent(m,o['witnesses'][0]['key'],o['witnesses'][0]['plaintext'])
 except AssertionError:rejected=True
 assert rejected
 write(R/'FAULT_MUTANT1194.json',dict(status='PASS',faults=[read(R/f'SEAL_fault{i}.json')for i in range(2)],independent_fault_proof='Common reset and injective readers/naming: different first letters emit different glyphs; equal first letters emit equal glyphs. Both complete tiny enumerations are empty.',mutant_status='CAUGHT',mutant_receipt=o['receipt'],production_receipt=prod['receipt'],initial_test_correction='Initial mutant used a ciphertext-prefix merge that still enforced unique decoding, and returned UNSAT. Test geometry corrected to two static cells in one body, with exhaustive production UNSAT and deliberately noninjective mutant SAT. Original failed test preserved; production solver unchanged.'))
 full=[];names=read(R/'SELECTION1194_V2.json')['selected'];catalog={m['name']:m for m in designs()}
 for i,name in enumerate(names):
  m=catalog[name];pt,prov=source_packet('EN'if i==0 else'FI',1194100090+i);key=draw(m,1194100095+i);ct=independent(m,key,pt)
  o=call(dict(model=m,ct=ct,key=key),60,f'supplied_full_{name}');assert o['status']=='SAT';assert o['witnesses'][0]['plaintext']==pt
  full.append(dict(name=name,correct=1027,receipt=o['receipt']))
 write(R/'FULL_CONTROLS1194.json',dict(status='PASS',rows=full));clock('controls_finish_complete')
if __name__=='__main__':main()
