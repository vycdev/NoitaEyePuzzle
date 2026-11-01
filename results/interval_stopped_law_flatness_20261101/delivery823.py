print('DELIVERY_ENTRY823',flush=True)
import faulthandler,signal,sys,os,time,json,hashlib,tempfile
faulthandler.enable();signal.alarm(0)
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT))
os.environ['TMPDIR']=str(ROOT/'generated/tmp');os.environ['XDG_CACHE_HOME']=str(ROOT/'generated/cache');tempfile.tempdir=os.environ['TMPDIR']
import common823 as C
if len(sys.argv)>1 and sys.argv[1]=='artifact':
    import runpy
    runpy.run_path(str(ROOT.parents[1]/'scripts/check_artifact_budget.py'),run_name='__main__')
    raise SystemExit(0)
t=time.process_time()
final=json.loads((ROOT/'FINAL.json').read_text());runtime=json.loads((ROOT/'RUNTIME.json').read_text())
facts=[]
for s,j in zip(final['summary'],[55,62]):
    facts.append({'a':s['a'],'rows':s['rows'],'mass':s['mass'],'R':s['omitted_mass'],'T':s['omitted_length_bound'],
        'partial_length':s['length_partial'],'length_interval':s['length_interval'],
        'label':j,'count':s['counts'][j],'rho':s['rho_intervals'][j],
        'rho_decimal':[float(F(x)) for x in s['rho_intervals'][j]],
        'body_share_interval':s['body_share_intervals'][j],
        'body_share_decimal':[float(F(x)) for x in s['body_share_intervals'][j]]})
native=[{'a':s['a'],'U':s['unassigned'],'U_decimal':float(F(s['unassigned'])),
        'expanded':s['expanded'],'surviving':s['surviving_prefixes'],'first80':s['intervals'][80],
        'first80_decimal':[float(F(x)) for x in s['intervals'][80]]} for s in final['native_first']]
child=sum(r['child_cpu'] for r in runtime);sup=sum(r['supervisor_cpu'] for r in runtime);states=sum(r['states'] for r in runtime)
frozen=['PROOF.md','PROTOCOL.json','common823.py','primary823.py','independent823.py','worker823.py','runner823.py','REPRODUCE.md']
pins={name:{'sha256':C.sha(ROOT/name),'bytes':(ROOT/name).stat().st_size} for name in frozen}
account={'facts':facts,'native':native,'child_cpu':child,'supervisor_cpu':sup,'states':states,
         'supervised_children':len(runtime),'collected':all(r['collected'] for r in runtime),
         'preparation_allowance':30,'delivery_allowance':90,'conservative_cpu':child+sup+120,
         'freeze_original':'e0b50f34','frozen_science_pins':pins,'delivery_cpu':time.process_time()-t}
C.save(ROOT/'DELIVERY.json',account)
print(C.dump({k:v for k,v in account.items() if k!='frozen_science_pins'}))
