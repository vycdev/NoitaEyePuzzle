"""Frozen Eye entry point; prebuild the pinned report-only readability object."""
from m107_1211_common import *
from m107_1211_campaign import eye
import m107_1211_readability as judge

def main():
 # This is the identical frozen model()/table, computed before the call so
 # report-only scoring never rewrites its timestamped preparation receipt.
 before=pin(G/'lm27.npy');receipt=pin(R/'READABILITY1211.json');judge.model();assert pin(G/'lm27.npy')==before;assert pin(R/'READABILITY1211.json')==receipt
 print(eye(sys.argv[1],'--continue-after-inspection'in sys.argv),flush=True)
if __name__=='__main__':main()
