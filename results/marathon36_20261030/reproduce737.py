"""Regenerate fixed synthetic fixtures in empty ignored storage.

No original receipt, clock, source corpus or Eye input is changed or fitted.
"""
import argparse,shutil
import common737 as C

ap=argparse.ArgumentParser();ap.add_argument('--out',default=str(C.G/'standalone_reproduction'));args=ap.parse_args()
original=C.D;out=C.pathlib.Path(args.out).resolve()
assert out.is_relative_to((original/'generated').resolve())
assert not out.exists(),'Reproduction requires a new empty output directory'
C.checkseal('STAGE1_FREEZE.json');C.checkseal('PRE_TOY_SEAL.json');C.checkseal('STAGE2_FREEZE.json')
original_values={n:C.load(original/n) for n in ['PRIMITIVE_CONTROLS.json','PRIME_CENSUS.json','COVARIANCE.json','NO_DOUBLE_WITNESSES.json','MASK_CONSTRUCTIONS.json','NATIVE_GAP_FORMULAE.json']}
out.mkdir(parents=True)
inputs=[]
for n in ('CATALOG.json','NOVELTY.json','VERDICT.json'):
    inputs.append(C.pin(original/n));shutil.copyfile(original/n,out/n)
_json=C.json;_start=C.time.monotonic();_ROOT=C.ROOT
def save(name,value,base=None):
    p=(out if base is None else base)/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(_json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage,delivery=False):
    elapsed=C.time.monotonic()-_start;assert elapsed<1200,'fixed-fixture reproduction20minute cap'
    row=dict(stage=stage,reproduction_seconds=elapsed,original_experiment_clock_unchanged=True)
    with (out/'REPRODUCTION_CLOCK.jsonl').open('a') as f:f.write(_json.dumps(row)+'\n')
    print(_json.dumps(row),flush=True)
    return row
C.D=out;C.G=out/'generated';C.G.mkdir();C.save=save;C.clock=clock
save('REPRODUCTION_INPUTS.json',dict(status='AUTHENTICATED_BEFORE_ENUMERATION',original_seals_verified=True,files=inputs,scope='Previously frozen fixed synthetic fixtures only; no natural cohort, Eye read, refit or changed key law.'))
import stage2_737 as T
T.controls();T.census();T.covariance();T.no_double_witnesses();T.masks();T.native_spectra()
for n,expected in original_values.items():assert C.load(out/n)==expected,n
import finalize737 as F
rows=F.derived_eligibility();menu=F.menu_finalizer(rows)
assert rows==C.load(original/'ELIGIBILITY.json')['rows'] and menu==C.load(original/'MENU.json')
save('ELIGIBILITY.json',dict(rows=rows));save('MENU.json',menu)
save('TABLES.json',dict(rows=rows,menu=menu,cohort_fields='NOT_APPLICABLE'))
(out/'TABLES.md').write_text(F.render(rows,menu))
assert C.load(out/'TABLES.json')==C.load(original/'TABLES.json')
assert (out/'TABLES.md').read_bytes()==(original/'TABLES.md').read_bytes()
import outputs737 as O
O.write_outputs(out)
for n in ('REPORT_FACTS.json','QUEUE.json'):assert C.load(out/n)==C.load(original/n),n
assert (out/'REPORT.md').read_bytes()==(_ROOT/'notes/MARATHON36_20261030.md').read_bytes()
assert (out/'PENDING.md').read_bytes()==(_ROOT/'notes/pending/step737_IDEAS_ROWS.md').read_bytes()
clock('standalone_reproduction_complete')
save('REPRODUCTION_RESULT.json',dict(status='PASS',seconds=C.time.monotonic()-_start,mechanical_receipts=list(original_values),all_mechanical_values_identical=True,eligibility_and_menu_identical=True,tables_and_reports_identical=True,no_original_outputs_overwritten=True,natural_groups=0,raw_eye_reads=0))
# A compact receipt outside bulk records only hashes and the outcome.
save('STANDALONE_REPRODUCTION.json',dict(status='PASS',output=str(out.relative_to(_ROOT)),result_pin=C.pin(out/'REPRODUCTION_RESULT.json'),input_pin=C.pin(out/'REPRODUCTION_INPUTS.json'),seconds=C.time.monotonic()-_start),original)
