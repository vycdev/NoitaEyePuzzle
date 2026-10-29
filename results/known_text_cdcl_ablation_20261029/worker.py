from cdcl import *
import argparse,traceback,resource,platform
from native_metrics import dump_statistics
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('packet');ap.add_argument('output');ap.add_argument('--cap',type=float,default=1200);ap.add_argument('--fixed');ap.add_argument('--proof',action='store_true');a=ap.parse_args();a.packet=str(Path(a.packet).resolve());a.output=str(Path(a.output).resolve());a.fixed=str(Path(a.fixed).resolve()) if a.fixed else None
 try:os.nice(10);priority='nice +10 applied'
 except OSError as e:priority='nice +10 unavailable: '+str(e)
 p=json.loads(Path(a.packet).read_text());fixed=json.loads(Path(a.fixed).read_text()) if a.fixed else None;cnf=None;t=time.monotonic()
 try:
  cnf=CNF.__new__(CNF);cnf.__init__(p,a.cap,fixed,a.proof,str(Path(a.output).relative_to(O))+'.progress.json');save(str(Path(a.output).relative_to(O))+'.progress.json',dict(status='BUILT',**cnf.stats()));o=cnf.solve(str(Path(a.output).relative_to(O))+'.progress.json')
 except Deadline:o=dict(status='UNKNOWN',reason='time cap',**(cnf.stats() if cnf else dict(seconds=time.monotonic()-t,phase='construction')))
 except Exception:o=dict(status='ERROR',error=traceback.format_exc(),seconds=time.monotonic()-t)
 if cnf and hasattr(cnf,"s"):
  dump_statistics(cnf.s,str(a.output)+'.native_statistics.txt');save(str(Path(a.output).relative_to(O))+'.cuts.json',cnf.cuts);o['proof']=cnf.proof_stats(str(a.output)+'.drat.bin' if a.proof else None)
  cnf.s.delete()
 o['priority']=priority;o['max_resident_bytes']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if platform.system()=='Darwin' else 1024)
 save(str(Path(a.output).relative_to(O)),o)
