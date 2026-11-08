"""Unchanged A27v3 equations and thresholds on a declared alphabet projection."""
from hv1201_selector import *
_MODEL=None
def defs(path,names):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals())
def model():
 global _MODEL
 if _MODEL is None:
  base=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/rg1199');texts=[(base/f'books/TRAIN{b}.txt').read_text()for b in(11,84)];counts=collections.Counter(w for s in texts for w in s.split());pairs=collections.Counter((a,b)for s in texts for a,b in zip(s.split(),s.split()[1:]));lp=np.load(base/'lm27.npy')
  _MODEL=dict(counts=counts,pairs=pairs,total=sum(counts.values()),V=len(counts),lp=lp,base=dict(ngram_floor=-2007.5453470565105,word_ceiling=2076.646370214399),rule=dict(alpha=1,llr_floor=-2.5039815487179156,repeat_ceiling=.07380952380952381,ascending_ceiling=.6561797752808989))
 return _MODEL
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'})
def score(c,pt):
 p=projected(c,pt);a=features(p);b=independent_features(p);assert all(abs(a[k]-b[k])<1e-7 for k in a);return a
