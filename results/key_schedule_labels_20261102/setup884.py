from common884 import *
import re,importlib.util
def setup():
 clock('catalogue_before',stage_limit_s=1800)
 old=ROOT/'results/solver_learning_20261102/generated'
 for n in ('source_plan.json','source_sampler867.dylib'):
  p=G/n
  if not p.exists():p.symlink_to(old/n)
 # Historical source modules are evaluated with task-local __file__/G before side effects.
 for n in ('core751.dylib','core759.dylib','odd764.dylib','laws769.dylib','walk770.dylib','physical_fast777.dylib','slow777.dylib'):
  p=G/n
  if not p.exists():p.symlink_to(Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/slip_twin_text_20261031/generated')/n)
 for n,sub in [('independent784_repaired.dylib','arc_parity_20261101'),('closures870.dylib','k0_arc_bridge_20261102')]:
  p=G/n
  if not p.exists():p.symlink_to(ROOT/'results'/sub/'generated'/n)
 import common884 as cm
 sys.modules['common879']=cm
 s=relocated('source879',ROOT/'results/naming_window_20261102/source879.py')
 plans={k:s.B.plan782('IRREG_SB3L'if k=='SB3L'else'K0_FSL') for k in ('SB3L','FSL')}
 write(D/'SOURCE_PLANS.json',plans)
 # Persist unchanged source model and sampler specifications, avoiding repeated legacy imports.
 models=[]
 for i in range(12):
  b=s.B.S.book_for(i);m=s.B.S.model(b)
  models.append(dict(index=i,book=b['book'],language=b['language'],alphabet=b['alphabet'],A=m['A'],hash=digest(m['logp'].tolist())))
  import numpy as np
  np.save(G/f'model_{i}.npy',m['logp'])
 write(D/'SOURCE_MODELS.json',models)
 write(D/'SOURCE_READS.json',dict(paths=sorted(s._reads),raw_eye_reads=0))
 paths=[ROOT/'data/reference_texts/kalevala_finnish_pg7000.txt',ROOT/'data/reference_texts/kalevala_english_pg5186.txt']
 words=sorted(set(w.lower() for p in paths for w in re.findall(r'[a-zA-ZäöåÄÖÅ]+',p.read_text())))
 write(G/'words.json',words);write(D/'WORDLIST.json',dict(n=len(words),bits=math.log2(len(words)),inputs=[pin(p)for p in paths],list_pin=pin(G/'words.json'),rule='sorted unique lowercase maximal [a-zA-ZäöåÄÖÅ]+ tokens; all available tokens, no outcome filtering'))
 write(D/'START.json',dict(start_utc=START.isoformat(),deadline_utc=(START+datetime.timedelta(hours=4)).isoformat(),worker_limit=2,synthetic_only=True,awake='UTC elapsed charged in full'))
 checkpoint('catalogue_sources_complete',plans={k:len(v['groups'])for k,v in plans.items()},words=len(words))
if __name__=='__main__':setup()
