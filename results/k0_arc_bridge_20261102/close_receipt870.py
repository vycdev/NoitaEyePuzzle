from common870 import *
assert read(D/'REBUILD.json')['passed'];label=read(D/'FINAL_LABEL.json')['label'];assert (ROOT/'notes/K0_ARC_BRIDGE_20261102.md').exists()
z=read(D/'REPAIRS.json');z['non_value_repairs'].append(dict(utc=utc(),issue='Final checkpoint used stage both positionally and by keyword after every table, rebuild receipt and note had been written. Rename metadata to cohort_stage and write completion receipt; scientific values unchanged.'));write(D/'REPAIRS.json',z)
checkpoint('report_written',label=label,cohort_stage='main')
