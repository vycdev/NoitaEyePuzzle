print('777_INSPECT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import pathlib,json,sys
D=pathlib.Path(__file__).resolve().parent
for n in sys.argv[1:]:
 v=json.loads((D/n).read_text())
 if n=='EYE_LATE_ANATOMY.json':v={g:x['17-32']for g,x in v['counts'].items()}|{'lags':{g:x['raw']for g,x in v['counts']['all'].items()},'sites':v['sites']}
 if n=='TIE_KERNEL_TABLES.json':v={a:x['arithmetic']for a,x in v['cells'].items()}
 if n=='SAVED_CENSUS.json':v={a:{k:x[k]for k in ['n','medians','cuts','CM','CM_LATE4','first_failure_plus_bin2']}for a,x in v['cells'].items()}
 print(n,json.dumps(v,sort_keys=True),flush=True)
