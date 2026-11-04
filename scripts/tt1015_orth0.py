"""Separate literal and consumer-zero-cost spelling baselines after menu freeze.

This descriptive recount never changes the frozen menu, gate, or Eye consumer.
"""
from tt1015_native import *
def main():
 clock('orth0_before');start=time.monotonic();stats=[];old=read(R/'MENU1015.json');original_sha=sha(R/'MENU1015.json');costs=[]
 for a in old['arms']:
  menu=read(ROOT/a['path']);zero=sum(solve(e['prefixes'],a['A'],e=0)is not None for e in menu['real']);costs.append(dict(arm=a['id'],A=a['A'],real=len(menu['real']),consumer_e0_admitted=zero,requires_paid_error=len(menu['real'])-zero))
 for c in cells():
  remain=120-(time.monotonic()-start)
  if remain<5:break
  rows=loadcell(c);out=run(rows,c['A'],'ORTH0_'+c['cell'],e=0,orth=True,cap=min(2,remain-3),flag='noMenu');stats.append(dict(cell=c['cell'],A=c['A'],result=out))
  write(R/'ORTH0_BASELINE1015.json',dict(cells=stats,complete=len(stats)==98 and all(x['result']['status']=='COMPLETE'for x in stats),menu_costs=costs,budget_seconds=120,source_menu_sha256=original_sha,scope='Consumer e0 includes positional free spelling; historical e0 stays literal. Descriptive only, after menu/gate freezes; no selection or grades changed.'))
 assert sha(R/'MENU1015.json')==original_sha
 clock('orth0_checkpoint',attempted=len(stats),complete=sum(x['result']['status']=='COMPLETE'for x in stats),seconds=time.monotonic()-start,menu_costs=costs)
if __name__=='__main__':main()
