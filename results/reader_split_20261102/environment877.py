from common877 import *
import platform,numpy,scipy
if __name__=='__main__':
 books=Path('/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030/generated/books.json')
 deps=[]
 for p in sorted(G.glob('*.dylib')):
  if p.is_symlink():deps.append(dict(path=str(p.relative_to(ROOT)),target=str(p.resolve()),bytes=p.stat().st_size,sha256=sha(p)))
 write(D/'ENVIRONMENT.json',dict(python=sys.version,python_executable=sys.executable,numpy=numpy.__version__,scipy=scipy.__version__,machine=platform.machine(),node=subprocess.check_output(['node','--version'],text=True).strip(),clang=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0],thread_environment={k:os.environ.get(k)for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','UV_THREADPOOL_SIZE']},public_books=dict(path=str(books),bytes=books.stat().st_size,sha256=sha(books)),native_dependencies=deps))
 checkpoint('environment_complete')
