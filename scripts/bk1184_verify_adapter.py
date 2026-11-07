"""Verification-only JSON representation fix; frozen campaign code stays intact."""
from bk1184_common import *
def main():
 original=ROOT/'scripts/bk1184_audit.py';s=original.read_text();old='assert nu==read(old);';new='assert json.loads(json.dumps(nu))==read(old);';assert s.count(old)==2
 write(R/'VERIFY_ADAPTER1184.json',dict(original=pin(original),adapter=pin(Path(__file__)),change='Normalize generated tuples to JSON arrays before comparing with a JSON-loaded null. Exact written-byte equality remains required. No cipher/model/source/solver/budget/output/grade change.',original_failed_receipt=pin(G/'logs/frozen_source_regeneration_0.monitor.json')))
 ns=dict(__name__='bk1184_audit_verification_adapter',__file__=str(original));exec(compile(s.replace(old,new),str(original),'exec'),ns);ns['sources']()
if __name__=='__main__':main()
