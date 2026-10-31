print('PACKAGE763',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,scipy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from stages763 import *
clock('package_before_staging',delivery=True);doc=ROOT/'notes/BRANCH_KEY_CARD_20261031.md';oldrep=load(P/'REPAIRS.json');oldv=load(P/'VERDICT.json');s=state();z=load(P/'MAIN_TABLES.json');tablehash=digest(z)
# One report-only formatting/prose/citation QA pass; scientific values are identical.
rep=json.loads(canon(oldrep));rep['formatting'].append(dict(number=1,scope='Report prose timing qualifiers and scheduling citation; clarify clustered recall intervals',measurement_values_changed=False,main_table_hash=tablehash));save('REPAIRS.json',rep);s['repairs']=rep;seal_state(s);v=finalizer(z);assert (v['map_label'],v['short_label'])==(oldv['map_label'],oldv['short_label']);save('VERDICT.json',v);(P/'VERDICT.txt').write_text(renderer(v));assert(P/'VERDICT.txt').read_text()==(G/'empty_rebuild/verdict.txt').read_text()
text=doc.read_text();target='Repairs: '+str(oldrep)+'.';assert target in text;text=text.replace(target,'Repairs: '+str(rep)+'.');text=text.replace('no formatting repair or startup stall has occurred','one report-only formatting QA pass and no startup stall have occurred');doc.write_text(text)
f=load(P/'FINAL_NUMBERS.json');f.update(verdict=v,repairs=rep);save('FINAL_NUMBERS.json',f)
save('FORMAT_QA.json',dict(status='PASS',formatting_repair=1,values_unchanged=True,main_table_hash=tablehash,before_labels=oldv,after_labels=v,renderer_identical=True,report_sha256=sha(doc)))
supp=load(P/'REPORT_SUPPLEMENT.json');supp.update(report_sha256=sha(doc),format_qa='FORMAT_QA.json');save('REPORT_SUPPLEMENT.json',supp)
save('DEPENDENCIES.json',dict(python_executable='/Users/vycdev/eyeloop/venv/bin/python',python_version=sys.version,numpy=np.__version__,scipy=scipy.__version__,native_build='clang++ -O3 -std=c++17 -dynamiclib; source and binary hashes in INPUT_PINS/GENERATED_MANIFEST',threads={k:os.environ.get(k)for k in('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS')},bootstrap_sha256=sha(ROOT/'results/key_selected_return_20261031/boot754.py')))
# All generated bulk is frozen at this point. This helper has no file-backed log.
files=[dict(path=str(p.relative_to(P)),bytes=p.stat().st_size,sha256=sha(p))for p in sorted(G.rglob('*'))if p.is_file()];save('GENERATED_MANIFEST.json',dict(files=files,ignored=True,regeneration='REPRODUCE.md; reproduce763.py pilot/main',raw_Eye_body_files=0))
clock('package_ready',delivery=True)
