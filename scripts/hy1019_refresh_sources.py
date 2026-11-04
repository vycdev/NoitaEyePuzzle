import sys;sys.dont_write_bytecode=True
from hy1019_sources import *
def main():
 clock('pre_gate_reservation_refresh');ids,hs,roots,rows=inventory('_pre_gate');prior=read(R/'RESERVATIONS1019.json');collision=[]
 for b in prior['books']:
  if b['book']in ids or any(b[k]in hs for k in['raw_sha256','normalized_sha256','collapsed_sha256']):collision.append(b['book'])
 write(R/'FRESHNESS_FINAL1019.json',dict(roots=roots,metadata_manifests=len(rows),inventory_path=str(G/'reservation_inventory_pre_gate.json'),inventory_sha256=sha(G/'reservation_inventory_pre_gate.json'),chosen_books=[b['book']for b in prior['books']],collisions=collision,status='PASS'if not collision else'REQUIRES_PREPLANT_RESELECTION',before_gate_plants=True))
 assert not collision,('Books became reserved elsewhere before gate freeze; reselect before any plant',collision)
if __name__=='__main__':main()
