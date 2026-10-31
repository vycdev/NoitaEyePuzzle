print('784_FINISHPILOT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from cohort784 import *
from tables784 import *
from power784 import planning
rs=readrows('pilot');runp=paired(rs,'K0_W1','R63_W2','RUN5')
# The instrument's second endpoint is the same paired function on a serialized flag.
er=[dict(r,early=(r['bins'][0]<=6)) for r in rs];early=paired(er,'R63_W2','K0_W1','early')
passed=runp['p']<.01 and early['p']<.01
write(D/'INSTRUMENT.json',{'utc':utc(),'passed':passed,'RUN5':runp,'bin1':early,'doubles':sum(r['doubles'] for r in rs)})
st=state();st.update(instrument=passed,complete=False,cohort_started=True,no_value_repairs=1);seal(st)
planning()
tim=[read(D/f'PILOT_COUNTS_PART{slot}.json') for slot in [0,1]]
wall=max(x['seconds'] for x in tim);rows=sum(sum(x['actual'].values()) for x in tim);rate=rows/wall
n=4096;nn=1024;reportn=1024;shrink=[]
remaining=11700-(time.time()-datetime.datetime.fromisoformat('2026-10-31T22:01:36+00:00').timestamp())
forecast=(7*n+5*nn+2*reportn+reportn//4)/rate+90
write(D/'MAIN_ALLOCATION.json',dict(utc=utc(),n=n,nulln=nn,reportn=reportn,forms_nulln=256,shrink=shrink,rate_blocks_s_two_workers=rate,forecast_s=forecast,available_before_validation_s=remaining,nominal_main_limit_s=6600,borrow_unspent_stage_minutes=True,main_as_descriptive_census_due_failed_control=True))
assert forecast<remaining,'time-only shrink required before main'
build('pilot')
checkpoint('stage3',instrument=passed,rate=rate,forecast=forecast)
