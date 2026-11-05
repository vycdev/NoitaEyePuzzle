from bf1080_stage0 import *
STEPS={1004,*range(1006,1080)}
def main():
 clock('source_freshness_refresh_before');node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='audit');src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'");exec(compile(src,'corrected1066_refresh1080','exec'),globals());inv=globals()['audit'](sys.argv[1]if len(sys.argv)>1 else'1080_refresh')
 supplement=ROOT/'results/exact_census2_1075_20261105/RESERVATIONS1075.json';sx=read(supplement);ids=set(inv['ids'])|set(sx.get('reserved_ids',[]))|set(sx.get('used_ids',[]))|{r['book']for r in sx.get('books',[])if 'book'in r};sources=read(R/'SOURCES1080.json');allocation=sources['allocation'];used=[b for phase in allocation.values()for books in phase.values()for b in books];assert len(used)==32 and len(set(used))==32 and not set(used)&ids;rows=[]
 for b in used:
  r=next(z for z in sources['rows']if z['book']==b);assert r['status']=='PASS_PROSE_REVIEW'
  for key in ['raw','normalized']:assert sha(ROOT/r[key]['path'])==r[key]['sha256']and r[key]['sha256']not in inv['hashes']
  rows.append(dict(book=b,raw=r['raw'],normalized=r['normalized']))
 write(R/'SOURCE_AUDIT1080.json',dict(status='PASS',before_any_new_plant=True,allocation=allocation,books=rows,used_ids=[],prospective_ids=used,distinct_ids=32,foreign_freshness_disjoint=True,foreign_normalized_raw_hashes_disjoint=True,audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},safe1075supplement=pin(supplement),own1080metadata_excluded_to_avoid_self_collision=True,missing_protected_scopes_declared=inv['missing_steps']));clock('source_freshness_refresh_complete',books=len(used))
if __name__=='__main__':main()
