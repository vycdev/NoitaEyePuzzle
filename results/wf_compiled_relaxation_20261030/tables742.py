"""Pure descriptive renderers; no returned table controls any verdict."""
from common742 import *
from verdict742 import table,render

def all_tables(rows,sizes,oldrows,transfers,final):
 out={'PILOT_TABLE.md':table(rows),'FINAL_TABLE.md':render(final)}
 text='|Cell|CP variables|CP constraints|CP compile s|CNF variables|CNF clauses|CNF compile s|\n|---|---:|---:|---:|---:|---:|---:|\n'
 for r in sizes:
  a=r['cp'];b=r['cnf'];text+='|'+r['cell']+'|'+str(a['variables'])+'|'+str(a['constraints'])+'|'+format(a['compile_seconds'],'.3f')+'|'+str(b['variables'])+'|'+str(b['clauses'])+'|'+format(b['compile_seconds'],'.3f')+'|\n'
 out['SIZES_TABLE.md']=text
 text='|Anchor|Cell|736 L12|742 L12|742 L24|\n|---|---|---|---|---|\n'
 for i in range(4):
  for c in CELLS:
   prev=next(r['status'] for r in oldrows if r['id']=='K0_'+str(i) and r['cell']==c)
   current=[next((r['status'] for r in rows if r['id']=='K0_'+str(i) and r['cell']==c and r['L']==L),'NOT_RUN') for L in [12,24]]
   text+='|K0_'+str(i)+'|'+c+'|'+prev+'|'+current[0]+'|'+current[1]+'|\n'
 out['ANCHORS_TABLE.md']=text
 text='|L|Cell|Kind|Process s|Reported native solver s|Calls missing native time|Shared-reducer UNSAT|Full-compiled UNSAT|\n|---:|---|---|---:|---:|---:|---:|---:|\n'
 for L in sorted(set(r['L'] for r in rows)):
  for c in CELLS:
   for kind in ['K0','uniform']:
    rs=[r for r in rows if r['L']==L and r['cell']==c and r['kind']==kind];es=[e for r in rs for e in r['encoders']]
    reduced=sum(r['status']=='UNSAT' and all(e.get('reducer',{}).get('unsat',False) for e in r['encoders']) for r in rs)
    full=sum(r['status']=='UNSAT' for r in rs)-reduced
    text+='|'+str(L)+'|'+c+'|'+kind+'|'+format(sum(e.get('process_seconds',0) for e in es),'.3f')+'|'+format(sum(e.get('solver_seconds',0) for e in es),'.6f')+'|'+str(sum('solver_seconds' not in e for e in es))+'|'+str(reduced)+'|'+str(full)+'|\n'
 out['COST_TABLE.md']=text
 text='|Family / scope|All actions public?|Deck-free theorem?|Constraints that transfer|\n|---|---|---|---|\n'
 for r in transfers:text+='|'+r['family']+'|'+r['public']+'|'+r['theorem']+'|'+r['constraints']+'|\n'
 out['TRANSFER_TABLE.md']=text
 return out

def write_all(base=D):
 base=pathlib.Path(base);rows=read(base/'PILOT_ROWS.json');sizes=read(base/'ENCODING_SIZES.json');old=read(base/'pinned/POWER_PILOT_ROWS_B.json');transfers=read(base/'TRANSFER.json')['rows'];final=read(base/'FINAL.json')
 tables=all_tables(rows,sizes,old,transfers,final)
 for name,s in tables.items():(base/name).write_text(s)
 bundle={'pilot':rows,'sizes':sizes,'anchors_previous':old,'transfer':transfers,'final':final};save(base/'TABLES.json',bundle)
 return tables,bundle
if __name__=='__main__':write_all()
