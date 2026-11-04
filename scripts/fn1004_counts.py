"""Exact positional counts, capped canonical menus and matched decoys."""
from fn1004_common import *
from fn1004_extract import windows
import fn1004_tree as t
from fn1004_tree_recount import census as recount

def unique_total(rows,node=t.NODE,shape=SHAPES['A4']):
 if isinstance(node,int):return len({r['text'][:shape[node]]for r in rows if len(r['text'])>=max(shape[node],OPEN[node]+1)})
 f,children=node;groups=collections.defaultdict(list);total=0
 for r in rows:
  if len(r['text'])>f:groups[r['text'][:f]].append(r)
 for rs in groups.values():
  br=collections.defaultdict(list)
  for r in rs:br[r['text'][f]].append(r)
  ws=[[unique_total(v,ch,shape)for v in br.values()]for ch in children]
  if len(children)==2:
   a,b=ws;total+=sum(a)*sum(b)-sum(x*y for x,y in zip(a,b))
  elif all(isinstance(ch,int)for ch in children):
   e1=e2=e3=0
   for w in ws[0]:e3+=e2*w;e2+=e1*w;e1+=w
   total+=6*e3
  else:
   a,b,c=ws;sa=sum(a);total+=sum(bi*((sa-ai)**2-(sum(x*x for x in a)-ai*ai))for ai,bi in zip(a,b))
 return total

def obstruction(rows,x):
 if x['total']:return None
 if not x['triples24']:return dict(pair=[0,1],condition='E1/W1/E2 three-way 24-prefix fork has no support; pair conditional on third body')
 if not x['triples20']:return dict(pair=[6,7],condition='E4/W4/E5 three-way 20-prefix fork has no support; pair conditional on third body')
 if not x['middle']:return dict(pair=[4,6],condition='No 9-prefix unequal branch attaches body4 to the required20-prefix triple')
 if not x['right']:return dict(pair=[3,5],condition='No distinct5-prefix sibling branches surround the9/20 subtree')
 return dict(pair=[0,3],condition='No unequal2-prefix branch joins the24 and5/9/20 subtrees')

def d1(real,A,seedbase=1004100000):
 out=[];seen={tuple(e['prefixes'])for e in real}
 for i,e in enumerate(real):
  seed=seedbase+10000*A+i
  while True:
   letters=list(ALPH[A].strip());random.Random(seed).shuffle(letters);tr=dict(zip(ALPH[A].strip(),letters));tr[' ']=' '
   strings=[''.join(tr[c]for c in s)for s in e['prefixes']];sig=tuple(strings)
   if sig not in seen:break
   seed+=1
  seen.add(sig)
  for b,c,f in TREE:
   n=min(f,len(strings[b]),len(strings[c]));assert strings[b][:n]==strings[c][:n]
   if min(len(strings[b]),len(strings[c]))>f:assert strings[b][f]!=strings[c][f]
  assert pattern(''.join(strings))==pattern(''.join(e['prefixes']))
  out.append(dict(id=f'D1:{e["id"]}',kind='D1',parent=e['id'],seed=seed,prefixes=strings))
 return out

def main():
 clock('stage2_counts_before');assert read(R/'PROPOSALS_PUSHED1004.json')['pushed']
 sources=read(R/'PROPOSALS1004.json')['sources'];stats=[];cells=[]
 for s in sources:
  for rep in ['R0','R1','R2']:
   for A in [27,30]:
    tag=f'{s["id"]}_{rep}_{A}';clock('count_cell_before',cell=tag)
    rows,audit=windows(s,A,rep);write(G/f'windows_{tag}.json',rows);write(G/f'segments_{tag}.json',audit)
    counts=t.census(rows);x=recount(rows);assert x['total']==counts['total']
    distinct=unique_total(rows)
    entries,checked,visited=t.prefix(rows,1000);assert checked==counts
    for e in entries:e.update(id=f'{tag}:{e["id"]}',source=s['id'],representation=rep,A=A,kind='real'if s['role']=='real'else'D2')
    write(G/f'cell_{tag}.json',entries)
    item=dict(cell=tag,source=s['id'],role=s['role'],representation=rep,A=A,windows=len(rows),passages=len(audit),counts=counts,distinct_cribs_total=distinct,distinct_canonical_retained=len(entries),canonical_positional_visits=visited,failing_body_pair=obstruction(rows,x),status='TREE_COMPATIBLE'if counts['total']else'TREE_INCOMPATIBLE',window_sha256=sha(G/f'windows_{tag}.json'),menu_sha256=sha(G/f'cell_{tag}.json'),all_tier_membership_distinct='not claimed: same string tuple can have positional realizations in different tiers')
    stats.append(item);cells.append((item,entries));write(R/'COUNTS1004.json',dict(cells=stats,finished=len(stats)==len(sources)*6,pinned_counter='scripts/kt1000_menu.py',independent_total_recount=True))
    print(tag,counts['A'],counts['B'],counts['C'],distinct,len(entries),flush=True)
 if '--census-only'in sys.argv:
  clock('stage2_census_only_checkpoint',cells=len(stats));return
 menus=[]
 for A in [27,30]:
  real=[];seen=set();reserved=[]
  if A==27:
   for e in read(G/'reproduced1000_menu.json')['real']:
    e.update(id='HIST1000:'+e['id'],source='KAL_EN',representation='R0',A=A,kind='real');real.append(e);seen.add(tuple(e['prefixes']))
  selected=[(m,es[:])for m,es in cells if m['A']==A and m['role']=='real'and m['representation']!='R0']
  for m,es in selected:
   if len(es)>=2:
    reserved=es[:2];del es[:2];break
  assert len(reserved)==2,('NO_POWER_HOLDOUT',A)
  reserved_sigs={tuple(e['prefixes'])for e in reserved}
  while len(real)<2000 and any(es for _,es in selected):
   for m,es in selected:
    if not es:continue
    e=es.pop(0);sig=tuple(e['prefixes'])
    if sig not in seen and sig not in reserved_sigs:real.append(e);seen.add(sig)
    if len(real)==2000:break
  decoys=d1(real,A);seen.update(tuple(e['prefixes'])for e in decoys)
  ds=[(m,es[:])for m,es in cells if m['A']==A and m['role']=='decoy_D2'and m['representation']!='R0'];natural=[]
  while len(natural)<math.ceil(len(real)/10)and any(es for _,es in ds):
   for m,es in ds:
    if not es:continue
    e=es.pop(0);sig=tuple(e['prefixes'])
    if sig not in seen:natural.append(e);seen.add(sig)
    if len(natural)==math.ceil(len(real)/10):break
  menu=dict(real=real,D1=decoys,D2=natural);write(G/f'menu_A{A}.json',menu);write(G/f'power_reserved_A{A}.json',reserved)
  menus.append(dict(A=A,model='M61_A4',shape=SHAPES['A4'],real=len(real),D1=len(decoys),D2=len(natural),required_decoys=math.ceil(len(real)/10),menu_sha256=sha(G/f'menu_A{A}.json'),reserved_sha256=sha(G/f'power_reserved_A{A}.json'),composition=dict(collections.Counter(f'{e["source"]}:{e["representation"]}'for e in real)),order='Historical A27 first, then round robin of proposal order / R1,R2; canonical tier and position inside each cell',historical_1000_included=A==27))
 write(R/'MENU1004.json',dict(arms=menus,rules_sha256=sha(R/'RULES1004.md'),counts_sha256=sha(R/'COUNTS1004.json'),frozen_before_power=True))
 clock('stage2_counts_checkpoint',cells=len(stats),arms=menus)
if __name__=='__main__':main()
