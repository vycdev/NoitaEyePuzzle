"""Freeze exact correlated deck cells, using stable-rank word counts, no packets."""
from dnam961_common import *
from fractions import Fraction
import shutil

def main():
 clock('stage1_before');t=time.monotonic()
 assert not (R/'CELLS.json').exists()
 layoutsrc=(ROOT/'scripts/deck960_layouts.py').read_text().split('def freeze():')[0].replace('from deck960_common import *','from dnam961_common import *')
 (ROOT/'scripts/dnam961_layouts.py').write_text(layoutsrc)
 from dnam961_layouts import route,parameters
 ids=['ROW_MAJOR','COL5_WORD','REVERSE6','BOUST6','KEYCOL6','KEYWORD_FIRST','PILE_DEAL']
 rows=[];overlap={}
 for A in [30,27]:
  for name in ids:
   good=0;den=A**6*len(parameters(name));byrank=[]
   for ri,cols in enumerate(ROUTES):
    # Minimal representative with precisely this stable sort, including descents.
    w=[0]*6;v=0
    for d,j in enumerate(cols):
     if d and cols[d-1]>j:v+=1
     w[j]=v
    n=math.comb(A+5-v,6);base=[x for c in cols for x in range(c,83,6)];cnt=0
    for q in parameters(name):
     l=route(name,w,q);a=(l[1]-l[0])*pow((base[1]-base[0])%83,-1,83)%83;b=(l[0]-a*base[0])%83
     cnt+=bool(a and all(y==(a*x+b)%83 for x,y in zip(base,l)))
    good+=n*cnt
    if cnt:byrank.append([ri,n,cnt])
   frac=Fraction(good,den);overlap[f'{name}_A{A}']=dict(numerator=good,denominator=den,reduced=str(frac),fraction=float(frac),rank_contributions=byrank)
   for rule in RULES:rows.append(dict(cell=f'{rule}_{name}_A{A}',rule=rule,layout=name,A=A,label='ALREADY_SEARCHED'if good==den else'NEW',overlap_fraction=str(frac),overlap=float(frac),nominal_q=[list(q)for q in parameters(name)],whole_cell_searched_if_new=True))
 write(R/'OVERLAP.json',dict(method='L(p)=a R_w(p)+b for every p iff some base-family affine deck equals this deck at the SAME w; affine m,o factor cancels; word weights binom(A+5-descents,6), sum=A^6. Nominal q multiplicities included.',rows=overlap))
 write(R/'CELLS.json',dict(frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_any_new_packet=True,cells=rows,count=len(rows),new=sum(x['label']=='NEW'for x in rows),already=sum(x['label']=='ALREADY_SEARCHED'for x in rows),removed_alias=dict(COL7_ASC='ROW_MAJOR via m_row=7m_col7 mod83, same w/o'),admission='All A30 first; ROW_MAJOR then COL5_WORD/REVERSE6/BOUST6 then KEYCOL6/KEYWORD_FIRST/PILE_DEAL; rules T1,H2,H3,B3,L1,B2; A27 after A30, sorted by measured forecast, frozen layout/rule order breaks ties.',pilot=dict(plants=2,nulls=2,supplied='w[0] only',cap_seconds=12,forecast='maximum of measured full-domain projections across the four pilot cases; unknown estimate * A * 1.5 + 2s (zero supplied catalogue => conservative ratio A); no Eye data',defer_above_machine_seconds=1500),rolling_admission='Only admit a gate if eight case caps plus five Eye/null search caps plus 15 machine minutes reserved for second tier and closeout fit aggregate200 machine minutes. Release unused reservation after each gate. Cells failing pilot cannot run gates.'))
 write(R/'START.json',dict(start_utc=START.isoformat(),awake_cap_seconds=12600,machine_cap_seconds=12000,seed_range=[961000000,961999999],owned=['scripts/dnam961_*','results/deck_naming_961_20261103/','notes/DECK_NAMING_CELLS_20261103.md','notes/pending/step961_IDEAS_ROWS.md'],workers='2 if slot idle/finished,1 if running; serial controller waits on at most2 workers',eye_access='Stage0 SHA only; Stage4 after EYE_RUN961 committed AND pushed'))
 charge('stage1_exact_overlap_freeze',time.monotonic()-t);clock('stage1_checkpoint',new=len(rows),already=0)
if __name__=='__main__':main()
