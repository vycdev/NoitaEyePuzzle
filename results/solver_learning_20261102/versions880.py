import sys,pathlib,subprocess
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common880 import *
import numpy as np
write(D/'VERSIONS.json',dict(python=sys.version,numpy=np.__version__,clang=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0],repo_base_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),libraries='C++ standard library only for solver/counter; numpy and inherited public-source sampler for Gibbs source',parallelism='one single-thread solver child; all numerical library thread envs=1'))
