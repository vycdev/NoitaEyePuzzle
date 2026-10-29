"""Serial full regeneration into a new empty owned destination."""
import os,pathlib,sys,subprocess,time,json,hashlib
HERE=pathlib.Path(__file__).resolve().parent;ROOT=HERE.parents[1]
os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',NUMEXPR_NUM_THREADS='1',UV_THREADPOOL_SIZE='1',PYTHONDONTWRITEBYTECODE='1')
from pipeline import export,transport_jobs,dump
from templates import run as templates
from report import generate as report

def checkpins():
 for p,v in json.loads((HERE/'INPUTS.json').read_text()).items():
  b=(ROOT/p).read_bytes();assert len(b)==v['bytes'] and hashlib.sha256(b).hexdigest()==v['sha256'],p

def main(dest,stage):
 assert not dest.exists(),'destination must be empty/nonexistent';assert dest.is_relative_to(HERE/'generated');checkpins();dest.mkdir(parents=True)
 start=time.monotonic();(dest/'finite').mkdir();subprocess.run(['clang++','-O2','-std=c++17',str(HERE/'census.cpp'),'-o',str(dest/'census')],check=True)
 t=time.monotonic();subprocess.run([str(dest/'census'),str(dest/'finite'),'1' if stage=='pilot' else '0'],check=True);finite=time.monotonic()-t
 namespace,n=(343010100,4) if stage=='pilot' else (343100000,32)
 t=time.monotonic();subprocess.run(['node',str(HERE/'draw.cjs'),str(dest/'draws.jsonl'),str(namespace),str(n)],check=True);draw=time.monotonic()-t
 t=time.monotonic();export(dest/'transport',transport_jobs(dest/'draws.jsonl'));transport=time.monotonic()-t
 t=time.monotonic();templates(dest/'templates',stage=='pilot');template=time.monotonic()-t
 if stage=='full':report(dest)
 dump(dest/'RUNTIME.json',{'finite_seconds':finite,'draw_seconds':draw,'transport_seconds':transport,'template_seconds':template,'total_seconds':time.monotonic()-start,'workers':1})
if __name__=='__main__':main(pathlib.Path(sys.argv[1]).resolve(),sys.argv[2])
