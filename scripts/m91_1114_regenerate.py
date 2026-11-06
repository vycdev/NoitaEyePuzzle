"""Regenerate corrected-engine synthetic science in an ignored subdirectory.

Never writes frozen receipts, changes Git, accesses the Eye packet, or starts
an owner gate. Historical pre-repair adapter outputs remain in the original
manifest and their Git source revision; this reproduces corrected science.
"""
import argparse
from m91_1114_sources import *
import m91_1114_controls as controls
import m91_1114_pilot as pilot
import m91_1114_ablation as ablation
import m91_1114_finish as finish
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--full',action='store_true');parser.add_argument('--resume-validation',action='store_true');parser.add_argument('--out',default=str(G/'regenerated'));args=parser.parse_args()
 original_R=R;original_G=G;books=read(R/'PILOT_SOURCES1114.json')['books'];dest=Path(args.out).resolve()
 assert dest.is_relative_to(original_G) and dest!=original_G,'Use a new subdirectory of generated/m91_1114'
 assert args.resume_validation or not dest.exists(),'Refuse to overwrite an existing regeneration directory'
 if args.resume_validation:assert (dest/'receipts/POWER1114.json').exists()
 dest.mkdir(parents=True,exist_ok=args.resume_validation);receipts=dest/'receipts';receipts.mkdir(exist_ok=args.resume_validation)
 for part in ['inputs','answers','outputs','books','tmp','cache']:(dest/part).mkdir(exist_ok=args.resume_validation)
 for name,mod in list(sys.modules.items()):
  if name.startswith('m91_1114_'):
   mod.G=dest;mod.R=receipts;mod.clock=lambda *a,**k:0;mod.checkpoint=lambda *a,**k:None
 pilot.pushed=lambda *a:None;ablation.pushed=lambda *a:None
 os.environ.update(TMPDIR=str(dest/'tmp'),TMP=str(dest/'tmp'),TEMP=str(dest/'tmp'),XDG_CACHE_HOME=str(dest/'cache'),CLANG_MODULE_CACHE_PATH=str(dest/'cache/clang'))
 if args.resume_validation:
  finish.reported_keys();finish.replay();assert read(receipts/'POWER1114.json')==read(original_R/'POWER1114.json')
  write(receipts/'REGENERATION.json',dict(status='FULL_CORRECTED_ENGINE_REPRODUCED',full=True,outputs=str(dest),pilot_power_receipt_exactly_equal=True,no_Git_write=True,no_Eye_access=True,validation_resume='Science completed before a tuple-versus-JSON-list receipt comparison failed. Canonicalize the receipt structures and resume validation only; do not rerun or alter source draws, keys, solver calls or selections.'))
  print('Validated full regeneration',dest);return
 build();subprocess.run(['clang++','-w','-O2','-std=c++17',str(ROOT/'scripts/m91_1114_census.cpp'),'-o',str(dest/'census')],check=True)
 rng=random.Random(1114010000);corpus=''.join(rng.choice(ABC) for _ in range(60000));write(dest/'development_source.json',dict(kind='Synthetic uniform A27 string, not prose or recovery credit',seed=1114010000,corpus=corpus))
 for round_,models in [(1,FAMILIES),(2,SECOND)]:
  for i,m in enumerate(models):
   seed=(1114011000 if round_==1 else 1114021000)+i;q=random.Random(seed).randrange(83);sig=list(range(83));random.Random(seed+3000).shuffle(sig)
   pt,prov,copies=source_join(m,q,seed,corpus);ct=encode(m,q,pt,sig);ms,hits=measures(ct,copies)
   x=dict(model=m,seed=seed,q=q,naming=sig,plaintext=pt,ciphertext=ct,provenance=prov,copies=copies,hits=hits,metrics=ms)
   if round_==1:x['equations']=literal_copy_equations(m,ct,hits,sig)
   write(dest/f'dev_{m}.json',x)
 controls.main()
 if args.full:
  language();newbooks=[]
  for old in books:
   raw=ROOT/old['raw']['path'];norm=ROOT/old['normalized']['path']
   if raw.exists() and norm.exists():
    assert sha(raw)==old['raw']['sha256'] and sha(norm)==old['normalized']['sha256']
    rawdest=dest/'books'/raw.name;normdest=dest/'books'/norm.name;shutil.copyfile(raw,rawdest);shutil.copyfile(norm,normdest)
    b=dict(old,raw=pin(rawdest),normalized=pin(normdest))
   else:
    b=fetch(old['book']);assert b['raw']['sha256']==old['raw']['sha256'] and b['normalized']['sha256']==old['normalized']['sha256'],'Public source bytes changed; refuse substitution'
   newbooks.append(b)
  write(receipts/'PILOT_SOURCES1114.json',dict(books=newbooks));pilot.prepare();pilot.run();pilot.grade();ablation.prepare();ablation.run();finish.reported_keys();finish.replay()
 write(receipts/'REGENERATION.json',dict(status='CORRECTED_ENGINE_REPRODUCED',full=args.full,original_sources=str(original_R),outputs=str(dest),no_Git_write=True,no_Eye_access=True,qualification='Current corrected adapter and frozen seeds. Original engineering counts0forQUINTIC/CUBIC_SORT are intentionally not recreated as scientific outcomes; their old implementation is preserved at5483f40c6. Regenerated public-source hashes must match exactly.'))
 print('Regenerated into',dest)
if __name__=='__main__':main()
