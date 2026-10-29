"""Commit predeclared code, selected inputs and validated pilot before main."""
import datetime,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    now=datetime.datetime.now(datetime.timezone.utc);assert now<datetime.datetime(2026,10,29,21,32,4,tzinfo=datetime.timezone.utc)
    pilot=json.loads((ROOT/'generated'/'pilot_detector.json').read_text());graph=json.loads((ROOT/'generated'/'pilot_graph_audit.json').read_text());assert pilot['status']==graph['status']=='PASS' and pilot['packets']==graph['packets']==24 and not graph['unknown_fields']
    selection=json.loads((ROOT/'generated'/'SELECTION.json').read_text());assert len(selection['identities'])==384
    files=['authenticate.py','physical.py','measures.py','source_replay.py','structure.py','graph_oracle.py','detector.cjs','detector_audit.cjs','graph_audit.py','verify.py','pipeline.py','aggregate.py','aggregate_oracle.py','comparator.py','compare_historical.py','finalize.py','mutation_controls.py','physical_detector_fixture.py','detector_fixture.cjs','test_physical.py','test_measures.py','test_structure.py','test_stream.py','test_aggregate.py','test_rehearsal.py','test_detector.cjs','freeze.py']
    pins={f:sha(ROOT/f) for f in files}
    receipt={'status':'FROZEN with documented pre-seal scorer exposure','utc':now.isoformat(),'pilot':'PASS','pilot_packets':24,'pilot_groups':2,'selection_sha256':sha(ROOT/'generated'/'SELECTION.json'),'pilot_rows_sha256':sha(ROOT/'generated'/'pilot_rows.jsonl'),'forecast':'pilot processing 8.62s; 16x scale ~138s; conservatively 30 minutes for complete processing, audits, validation and clean rebuild, plus 20-minute delivery reserve','time_limit':'2026-10-29T22:22:04Z UTC elapsed charged as awake; no new packet after 22:02:04Z','scope':'all 384 named saved packets, no replacement; closure UNKNOWN remains UNKNOWN; no historical comparison until seal','pins':pins}
    path=ROOT/'FREEZE.json';assert not path.exists();path.write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({'status':receipt['status'],'utc':receipt['utc'],'pilot_packets':24}))
if __name__=='__main__':main()
