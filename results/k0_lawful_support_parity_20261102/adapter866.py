"""Reuse 788 -> 787 -> 782 sources/encoders/detectors, redirecting storage first."""
from common866 import *
sys.modules['common788']=sys.modules['common866']
sys.path.append(str(ROOT/'results/arc_parity_20261101'))
p=G/'independent784_repaired.dylib'
if not p.exists():p.symlink_to(ROOT/'results/arc_parity_20261101/generated/independent784_repaired.dylib')
A788=relocated('adapter788',ROOT/'results/arc_parity_20261101/adapter788.py')
T=A788.T; B782=A788.B782; IN=A788.IN; FLOOR=A788.FLOOR; np=A788.np
import common866 as C866
C866.START='2026-11-02T00:05:51+00:00'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='866000000')
PRIMARY=['K0P_F1L','K0P_FSL','K0_F1L','K0_FSL','I_ARC']
NULL_PARENTS=['K0P_F1L','K0P_FSL']; REPORT=['K0PC_F1L','K0PC_FSL']
def kind(a):
 a=a.removesuffix('_NULL')
 return 'SB3L' if a=='I_ARC' else 'F1L' if a.endswith('F1L') else 'FSL'
def sourcearm(a):return 'IRREG_SB3L' if a=='I_ARC' else 'K0_'+kind(a)
def source(t,i,a):return B782.source782(t,i,sourcearm(a))
def makekey(a,base,t):
 if a=='I_ARC':return A788.P787.makekey('I_ARC',base,t)
 return base['K0PC' if a.startswith('K0PC') else 'K0P' if a.startswith('K0P') else 'K0']
def packet(s,k,a,stage):
 p=B782.packet782(s,k,a,stage);p.update(text_kind=kind(a),settling=3 if a=='I_ARC' else 0,slip_q=None)
 return p
def null(p):return A788.null(p)
def measure(p):return A788.measure(p)
def keys(jobs,folder):
 folder.mkdir(parents=True,exist_ok=True);j=folder/'jobs.json';out=folder/'keys.jsonl';write(j,jobs)
 assert not out.exists(), 'preserve draws'
 with(folder/'node.log').open('wb') as log:
  z=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'keys866.cjs'),str(j),str(out),str(folder/'pins.json')],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,timeout=min(1800,max(1,14400-C866.elapsed())),env=os.environ.copy())
 assert z.returncode==0, (z.returncode,(folder/'node.log').read_text()[-3000:])
 return {v['trial']:v for v in map(json.loads,out.open())}
