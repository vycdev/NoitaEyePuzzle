from m63_common import *
from m63_models import *
import shutil
def main():
 survivors=[r['model']for r in read(R/'HARD_FACTS.json')['rows']if r['label']=='HARD_FACTS_PASS'];rank=[m for m in RANK if m in survivors]
 cells=[dict(model=m,rank=i+1,pilot_forecast_seconds=160,gate_forecast_seconds=400 if i<5 else 0,eye_forecast_seconds=200 if i<5 else 0,admitted=True)for i,m in enumerate(rank)]
 forecast=sum(c['pilot_forecast_seconds']+c['gate_forecast_seconds']+c['eye_forecast_seconds']for c in cells)
 assert used()+forecast+1500<=7800
 write(R/'ADMISSION.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_stage3=True,rank=rank,cells=cells,forecast_seconds=forecast,reserve_seconds=1500,budget_seconds=7800,spent_seconds=used(),rule='Admit in fixed rank order while forecast plus25min reserve fits. Release unused reservations after each cell; all nine survivors fit now. Up to5 pilot-recovering pairwise-inequivalent models advance in rank order. No model/source/search/threshold adaptation.'))
 for source,target in [('m62_null_kernel.cpp','m63_null_kernel.cpp'),('m62_null_detect.cpp','m63_null_detect.cpp')]:shutil.copyfile(ROOT/'scripts'/source,ROOT/'scripts'/target)
 s=(ROOT/'scripts/m62_nulls.py').read_text().replace('from m62_common import *','from m63_common import *').replace('from m62_search import array','import numpy as np\ndef array(x):return np.ascontiguousarray(x,dtype=np.int32)').replace('null904.dylib','null953.dylib');(ROOT/'scripts/m63_nulls.py').write_text(s)
 s=(ROOT/'scripts/m62_readability.py').read_text().replace('from m62_common import *','from m63_common import *');(ROOT/'scripts/m63_readability.py').write_text(s)
 assets=[]
 for b in [11,84]:
  old=ROOT/f'results/naming_nonaffine_20261103/generated/v3/text{b}.txt';target=G/'books'/f'text{b}.txt'
  if old.exists():shutil.copyfile(old,target);assets.append(dict(source=str(old.relative_to(ROOT)),sha256=sha(old),owned_sha256=sha(target)))
  else:
   from m63_source import fetch
   fetch(b);assets.append(dict(source='regenerated from publicPG'+str(b),owned_sha256=sha(target)))
 old=ROOT/'results/naming_nonaffine_20261103/generated/v3/lm27.npy'
 if old.exists():shutil.copyfile(old,G/'lm27.npy');assets.append(dict(source=str(old.relative_to(ROOT)),sha256=sha(old),owned_sha256=sha(G/'lm27.npy')))
 write(R/'TRAINING_ASSETS.json',dict(rows=assets,threshold_sha256=sha(ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md')))
 for sources,out in [(['m63_native.cpp'],'census953.dylib'),(['m63_null_kernel.cpp','m63_null_detect.cpp'],'null953.dylib')]:
  subprocess.run(['clang++','-std=c++17','-O2','-dynamiclib',*[str(ROOT/'scripts'/s)for s in sources],'-o',str(G/out)],check=True)
 write(R/'BUILD.json',dict(binaries={p.name:sha(p)for p in[G/'census953.dylib',G/'null953.dylib']},compiler='clang++ -std=c++17 -O2 -dynamiclib',serial=True))
if __name__=='__main__':runstage('stage3_admission_build',main)
