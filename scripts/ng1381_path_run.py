from ng1381_run import *
clock('PATH_DIAGNOSTIC_BEGIN')
x=calls([dict(tag='PATH_DIAGNOSTICS',input=ROOT/'scripts/ng1381_path.py',cap=120,binary=Path(sys.executable))])[0]
checkpoint('PATH_DIAGNOSTICS',**read(x['op']))
