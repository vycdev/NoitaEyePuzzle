"""Hash-only exact frozen menu/structural-parent order checks."""
from cw1237_common import *
def main():
 setup();clock('stage0_input_order_audit');f=read(ROOT/'results/cribjob2_1220_20261109/FREEZE_JOB1220.json');rankpins=[x for x in f['pins']if'ranked_'in x['path']]
 for e in rankpins:assert pin(ROOT/e['path'])==e
 parents=read(ROOT/'results/s2chost_1223_20261109/PARENTS1223.json')['rows'][:4];targets=read(R/'PINS1237.json')['targets'][1:];checks=[]
 for p,e in zip(targets,parents):
  expect=e['input'];assert p['bytes']==expect['bytes']and p['sha256']==expect['sha256'];checks.append(dict(source=p,committed=expect,matched=True))
 bank=read(ROOT/'results/cribbank2_1236_20261109/FREEZE_BANK1236_SP.json')
 for k in('bank','decoys'):assert pin(ROOT/bank[k]['path'])==bank[k]
 dump('INPUT_ORDER_AUDIT1237',dict(utc=utc(),status='PASS',ranked=rankpins,BANK1193_menu_size=f['menu_size'],BANK1193_order='First317entriesofthe1220frozenrankedarrays,notraw1080bankorder.',SWAP_structural_parents=checks,bank1236=[bank[k]for k in('bank','decoys')],packet_parses=0))
if __name__=='__main__':main()
