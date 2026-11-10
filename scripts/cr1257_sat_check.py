from cr1257_sat import *
# Same independent exhaustive oracle, now with the incremental SAT optimiser.
source=(ROOT/'scripts/cr1257_check.py').read_text().replace('from cr1257_solver import *','from cr1257_sat import *').replace("dump('CORRECTNESS'","dump('CORRECTNESS_SAT'")
exec(compile(source,'scripts/cr1257_check.py','exec'),globals())
