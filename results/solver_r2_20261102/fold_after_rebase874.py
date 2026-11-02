"""Fold handoffs that arrived while the lane1 study was running."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from finish874 import fold_pending
from common874 import *
def run():
    folded=fold_pending();receipt=D/'PENDING_FOLD_AFTER_REBASE.json';prior=read(receipt).get('folded',[]) if receipt.exists() else []
    write(receipt,dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),folded=prior+folded))
    ledger=ROOT/'notes/IDEAS.md';s=ledger.read_text();s=s.replace('The same four fresh messages were used to measure how many unknown letter actions each solver could recover within its fixed time limit.','Four fresh messages measured solver recovery, while other lanes tested message generators and return locations.')
    ledger.write_text(s)
    for pin in read(D/'INPUT_PINS.json')['files']:assert filepin(pin['path'])==pin
    print('Folded',len(folded),'handoffs; historical input pins unchanged',flush=True)
if __name__=='__main__':run()
