"""Hand-enumerated 189-feature carrier, each expected value explicit."""
import json
from fractions import Fraction as Q
from pathlib import Path
from partial import extract_pts,extract_card
from detector import detect
L=(98,102,117,101,136,123,118,119,113);O=(24,24,24,5,9,5,20,20,20)
S=[[0]*n for n in L]; suffix=[n-o for n,o in zip(L,O)]
v,_=extract_pts(S);c,_=extract_card(S,detected=detect(S));v.update(c)
names=json.loads((Path(__file__).parent/'DEFINITION_FREEZE.json').read_text())['names']; assert len(names)==len(set(names))==189 and set(v)==set(names)
e={name:Q(0) for name in names}
e['S.recurrence_bin0']=Q(1)
for k in range(1,17):e[f'S.lag{k}']=Q(1)
for k in (4,8,16,32):e[f'S.distinct{k}_mean']=Q(1,k)
for k in (2,3):
 windows=[n-k+1 for n in suffix];total=sum(windows);e[f'S.ngram{k}_excess']=Q(total-9,total);e[f'S.ngram{k}_paircount']=sum(n*(n-1)//2 for n in windows)
contexts=sum((n-3)*(n-4)//2 for n in suffix)
e['S.context3_opportunities']=e['S.context3_consistent_pairs']=contexts;e['S.context3_consistency']=e['S.context3_has_opportunity']=Q(1)
e['S.label_count_bin0']=Q(82,83);e['S.label_count_bin7']=Q(1,83);e['S.collision']=Q(1)
e['C.EW_b']=1
e['C.flatness']=82*sum(L);e['C.b']=e['C.bc']=82*sum(suffix)
for name in names:
 assert v[name]==e[name],(name,v[name],e[name])
print('all 189 names and exact all-equal values pass')
