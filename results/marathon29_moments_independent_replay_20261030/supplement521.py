"""Supplementary deterministic weighting and boundary controls."""
from fractions import Fraction as F
from consumer521 import summary
from model521 import IDS
books=[{'book':i,'language':'en' if i<3 else 'fi','pair_count':1 if i==0 else 1000} for i in range(9)]
curves={}
for n in IDS:
 for b in books:
  v=F(1,100) if b['book']==0 else F(3,100)
  curves[f'{n}:{b["book"]}']=[str(v)]*8
rows=summary(curves,books,True)
assert rows[IDS[0]]['en']['early']==F(7,300)
assert rows[IDS[0]]['balanced']['early']==F(2,75)
assert rows[IDS[0]]['en']['early']!=F(1+3000+3000,100*(1+1000+1000))
for early,late,expected in [(F(0),F(0),'FAIL'),(F(0),F(1,100),'PASS'),(F(1,20),F(3,40),'PASS'),(F(51,1000),F(1,10),'FAIL'),(F(1,25),F(59,1000),'FAIL')]:
 for b in books: curves[f'{IDS[0]}:{b["book"]}']=[str(early)]*4+[str(late)]*4
 row=summary(curves,books,True)[IDS[0]]['balanced'];assert row['status']==expected
 if early==0: assert row['ratio'] is None
print('PASS equal-book vs pair-pooled; zero/positive and threshold gate branches')
