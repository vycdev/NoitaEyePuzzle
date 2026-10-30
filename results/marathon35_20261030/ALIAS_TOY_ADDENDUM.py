"""Supplemental delivery enumeration of the definitional modular-digit alias.
Not represented as a pre-group control; it does not affect menu/science.
"""
from common710 import *
rows=[]
for n in (7,11,83):
 count=0
 for state in range(n):
  for step in range(n):
   raw=(state+step)%n
   digits=(raw//25,(raw//5)%5,raw%5)
   packed=25*digits[0]+5*digits[1]+digits[2]
   assert packed==(state+step)%n
   count+=1
 rows.append(dict(prime=n,all_state_step_pairs=count,packed_modular_alias=True))
save('ALIAS_TOY_ADDENDUM.json',dict(status='PASS',scope='Supplemental delivery check of a definitional identity already proved in Stage2; not claimed pre-group or used to qualify an arm.',rows=rows))
