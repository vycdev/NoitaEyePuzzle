import faulthandler
faulthandler.enable()
print('ENTRY step806 seal',flush=True)
import hashlib,json,time,resource
from pathlib import Path
D=Path(__file__).resolve().parent
assert not (D/'INDEPENDENT_SEAL.json').exists()
files=['ALLOWLIST.json','boundary.py','support806.py','INDEPENDENT_SPEC.md','PREPARATION.json','generated/extraction.jsonl','generated/generator_extract.py','boot754.py']
entries=[]
for name in files:
    data=(D/name).read_bytes()
    entries.append({'path':name,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
chronology=(D/'generated/extraction.jsonl').read_text()
(D/'PRESEAL_EXTRACTIONS.jsonl').write_text(chronology)
receipt={'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'start_utc':'2026-11-01T07:27:05Z','stage':'independent seal','files':entries,'legal_domain':'Exact original params, N>=1,A>=3; all original draw domains and writes valid, every M has both nonempty placement ranges. No compiler extension.','fixtures_planned':12,'control_design':'INDEPENDENT_SPEC.md','unlisted_scientific_exposure':False,'initial_filename_discovery':'git tracked names for 754/bootstrap and pin metadata only; no scientific contents. AGENTS driver excerpts permitted.','failed_attempts':['bootstrap erroneously invoked with -c as target; failed before target read, no scientific execution; preserved in tool transcript.'],'cpu_conservative_preseal_bound_seconds':10,'seal_process_cpu_seconds':resource.getrusage(resource.RUSAGE_SELF).ru_utime+resource.getrusage(resource.RUSAGE_SELF).ru_stime}
(D/'INDEPENDENT_SEAL.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
