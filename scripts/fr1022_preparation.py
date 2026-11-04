"""Measure reconstruction cost on exposed 1017 Finnish development material."""
from fr1022_common import *
from fr1022_constructor import make_return
from fr1022_nulls import null904
from fr1022_plants import PAIRS

def entries(A):
 es=[]
 for m in read(ROOT/'results/marathon74_1012_20261104/MENU_FREEZE1012.json')['menus']:
  if m['A']!=A:continue
  src=OG/f'menu_{m["family"]}_A{A}.json';dst=G/src.name
  if not dst.exists():shutil.copy2(src,dst)
  assert sha(dst)==m['sha256'];menu=read(dst)
  for kind in['real','D1','D2']:
   for e in menu[kind]:es.append(dict(e,family=m['family']))
 assert len(es)==408
 return es

def main():
 clock('stage2_preparation_start');start=time.monotonic();es=entries(30);real=[e for e in es if e['kind']=='real'];books=[b for b in read(OLD/'GATE_FREEZE1017.json')['books']if b['A']==30];jobs=read(OG/'GATE_A30_jobs.json');rows=[]
 for i,book in enumerate(books):
  ts=time.monotonic();rng=random.Random(1017300000+3000+i);e=rng.choice(real);source=(OLDROOT/book['path']).read_text();assert hashlib.sha256(source.encode()).hexdigest()==book['normalized_sha256']
  ans,ct=make_return(e,source,30,1017310000+3000+i);saved=read(OG/'answers'/f'GATE_A30_{i}.json');assert ans['w']==saved['w']and ans['q']==saved['q']and ans['text']==saved['text'];assert ct==next(j['ct']for j in jobs if j['tag']==f'p{i}')
  ns=[]
  for k in range(2):
   n,c=null904(ct,1017400000+3000+4*i+k,PAIRS);assert n is not None;assert n==next(j['ct']for j in jobs if j['tag']==f'n{i}_{k}');ns.append(c)
  rows.append(dict(plant=i,seconds=time.monotonic()-ts,constructor_and_nulls_replay_exact=True,nulls=ns));write(R/'PREPARATION1022.json',dict(rows=rows,seconds=time.monotonic()-start,complete=len(rows)==4,development_only=True))
 f=read(R/'PRUNE1022.json');p=read(R/'PILOT1022.json');prep=time.monotonic()-start
 for z in p['results']:z['projected_gate_seconds']=z['search_projected_seconds']+prep if z['search_projected_seconds']is not None else None
 eligible=[z for z in p['results']if z['variant']in f['variants']and z['projected_gate_seconds']is not None]
 selected=min(eligible,key=lambda z:(z['projected_gate_seconds'],['R','J','RJ'].index(z['variant'])))if eligible else None
 write(R/'PRICE1022.json',dict(results=p['results'],preparation_seconds=prep,selected=selected['variant']if selected else None,projected_gate_seconds=selected['projected_gate_seconds']if selected else None,proceed=bool(selected and selected['positive_truths']>=2 and selected['projected_gate_seconds']<=2700),selected_positive_truths=selected['positive_truths']if selected else 0,limit_seconds=2700,gate_credit=False,development_only=True));clock('stage2_done',selected=selected['variant']if selected else None,proceed=bool(selected and selected['positive_truths']>=2 and selected['projected_gate_seconds']<=2700))
if __name__=='__main__':main()
