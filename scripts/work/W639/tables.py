from pathlib import Path
import csv,re
from itertools import groupby
o=Path("results/work/W639")
s=Path("notes/work/WORK_W639.md").read_text().splitlines()
def table(p):
 return list(csv.reader((o/(p+'.tsv')).open(),delimiter='\t'))[1:]
def get(x):
 return [k.strip() for k in x.strip('|').split('|')]
blocks=[[get(row) for row in rows][2:] for group,rows in groupby(s,lambda line:line.startswith('|')) if group]
print('Rows per table',list(map(len,blocks)))
seq='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
for l,a,normal,aligned in blocks[0]:
 for i,j in enumerate((normal,aligned)):
  assert [r[6] for r in table('screen') if r[:2]==[l,a] and r[3]==str(i)]==j.split()
for f,r in [('erase',1),('wordloss',3)]:
 for l,*data in blocks[r]:
  for a,row in zip('IFif',data):
   assert [sum(int(u[5]) for u in table(f+l) if u[1]==a and u[3]==str(j)) for j in (0,1)]==[int(k) for k in row.split(' / ')]
for mode,row in zip(('pair','type','occ','choice'),blocks[2]):
 for k,cell in enumerate(row[1:]):
  h=[int(u[6]) for u in table('words') if u[0]=='EN' and u[2:5]==[mode,str(k//2),str(k%2)]]
  assert cell==f'{sum(h):,} ({sum(v>0 for v in h)})',(mode,k,cell,h)
for l,*data in blocks[4]:
 assert [u[4] for u in table('lengths') if u[0]==l]==data
for d,*data in blocks[5]:
 for i,row in enumerate(data):
  assert [u[4] for u in table('closure') if u[:3]==[str(1<<i),d,'29']]==[row]
for name,*data in blocks[6]:
 for i,c in enumerate(data):
  assert [u[3]+'/'+u[2] for u in table('damage'+'IF'[i%2]) if u[:2]==[name,('erase','gap')[i//2]]]==[c]
for l,k,*data in blocks[7]:
 assert [u[4] for u in table('breaks'+l) if u[3]==k]==data
for desc,*data in blocks[8]:
 assert [u[3] for u in table('reorder') if u[0]==desc[0]]==data
for tag,*data in blocks[9]:
 assert [u[4] for u in table('transposition') if u[:2]==tag.split()]==data
print('All displayed cells match receipts.')
