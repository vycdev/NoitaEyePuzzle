"""Unscored reproduction of one committed synthetic input, in new owned storage.

Usage: python -B scripts/nh1266_refit.py pilot8_plant1_FI
Original sealed outputs and receipts are never overwritten. This is a replay
of graded practice data and supplies no fresh validation credit.
"""
import nh1266_common as C
from nh1266_common import *
def main():
 tag=sys.argv[1];known={}
 for path in list(R.glob('CALLS_*.json'))+[R/'DIAG1266.json',R/'ROUNDTRIPS1266.json',R/'FAULTS1266.json',R/'TINY1266.json']:
  for row in read(path)['rows']:known[row['tag']]=row['input']
 row=read(R/'SUPPLIED_NAMES1266.json')['row'];known[row['tag']]=row['input'];assert tag in known,'COMMITTED_SYNTHETIC_INPUTS_ONLY';ip=ROOT/known[tag]['path'];assert pin(ip)==known[tag];p=read(ip);assert 0<p['cap']<=600
 for x in read(R/'FREEZE1266.json')['code']:assert pin(ROOT/x['path'])==x
 mode='diag' if tag.startswith('diag_') else ('tiny' if tag.startswith('tiny') else ('width' if tag.startswith('W5_') else 'solve'))
 storage=G/'replay/refits'/(tag+'_'+dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S_%f'));assert not storage.exists();C.G=storage;C.R=storage/'receipts'
 for d in ('tmp','cache','inputs','outputs','receipts'):(storage/d).mkdir(parents=True,exist_ok=True)
 C.START=dt.datetime.now(dt.timezone.utc);C.DEADLINE=C.START+dt.timedelta(hours=3.5)
 o,r=C.launch(tag,p,mode);C.dump('REFIT1266',dict(unscored_graded_input=True,no_fresh_validation_credit=True,original_input=known[tag],row=r));print('UNSCORED REPLAY',o['status'],str(storage),flush=True)
if __name__=='__main__':main()
