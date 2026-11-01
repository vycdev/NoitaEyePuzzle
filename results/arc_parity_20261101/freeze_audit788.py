print('788_FREEZE_AUDIT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common788 import *
seal=read(D/'PRECOHORT_SEAL.json');names=['common788.py','worker788.py','watch788.cpp','rebuild788.py','adapter788.py','keys788.cjs','keyexec788.py','cohort788.py','decision788.py'];out={p:dict(before=seal['code'][p],after=filehash(D/p),unchanged=seal['code'][p]==filehash(D/p))for p in names};assert all(v['unchanged']for v in out.values())
write(D/'SCIENTIFIC_CORE_FREEZE_AUDIT.json',dict(precohort_utc=seal['utc'],core=out,unchanged=True,qualification='Late descriptive tables, validation supplements, report and delivery helpers do not modify source/key/encoder/detector/reducer/row/label laws. Their bookkeeping proofs use every already-drawn verdict primitive; no pilot/main values change.'))
checkpoint('scientific_core_freeze_audit')
