from compact import *
import argparse,traceback
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('packet');ap.add_argument('output');ap.add_argument('--fixed');ap.add_argument('--encoding',choices=['F1','F2'],required=True);ap.add_argument('--cap',type=float,required=True);a=ap.parse_args()
 p=json.loads(Path(a.packet).read_text());fixed=json.loads(Path(a.fixed).read_text()) if a.fixed else None;cnf=None;t=time.monotonic()
 assert os.getpriority(os.PRIO_PROCESS,0)>=10,'requires inherited below-normal priority'
 try:
  cnf=Compact.__new__(Compact);cnf.__init__(p,a.encoding,a.cap,fixed,str(Path(a.output).relative_to(O))+'.progress.json')
  save(str(Path(a.output).relative_to(O))+'.progress.json',dict(status='BUILT',**cnf.stats()));o=cnf.solve()
 except (Deadline,MemoryLimit) as e:o=dict(status='UNKNOWN',reason='time cap' if isinstance(e,Deadline) else '8GiB memory limit',**(cnf.stats() if cnf and hasattr(cnf,'s') else dict(seconds=time.monotonic()-t)))
 except Exception:o=dict(status='ERROR',error=traceback.format_exc(),seconds=time.monotonic()-t)
 if cnf and hasattr(cnf,'s'):cnf.s.delete()
 o['nice']=os.getpriority(os.PRIO_PROCESS,0);o['max_resident_bytes']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
 save(str(Path(a.output).relative_to(O)),o)
