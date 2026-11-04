"""Projected fallback menu audit against the unchanged positional enumerator."""
from fn1004_common import *
from fn1004_tree import prefix,tuples
from fn1004_projection import projected_prefix

def main():
 clock('projection_oracle_before');tests=[]
 for source in ['KAL_FI','KANTELETAR']:
  rows=read(G/f'windows_{source}_R2_30.json');lookup={r['line']:r for r in rows};base=read(G/f'menu_{source}_R2_A30.json')['real']
  for j in [0,13,97]:
   small=[lookup[k]for k in base[j]['lines']];shape=SHAPES['A1'];orig,c,v=prefix(small,10000,shape);fast,cc,vv=projected_prefix(small,10000,shape);assert orig==fast and c==cc;tests.append(dict(source=source,example=j,unique=len(orig),positional=c['total'],same_canonical_representatives=True))
 # Bind every real menu string to its source positions and declared shape.
 for a in read(R/'MENU1004.json')['arms']+read(R/'MENU1004.json')['fallbacks']:
  rows=read(G/f'windows_{a["source"]}_{a["representation"]}_{a["A"]}.json');lookup={r['line']:r for r in rows};m=read(G/f'menu_{a["arm"]}.json');res=read(G/f'reserved_{a["arm"]}.json');allentries=res+m['real'];assert len({tuple(e['prefixes'])for e in allentries})==len(allentries);assert [e['lines']for e in allentries]==sorted(e['lines']for e in allentries)
  for e in allentries:assert e['prefixes']==[lookup[k]['text'][:n]for k,n in zip(e['lines'],a['shape'])]
  assert len(m['real'])==min(a['cap'],max(0,a['distinct_total']-2))
  assert all(e['rank']>1000 for e in m['D2'])
 write(R/'PROJECTION_ORACLE1004.json',dict(passed=True,tests=tests,all_real_strings_source_bound=True,all_canonical_menus_unique=True));clock('projection_oracle_checkpoint',passed=True)
if __name__=='__main__':main()
