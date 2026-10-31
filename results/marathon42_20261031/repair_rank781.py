print('781_NO_VALUE_REPAIR1_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib,types,shutil
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common781 import *
import reduce781 as old
clock('no_value_repair1_before');path=D/'reduce781.py';before=path.read_text();retired=G/'no_value_repair1';retired.mkdir(exist_ok=False);(retired/'reduce781_before.py').write_text(before)
pilot=[r for slot in range(2) for f in ['pilot_refs','pilot'] for r in rows(G/f/f'part{slot}'/'rows.jsonl')];reference=[r for r in pilot if r['id'] in ['BASELINE__K0','BASELINE__R_6_3','K0_W1','R63_W2']]
previous=old.tables(pilot,'pilot');assert canon(previous)==canon(read(D/'PILOT_TABLES.json'));previous_ref=old.tables(reference,'pilot');assert canon(previous_ref)==canon(read(D/'REFERENCE_TABLES.json'))
needle="eye_midrank={k:dict(value=t,midrank=(sum(r[k]<t for r in v)+.5*sum(r[k]==t for r in v))/len(v)) for k,t in targets.items()}"
replacement="eye_midrank={k:defined_midrank(v,k,t) for k,t in targets.items()}";assert before.count(needle)==1
helper="def defined_midrank(v,k,t):\n a=[r[k] for r in v if r.get(k) is not None]\n return dict(value=t,midrank=(sum(x<t for x in a)+.5*sum(x==t for x in a))/len(a) if a else None)\n"
after=before.replace('def summary(v):',helper+'def summary(v):').replace(needle,replacement);path.write_text(after)
fresh=types.ModuleType('reduce781_repaired');fresh.__file__=str(path);exec(compile(after,str(path),'exec'),fresh.__dict__);new=fresh.tables(pilot,'pilot');new_ref=fresh.tables(reference,'pilot');assert canon(new)==canon(previous);assert canon(new_ref)==canon(previous_ref);assert fresh.defined_midrank([{'E8':None}],'E8',.227)==dict(value=.227,midrank=None)
if (G/'full_row_fixtures').exists():shutil.move(str(G/'full_row_fixtures'),str(retired/'failed_full_row_fixtures'))
st=state();st['no_value_repairs']+=1;seal(st);save('NO_VALUE_REPAIR1.json',dict(clock=clock('no_value_repair1_after'),issue='A negative measurement fixture withS2=0 has E8 undefined; the descriptive Eye-midrank renderer attempted None<float and emitted no value.',fix='Use defined observations only; return undefined midrank when none. No statistic threshold, measurement row, key, source or count changes.',proof=dict(pilot_rows=len(pilot),pilot_tables_canonical_identical=True,reference_tables_canonical_identical=True,pilot_hash=digest(new),reference_hash=digest(new_ref),all_measured_pilot_E8_defined=True),before_code_sha256=hashlib.sha256(before.encode()).hexdigest(),after_code_sha256=sha(path),no_value_repairs=st['no_value_repairs'],values_changed=False,redraw=False,retired=str(retired.relative_to(D))))
