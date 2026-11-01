"""No scientific execution: syntax, combinatorial budgets, source pins only."""
import ast,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
for name in ('engine.py','consumer.py','interface.py','worker.py','supervise.py'):
    ast.parse((D/name).read_text(),filename=name)
small=sum(2**n*(1+2*n) for n in range(3))
controls=4*small+1+7+11*small
# Five legal routes: three SMALL, epsilon, and the seven-row exception route.
controls=3*small+1+7+11*small
assert controls==386
full=1978+57*247
assert full==16057
obj=dict(full=full,controls=controls,six_catalogues_actual=6*full+controls,
    permitted_cold_four=4*full+controls,
    required_pre_main_forecast=4*full+controls+2*(2*full),
    minimum_forecast_even_without_controls=8*full,physical_cap=100000,
    main_authorizable=False)
(D/'PRELAUNCH_ARITHMETIC.json').write_text(json.dumps(obj,indent=2)+'\n')
print(json.dumps(obj,sort_keys=True))
